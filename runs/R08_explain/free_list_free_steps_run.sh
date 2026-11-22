#!/bin/bash
# Needs a copy of Source_codes/yolo_nms and ddtr_student next to this script, with free_list_free_steps.patch applied.
# Builds and runs the instrumented copy for every DDT, fit allocator, with erase and with flags (runs=1, no ASLR).
F=$(dirname "$0"); cd $F/yolo_nms; mkdir -p bin
one() {
  ddt=$1; alloc=$2; v=$3
  flag=; [ $v = flags ] && flag=-DNMS_FLAG
  g++ -std=c++17 -O3 -DNDEBUG -w -I. -I../ddtr_student/include -Dsel_dt_dets=$ddt -Dsel_alloc_dets=$alloc $flag postprocess.cpp main.cpp -o bin/$ddt-$alloc-$v
  r=$(setarch -R ./bin/$ddt-$alloc-$v input=data/detrac_y5s_640.bin runs=1 2>&1 >/dev/null)
  echo "$v $ddt $r"
}
export -f one
for v in erase flags; do for alloc in first_fit best_fit worst_fit; do for ddt in vector single_linked_list double_linked_list roving_single_linked_list roving_double_linked_list single_linked_list_no_sentinel double_linked_list_no_sentinel roving_single_linked_list_no_sentinel roving_double_linked_list_no_sentinel; do
  echo "$ddt:$alloc:$v"; done; done; done | xargs -P 8 -I{} bash -c 'IFS=: read d a v <<< "{}"; one $d $a $v'
