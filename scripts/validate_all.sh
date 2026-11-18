#!/bin/bash
# Step 5 of question 2 (F01 p.6): builds every DDT with -DVALIDATE and runs it on the data.
# Every line must end in "validate: OK" (same boxes, in the same order, as the original nms()).
#   scripts/validate_all.sh [allocator ...]      default: glibc
cd "$(dirname "$0")/../Source_codes/yolo_nms" || exit 1
DDTS="vector single_linked_list double_linked_list
      roving_single_linked_list roving_double_linked_list
      single_linked_list_no_sentinel double_linked_list_no_sentinel
      roving_single_linked_list_no_sentinel roving_double_linked_list_no_sentinel"
for alloc in ${@:-glibc}; do
  for ddt in $DDTS; do
    ./build.sh "$ddt" "$alloc" -DVALIDATE > /dev/null || exit 1
    printf '%-40s %-10s ' "$ddt" "$alloc"
    ./bin/nms-"$ddt"-"$alloc"-validate input=data/detrac_y5s_640.bin | grep validate || echo "no validate line (crash?)"
  done
done
