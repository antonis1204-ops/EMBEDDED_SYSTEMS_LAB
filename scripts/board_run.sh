#!/bin/bash
# The lab part, on the board (F01 p.5): builds every executable on the board, checks it (-DVALIDATE),
# reads the counters of our allocators (-DALLOC_STATS) and measures time and L2 refills (perf).
#   nohup scripts/board_run.sh > /dev/null 2>&1 &     from the folder that has Source_codes/ and scripts/
#   tail -F runs/R02_board/run.log                     to follow it (Ctrl+C stops only the tail)
# Every measurement is a file in the results folder (default runs/R02_board) and is skipped if it is
# already there, so after a stop the same command goes on from where it was. After every step it packs
# the results into lab2_results.tar.gz, next to scripts/. Without perf (on the PC) the perf steps are
# skipped: `scripts/board_run.sh /tmp/dry_run` is a dry run that keeps its results out of runs/.
source "$(dirname "$0")/ddts.sh"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${1:-$ROOT/runs/R02_board}
mkdir -p "$OUT/time" "$OUT/perf"
OUT=$(cd "$OUT" && pwd)  # the full path, because of the cd below
IN=data/detrac_y5s_640.bin
OWN="worst-fit arena first-fit best-fit"
PERF=$(command -v perf || echo "$HOME/.local/bin/perf")  # install_perf.sh puts it in ~/.local/bin
cd "$ROOT/Source_codes/yolo_nms" || exit 1
exec >> "$OUT/run.log" 2>&1  # everything below is written to run.log

log() { echo "[$((SECONDS / 60)) min] $*"; }
pack() { tar czf "$ROOT/lab2_results.tar.gz" --exclude "*.tmp" -C "$(dirname "$OUT")" "$(basename "$OUT")"; }

# The 91 measured executables (questions 1, 2, 3 and 4), one per line: <name> <build.sh arguments>
measured() {
  echo "nms-orig orig"
  for flag in "" -DNMS_FLAG; do
    if [ -z "$flag" ]; then prefix=nms; else prefix=nms-flag; fi
    for alloc in glibc $OWN; do
      for ddt in $DDTS; do echo "$prefix-$ddt-$alloc $ddt $alloc $flag"; done
    done
  done
}
# For each one except the original, also a -validate build and, for our allocators, a -stats build:
# 91 + 90 + 72 = 253 in all
builds() {
  measured | while read name args; do
    echo "$name $args"
    if [ "$name" = nms-orig ]; then continue; fi
    echo "$name-validate $args -DVALIDATE"
    case $name in *-glibc) ;; *) echo "$name-stats $args -DALLOC_STATS";; esac
  done
}

log "start, results in $OUT"
if [ ! -s "$OUT/board_info.txt" ]; then
  {
    uname -a; grep PRETTY_NAME /etc/os-release; lscpu; free -h
    for cache in /sys/devices/system/cpu/cpu0/cache/index*; do
      echo "cache: level $(cat $cache/level), $(cat $cache/type), $(cat $cache/size)"
    done
    grep . /sys/devices/system/cpu/cpu0/cpufreq/scaling_*
    g++ --version | head -1; "$PERF" --version
  } > "$OUT/board_info.txt" 2>&1
fi

# xargs runs build.sh once per line, as many at a time as the board has cores (nproc)
log "build, $(nproc) at a time (the binaries already in bin/ are kept)"
builds | while read name args; do
  if [ ! -x "bin/$name" ]; then echo "$args"; fi
done | xargs -r -P "$(nproc)" -L 1 ./build.sh >> "$OUT/build.log" 2>&1
missing=$(builds | while read name args; do if [ ! -x "bin/$name" ]; then echo "$name"; fi; done)
if [ -n "$missing" ]; then log "build FAILED, see build.log: $missing"; exit 1; fi

log "validate (90)"
measured | while read name args; do
  if [ "$name" = nms-orig ]; then continue; fi
  echo "$name $(./bin/$name-validate input=$IN | grep validate || echo 'no validate line (crash?)')"
done > "$OUT/validate.txt"
failed=$(grep -vc 'validate: OK' "$OUT/validate.txt")
if [ "$failed" != 0 ]; then log "validate FAILED in $failed, see validate.txt: nothing is measured"; exit 1; fi

# 10 runs each: where Linux places each new mmap (random, ASLR) decides whether it lands next to the
# previous one and merges with it, so the counters of first/best fit can change from run to run.
log "ALLOC_STATS (72, 10 runs each)"
measured | while read name args; do
  case $name in nms-orig|*-glibc) continue;; esac
  for run in 1 2 3 4 5 6 7 8 9 10; do echo "$name $(./bin/$name-stats input=$IN | grep mmap_bytes)"; done
done > "$OUT/stats.txt"
pack

# One execution with runs=20 of each of the 91: time/<name>.<rep>.txt (20 lines ms=...)
time_pass() {
  rep=$1
  log "time$rep"
  n=0
  measured | while read name args; do
    n=$((n + 1))
    file=$OUT/time/$name.$rep.txt
    if [ -s "$file" ]; then continue; fi  # already measured
    log "time$rep $n/91 $name"
    ./bin/$name input=$IN runs=20 > "$file.tmp" && mv "$file.tmp" "$file"
  done
  pack
}
# perf stat -r 20 of each of the 91 with runs=1 or runs=0 (the misses outside nms, F01 p.7):
# perf/<name>.runs<runs>.txt
perf_pass() {
  runs=$1
  if [ ! -x "$PERF" ]; then log "perf$runs skipped: no perf"; return; fi
  log "perf$runs"
  n=0
  measured | while read name args; do
    n=$((n + 1))
    file=$OUT/perf/$name.runs$runs.txt
    if [ -s "$file" ]; then continue; fi  # already measured
    log "perf$runs $n/91 $name"
    "$PERF" stat -r 20 -e l2d_cache_refill -o "$file.tmp" -- ./bin/$name input=$IN runs=$runs > /dev/null &&
      mv "$file.tmp" "$file"
  done
  pack
}

# In this order, so that every point has a value of each kind as early as possible
time_pass 1
perf_pass 1
perf_pass 0
time_pass 2
time_pass 3
log "done: $(ls "$OUT"/time | wc -l)/273 time files, $(ls "$OUT"/perf | wc -l)/182 perf files"
