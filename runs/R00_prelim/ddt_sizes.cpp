// R00 (preliminary analysis, NOT part of the solution).
// Sizes of the 9 DDTs of the exercise for Detection, the size of the block of the first push_back,
// and how many allocations the line m.emplace(class_id, Dets()) of nms() costs, compared with m[class_id].
//   g++ -std=c++17 -O3 -w -I../../Source_codes/yolo_nms -I../../Source_codes/ddtr_student/include ddt_sizes.cpp -o ddt_sizes
#include <cstdio>
#include <cstdlib>
#include <map>
#include <ddtr_library>
#include "trtx_types.h"

struct counting {  // glibc malloc that also counts
  static inline int mallocs = 0, frees = 0;
  static inline std::size_t last = 0;
  static void* malloc(std::size_t size) { mallocs++; last = size; return std::malloc(size); }
  static void free(void* pointer) { if (pointer) frees++; std::free(pointer); }
};

template <class Dets>
void show(const char* name) {
  counting::mallocs = counting::frees = 0;
  { std::map<float, Dets> m; m.emplace(1.0f, Dets()); }  // as in nms(), map destroyed at the end
  int emplace_m = counting::mallocs, emplace_f = counting::frees;
  counting::mallocs = 0;
  { std::map<float, Dets> m; m[1.0f]; }
  int index_m = counting::mallocs;
  { Dets d; d.push_back(Detection{}); }
  std::printf("%-38s sizeof %2zu B | push_back block %3zu B | emplace: %d malloc, %d free | m[key]: %d malloc\n",
              name, sizeof(Dets), counting::last, emplace_m, emplace_f, index_m);
}
#define SHOW(ddt) show<ddtr::ddt<Detection, counting>>(#ddt)

int main() {
  std::printf("sizeof(Detection) %zu B, sizeof(std::vector<Detection>) %zu B\n\n", sizeof(Detection),
              sizeof(std::vector<Detection>));
  SHOW(vector);
  SHOW(single_linked_list);
  SHOW(double_linked_list);
  SHOW(roving_single_linked_list);
  SHOW(roving_double_linked_list);
  SHOW(single_linked_list_no_sentinel);
  SHOW(double_linked_list_no_sentinel);
  SHOW(roving_single_linked_list_no_sentinel);
  SHOW(roving_double_linked_list_no_sentinel);
  return 0;
}
