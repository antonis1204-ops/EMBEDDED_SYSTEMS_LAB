#!/bin/bash
source "$(dirname "$0")/ddts.sh"
cd "$(dirname "$0")/../Source_codes/yolo_nms" || exit 1
flag= name=nms
if [ "$1" = -DNMS_FLAG ]; then flag=$1 name=nms-flag; shift; fi
for alloc in ${@:-glibc}; do
  for ddt in $DDTS; do
    ./build.sh "$ddt" "$alloc" $flag -DVALIDATE > /dev/null || exit 1
    printf '%-48s %-10s ' "$name-$ddt" "$alloc"
    ./bin/"$name-$ddt-$alloc"-validate input=data/detrac_y5s_640.bin | grep validate || echo "no validate line (crash?)"
  done
done
