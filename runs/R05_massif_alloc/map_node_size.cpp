// R05 (Claude, x86-64, 19/11): build from Source_codes/yolo_nms with
//   g++ -std=c++17 -O2 -w -I. -I../ddtr_student/include ../../runs/R05_massif_alloc/map_node_size.cpp -o map_node_size
// Size of one std::map<float, Dets> node (what nms() still allocates with glibc when the DDT uses our allocator)
#include <cstdio>
#include <map>
#include <ddtr_library>
#include "trtx_types.h"
#include "allocators.hpp"
template <class D> void show(const char* name) {
    std::printf("%-40s sizeof(Dets) %2zu  map node %3zu B\n", name, sizeof(D),
                sizeof(std::_Rb_tree_node<std::pair<const float, D>>));
}
#define SHOW(t) show<ddtr::t<Detection, first_fit>>(#t)
int main() {
    SHOW(vector); SHOW(single_linked_list); SHOW(double_linked_list); SHOW(roving_single_linked_list);
    SHOW(roving_double_linked_list); SHOW(single_linked_list_no_sentinel); SHOW(double_linked_list_no_sentinel);
    SHOW(roving_single_linked_list_no_sentinel); SHOW(roving_double_linked_list_no_sentinel);
}
