#ifndef BEST_FIT_ALLOCATOR_HPP
#define BEST_FIT_ALLOCATOR_HPP
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <sys/mman.h>

// Best fit allocator: malloc takes the SMALLEST free block that is big enough.
struct best_fit {
    struct header {
        std::size_t size;
        header* next;
    };

    static constexpr std::size_t MMAP_BYTES = 4096;
    static inline header* free_list = nullptr;

    static header* find(std::size_t needed, header*& prev) {
        header* best = nullptr;
        header* before = nullptr;
        prev = nullptr;
        for (header* block = free_list; block; block = block->next) {
            if (block->size >= needed && (!best || block->size < best->size)) {
                best = block;
                prev = before;
                if (block->size == needed) break;
            }
            before = block;
        }
        return best;
    }

    static void* malloc(std::size_t size) {
        std::size_t needed = (sizeof(header) + size + 15) / 16 * 16;

        header* prev;
        header* block = find(needed, prev);
        if (!block) {
            map(needed);
            block = find(needed, prev);
        }

        if (block->size - needed >= 2 * sizeof(header)) {
            block->size -= needed;
            block = (header*)((char*)block + block->size);
            block->size = needed;
        } else if (prev) {
            prev->next = block->next;
        } else {
            free_list = block->next;
        }
#ifdef ALLOC_STATS
        malloc_bytes += block->size;
        if (malloc_bytes > peak_malloc_bytes) peak_malloc_bytes = malloc_bytes;
#endif
        return block + 1;
    }

    static void free(void* pointer) {
        if (!pointer) return;
        header* block = (header*)pointer - 1;
#ifdef ALLOC_STATS
        malloc_bytes -= block->size;
#endif
        insert(block);
    }

    static void map(std::size_t needed) {
        std::size_t bytes = (needed + MMAP_BYTES - 1) / MMAP_BYTES * MMAP_BYTES;
        void* memory = mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (memory == MAP_FAILED) {
            std::fprintf(stderr, "best_fit: mmap of %zu bytes failed\n", bytes);
            std::abort();
        }
#ifdef ALLOC_STATS
        mmap_bytes += bytes;
#endif
        header* block = (header*)memory;
        block->size = bytes;
        insert(block);
    }

    static void insert(header* block) {
        header* before = nullptr;
        header* after = free_list;
        while (after && after < block) {
            before = after;
            after = after->next;
        }
        block->next = after;
        if (before) before->next = block;
        else free_list = block;

        if (after && (char*)block + block->size == (char*)after) {
            block->size += after->size;
            block->next = after->next;
        }
        if (before && (char*)before + before->size == (char*)block) {
            before->size += block->size;
            before->next = block->next;
        }
    }

#ifdef ALLOC_STATS
    // All the bytes you got from mmap. With one huge mmap this is only the size you picked,
    // so map smaller pieces as you need them.
    static inline std::size_t mmap_bytes = 0;
    // The bytes of the blocks that are live now, and the most there ever were at the same time.
    static inline std::size_t malloc_bytes = 0;
    static inline std::size_t peak_malloc_bytes = 0;

    static void report_footprint() {
        std::printf("mmap_bytes=%zu malloc_bytes=%zu\n", mmap_bytes, peak_malloc_bytes);
    }
#endif
};

#endif
