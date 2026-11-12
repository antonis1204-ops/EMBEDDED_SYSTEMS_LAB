// R00 (preliminary analysis, NOT part of the solution).
// Characterises the input and counts the work of nms() that depends on the DDT. It runs the
// algorithm of upstream/nms_orig.cpp on the 6 stored floats of every box: once with erase (as the
// original) and once with flags instead of erase (as in question 4). conf 0.05, IoU 0.45 (main.cpp).
//   g++ -std=c++17 -O2 work_counts.cpp -o work_counts
//   ./work_counts ../../Source_codes/yolo_nms/data/detrac_y5s_640.bin
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <map>
#include <vector>

struct Box { float bbox[4], conf, class_id; };

static float iou(const float* l, const float* r) {  // same arithmetic as iou() of nms_orig.cpp
  float in[] = {std::max(l[0] - l[2] / 2.f, r[0] - r[2] / 2.f), std::min(l[0] + l[2] / 2.f, r[0] + r[2] / 2.f),
                std::max(l[1] - l[3] / 2.f, r[1] - r[3] / 2.f), std::min(l[1] + l[3] / 2.f, r[1] + r[3] / 2.f)};
  if (in[2] > in[3] || in[0] > in[1]) return 0.f;
  float s = (in[1] - in[0]) * (in[3] - in[2]);
  return s / (l[2] * l[3] + r[2] * r[3] - s);
}

struct Stat {  // total, min, max over the frames
  long long sum = 0, lo = 1LL << 60, hi = 0;
  void add(long long v) { sum += v; lo = std::min(lo, v); hi = std::max(hi, v); }
  void print(const char* name, int frames) const {
    std::printf("%-30s total %7lld  min %4lld  max %4lld  mean %6.1f\n", name, sum, lo, hi, (double)sum / frames);
  }
};

int main(int argc, char** argv) {
  FILE* f = argc > 1 ? std::fopen(argv[1], "rb") : nullptr;
  uint32_t header[3];
  if (!f || std::fread(header, 4, 3, f) != 3) { std::printf("usage: work_counts <file.bin>\n"); return 1; }
  const int frames = header[1];
  Stat boxes, cand, classes, largest, capacity;
  float min_conf = 1;
  long long peak_frame = 0, peak_cand = 0, peak_classes = 0;        // frame with the most candidates
  long long kept = 0, erased = 0, ious = 0, moved = 0, walked = 0;  // erase version
  long long outer = 0, inner = 0, flag_ious = 0;                    // flag version

  for (int fr = 0; fr < frames; fr++) {
    uint32_t n;
    if (std::fread(&n, 4, 1, f) != 1) return 1;
    std::vector<Box> all(n);
    if (std::fread(all.data(), sizeof(Box), n, f) != n) return 1;
    std::map<float, std::vector<Box>> m;
    for (const Box& b : all) {
      min_conf = std::min(min_conf, b.conf);
      if (b.conf > 0.05f) m[b.class_id].push_back(b);
    }
    long long c = 0, big = 0, cap = 0;
    for (auto& kv : m) {
      long long k = kv.second.size(), p = 1;
      while (p < k) p *= 2;  // capacity of a vector that doubles (1, 2, 4, ...)
      c += k; big = std::max(big, k); cap += p;
    }
    boxes.add(n); cand.add(c); classes.add(m.size()); largest.add(big); capacity.add(cap);
    if (c > peak_cand) { peak_frame = fr; peak_cand = c; peak_classes = m.size(); }

    for (auto& kv : m) {
      std::vector<Box>& d = kv.second;
      std::sort(d.begin(), d.end(), [](const Box& a, const Box& b) { return a.conf > b.conf; });
      std::vector<Box> e = d;  // erase version, exactly as the original loop
      for (size_t i = 0; i < e.size(); ++i) {
        kept++;
        for (size_t j = i + 1; j < e.size(); ++j) {
          ious++;
          if (iou(e[i].bbox, e[j].bbox) > 0.45f) {
            erased++;
            moved += e.size() - j - 1;  // elements a vector shifts left
            walked += j;                // nodes an SLL walks from the head to find the predecessor
            e.erase(e.begin() + j);
            --j;
          }
        }
      }
      std::vector<unsigned char> removed(d.size(), 0);  // flag version: nothing is erased
      for (size_t i = 0; i < d.size(); ++i) {
        outer++;
        if (removed[i]) continue;
        for (size_t j = i + 1; j < d.size(); ++j) {
          inner++;
          if (removed[j]) continue;
          flag_ious++;
          if (iou(d[i].bbox, d[j].bbox) > 0.45f) removed[j] = 1;
        }
      }
    }
  }

  std::printf("frames %d, smallest confidence in the file %g\n\n", frames, min_conf);
  boxes.print("boxes per frame", frames);
  cand.print("candidates (conf > 0.05)", frames);
  classes.print("classes per frame", frames);
  largest.print("largest class per frame", frames);
  capacity.print("sum of vector capacities", frames);
  std::printf("frame with the most candidates: %lld (%lld candidates in %lld classes)\n", peak_frame, peak_cand,
              peak_classes);
  std::printf("\nerase version (one pass over all frames)\n");
  std::printf("  kept boxes (output)              %lld\n", kept);
  std::printf("  erased boxes                     %lld\n", erased);
  std::printf("  IoU evaluations                  %lld\n", ious);
  std::printf("  vector: elements moved by erase  %lld (x 152 B = %.1f MB)\n", moved, moved * 152 / 1e6);
  std::printf("  SLL: nodes walked by erase       %lld\n", walked);
  std::printf("\nflag version (one pass over all frames)\n");
  std::printf("  outer loop visits                %lld\n", outer);
  std::printf("  inner loop visits                %lld\n", inner);
  std::printf("  IoU evaluations                  %lld\n", flag_ious);
  return 0;
}
