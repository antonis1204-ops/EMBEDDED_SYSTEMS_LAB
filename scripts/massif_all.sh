#!/bin/bash
# Memory footprint of nms() with Massif, on the PC (F01 p.5), for the 9 DDTs: builds each one, runs it
# under Massif with the options of the exercise, keeps the ms_print output and adds up the memory of nms().
#   scripts/massif_all.sh <output folder> [-DNMS_FLAG] [allocator ...]      default allocator: glibc
#   e.g. scripts/massif_all.sh runs/R04_ddt/massif
# With -DNMS_FLAG it measures the version with flags of question 4 (binaries nms-flag-..., files ...-flag-...).
[ -n "$1" ] || { echo "usage: $0 <output folder> [-DNMS_FLAG] [allocator ...]"; exit 1; }
source "$(dirname "$0")/ddts.sh"
mkdir -p "$1" && out=$(cd "$1" && pwd) || exit 1
shift
flag= prefix=
if [ "$1" = -DNMS_FLAG ]; then flag=$1 prefix=flag-; shift; fi
cd "$(dirname "$0")/../Source_codes/yolo_nms" || exit 1
for alloc in ${@:-glibc}; do
  for ddt in $DDTS; do
    ./build.sh "$ddt" "$alloc" $flag > /dev/null || exit 1
    name=$prefix$ddt-$alloc
    echo "massif: $name"
    valgrind --tool=massif --threshold=0 --peak-inaccuracy=0 --massif-out-file="$out/massif-$name.out" \
      ./bin/nms-$name input=data/detrac_y5s_640.bin > /dev/null 2>&1 || exit 1
    ms_print --threshold=0 "$out/massif-$name.out" > "$out/ms_print-$name.txt"
  done
done
python3 -I ../../scripts/massif_nms.py "$out"/ms_print-*.txt | tee "$out/summary.txt"
