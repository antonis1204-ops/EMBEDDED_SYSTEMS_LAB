// iou() copied verbatim from tensorrtx, nms() ported to the DDTR library (the original is upstream/nms_orig.cpp)
//   https://github.com/wang-xinyu/tensorrtx/blob/master/yolov5/src/postprocess.cpp
// The OpenCV drawing / mask functions of that file are not needed and were left out.
#include <algorithm>
#include <cstring>
#include <map>
#include <vector>
#include <ddtr_library>
#include "trtx_types.h"
#include "allocators.hpp"

#ifndef sel_dt_dets
#define sel_dt_dets vector
#endif
#ifndef sel_alloc_dets
#define sel_alloc_dets ddtr::malloc_allocator
#endif
using Dets = ddtr::sel_dt_dets<Detection, sel_alloc_dets>;
using Flags = ddtr::vector<unsigned char, sel_alloc_dets>;

static float iou(float lbox[4], float rbox[4]) {
  float interBox[] = {
    (std::max)(lbox[0] - lbox[2] / 2.f , rbox[0] - rbox[2] / 2.f), //left
    (std::min)(lbox[0] + lbox[2] / 2.f , rbox[0] + rbox[2] / 2.f), //right
    (std::max)(lbox[1] - lbox[3] / 2.f , rbox[1] - rbox[3] / 2.f), //top
    (std::min)(lbox[1] + lbox[3] / 2.f , rbox[1] + rbox[3] / 2.f), //bottom
  };

  if (interBox[2] > interBox[3] || interBox[0] > interBox[1])
    return 0.0f;

  float interBoxS = (interBox[1] - interBox[0])*(interBox[3] - interBox[2]);
  return interBoxS / (lbox[2] * lbox[3] + rbox[2] * rbox[3] - interBoxS);
}

// The sort() of the DDTR orders with operator<: "smaller" means higher confidence, so the best box comes first.
static bool operator<(const Detection& a, const Detection& b) {
  return a.conf > b.conf;
}

void nms(std::vector<Detection>& res, float* output, float conf_thresh, float nms_thresh) {
  int det_size = sizeof(Detection) / sizeof(float);
  std::map<float, Dets> m;
  for (int i = 0; i < output[0] && i < kMaxNumOutputBbox; i++) {
    if (output[1 + det_size * i + 4] <= conf_thresh) continue;
    Detection det;
    memcpy(&det, &output[1 + det_size * i], det_size * sizeof(float));
    if (m.count(det.class_id) == 0) m.emplace(det.class_id, Dets());
    m[det.class_id].push_back(det);
  }
  for (auto it = m.begin(); it != m.end(); it++) {
    auto& dets = it->second;
    dets.sort();
    // Iterators, not indices: on a list dets[n] and dets.begin() + n walk from the first node.
#ifdef NMS_FLAG
    // A rejected box is not erased but marked with 1 in the flags, one per box in the sorted order;
    // marked boxes are skipped, so the same pairs are compared as with erase.
    Flags removed(dets.size(), 0);
    std::size_t i = 0;
    for (auto item = dets.begin(); item != dets.end(); ++item, ++i) {
      if (removed[i]) continue;
      res.push_back(*item);
      auto next = item;
      ++next;
      for (std::size_t j = i + 1; next != dets.end(); ++next, ++j)
        if (!removed[j] && iou(item->bbox, next->bbox) > nms_thresh)
          removed[j] = 1;
    }
#else
    for (auto item = dets.begin(); item != dets.end(); ++item) {
      res.push_back(*item);
      auto next = item;
      ++next;
      while (next != dets.end()) {
        if (iou(item->bbox, next->bbox) > nms_thresh)
          next = dets.erase(next);  // returns the box after the erased one
        else
          ++next;
      }
    }
#endif
  }
}
