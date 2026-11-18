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
OUT=$(mkdir -p "${1:-$ROOT/runs/R02_board}" && cd "${1:-$ROOT/runs/R02_board}" && pwd)
IN=data/detrac_y5s_640.bin
OWN="worst-fit arena first-fit best-fit"
PERF=$(command -v perf || echo "$HOME/.local/bin/perf")  # install_perf.sh puts it in ~/.local/bin
cd "$ROOT/Source_codes/yolo_nms" || exit 1
mkdir -p "$OUT/time" "$OUT/perf"
exec >> "$OUT/run.log" 2>&1

log() { printf '[%3d min] %s\n' $((SECONDS / 60)) "$*"; }
pack() { tar czf "$ROOT/lab2_results.tar.gz" --exclude "*.tmp" -C "$(dirname "$OUT")" "$(basename "$OUT")"; }

# The 91 measured executables (questions 1, 2, 3 and 4), as: <name> <build.sh arguments>
measured() {
  echo "nms-orig orig"
  for f in "" -DNMS_FLAG; do
    for a in glibc $OWN; do
      for d in $DDTS; do echo "nms${f:+-flag}-$d-$a $d $a $f"; done
    done
  done
}
# For each one except the original, a -validate build and, for our allocators, a -stats build: 253 in all
builds() {
  measured | while read name args; do
    echo "$name $args"
    [ "$name" = nms-orig ] && continue
    echo "$name-validate $args -DVALIDATE"
    case $name in *-glibc) ;; *) echo "$name-stats $args -DALLOC_STATS";; esac
  done
}

log "start, results in $OUT"
[ -s "$OUT/board_info.txt" ] || {
  uname -a; grep PRETTY_NAME /etc/os-release; lscpu; free -h
  grep . /sys/devices/system/cpu/cpu0/cache/index*/{level,type,size}
  grep . /sys/devices/system/cpu/cpu0/cpufreq/scaling_{governor,min_freq,max_freq,cur_freq}
  g++ --version | head -1; "$PERF" --version
} > "$OUT/board_info.txt" 2>&1

log "build, $(nproc) at a time (the binaries already in bin/ are kept)"
builds | while read name args; do [ -x "bin/$name" ] || echo "$args"; done |
  xargs -r -P "$(nproc)" -L 1 ./build.sh >> "$OUT/build.log" 2>&1
missing=$(builds | while read name args; do [ -x "bin/$name" ] || echo "$name"; done)
[ -z "$missing" ] || { log "build FAILED, see build.log: $missing"; exit 1; }

log "validate (90)"
measured | while read name args; do
  [ "$name" = nms-orig ] && continue
  echo "$name $(./bin/$name-validate input=$IN | grep validate || echo 'no validate line (crash?)')"
done > "$OUT/validate.txt"
failed=$(grep -vc 'validate: OK' "$OUT/validate.txt")
[ "$failed" = 0 ] || { log "validate FAILED in $failed, see validate.txt: nothing is measured"; exit 1; }

# 10 runs each: where Linux places each new mmap (random, ASLR) decides whether it lands next to the
# previous one and merges with it, so the counters of first/best fit can change from run to run.
log "ALLOC_STATS (72, 10 runs each)"
measured | while read name args; do
  case $name in nms-orig|*-glibc) continue;; esac
  for run in 1 2 3 4 5 6 7 8 9 10; do echo "$name $(./bin/$name-stats input=$IN | grep mmap_bytes)"; done
done > "$OUT/stats.txt"
pack

# Passes over all 91, so that every point has a value of each kind as early as possible:
# time (runs=20), perf with runs=1 and with runs=0 (the misses outside nms, F01 p.7), then time twice more.
for step in time1 perf1 perf0 time2 time3; do
  [[ $step == perf* && ! -x $PERF ]] && { log "$step skipped: no perf"; continue; }
  log "$step"
  n=0
  measured | while read name args; do
    n=$((n + 1))
    if [[ $step == time* ]]; then f=$OUT/time/$name.${step#time}.txt; else f=$OUT/perf/$name.runs${step#perf}.txt; fi
    [ -s "$f" ] && continue
    log "$step $n/91 $name"
    if [[ $step == time* ]]; then
      ./bin/$name input=$IN runs=20 > "$f.tmp"
    else
      "$PERF" stat -r 20 -e l2d_cache_refill -o "$f.tmp" -- ./bin/$name input=$IN runs=${step#perf} > /dev/null
    fi && mv "$f.tmp" "$f"
  done
  pack
done
log "done: $(ls "$OUT"/time | wc -l)/273 time files, $(ls "$OUT"/perf | wc -l)/182 perf files"
