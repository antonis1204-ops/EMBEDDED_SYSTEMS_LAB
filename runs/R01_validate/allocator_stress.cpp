// R01 (verification, NOT part of the solution): stress test of the allocators on their own.
// Rounds of random malloc/free with the sizes of the application (list nodes, vector buffers,
// flags) and random ones; every block is filled with a pattern that is checked at its free(),
// so two blocks that overlap are caught. After each round everything is freed and the state of
// the allocator is checked: no live bytes, free list sorted, merged and covering all mapped memory
// (free-list allocators), position back at the start (arena).
//   g++ -std=c++17 -O2 -DALLOC_STATS -I../../Source_codes/yolo_nms allocator_stress.cpp -o allocator_stress
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <random>
#include <type_traits>
#include <vector>
#include "allocators.hpp"

struct Block { unsigned char* p; std::size_t size; unsigned char tag; };

static bool check(const Block& b) {
    for (std::size_t i = 0; i < b.size; i++)
        if (b.p[i] != (unsigned char)(b.tag + i)) return false;
    return true;
}

template <class A>
static std::size_t free_list_total(std::size_t& blocks, bool& ok) {  // free-list allocators only
    std::size_t total = 0;
    blocks = 0;
    for (auto* b = A::free_list; b; b = b->next) {
        total += b->size;
        blocks++;
        if (b->next && ((char*)b + b->size > (char*)b->next)) ok = false;   // sorted, no overlap
        if (b->next && ((char*)b + b->size == (char*)b->next)) ok = false;  // adjacent: should be merged
    }
    return total;
}

template <class A>
static void run(const char* name, bool free_list) {
    std::mt19937 rng(12345);
    std::vector<std::size_t> sizes = {152, 160, 168, 24 * 152, 512 * 152, 1024 * 152, 750, 1, 16, 17};
    bool ok = true;
    long operations = 0;
    for (int round = 0; round < 200; round++) {
        std::vector<Block> live;
        int steps = 500 + rng() % 2000;
        for (int s = 0; s < steps; s++, operations++) {
            if (live.empty() || rng() % 3) {  // 2/3 malloc, 1/3 free
                std::size_t size = rng() % 2 ? sizes[rng() % sizes.size()] : 1 + rng() % 5000;
                unsigned char* p = (unsigned char*)A::malloc(size);
                if ((std::uintptr_t)p % 16) ok = false;
                Block b{p, size, (unsigned char)rng()};
                for (std::size_t i = 0; i < size; i++) p[i] = (unsigned char)(b.tag + i);
                live.push_back(b);
            } else {
                std::size_t i = rng() % live.size();
                if (!check(live[i])) ok = false;
                A::free(live[i].p);
                live[i] = live.back();
                live.pop_back();
            }
        }
        for (auto& b : live) {  // end of the round: everything is freed, in random order
            if (!check(b)) ok = false;
        }
        std::shuffle(live.begin(), live.end(), rng);
        for (auto& b : live) A::free(b.p);
        if (A::malloc_bytes != 0) ok = false;
    }
    std::size_t blocks = 0, total = 0;
    if constexpr (!std::is_same_v<A, arena>) total = free_list_total<A>(blocks, ok);
    if (free_list && total != A::mmap_bytes) ok = false;
    std::printf("%-10s %ld operations, mmap_bytes %zu, peak malloc_bytes %zu", name, operations, A::mmap_bytes,
                A::peak_malloc_bytes);
    if (free_list) std::printf(", after all frees: %zu free block(s) covering %zu B", blocks, total);
    std::printf(" -> %s\n", ok ? "OK" : "FAILED");
}

int main() {
    run<first_fit>("first_fit", true);
    run<best_fit>("best_fit", true);
    run<worst_fit>("worst_fit", true);
    run<arena>("arena", false);
    std::printf("arena after all frees: live %zu, position at the start of the first chunk: %s\n", arena::live,
                arena::current == arena::first && arena::used == sizeof(arena::chunk) ? "yes" : "no");
}
