#ifndef ARENA_ALLOCATOR_HPP
#define ARENA_ALLOCATOR_HPP
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <sys/mman.h>

// Arena allocator: malloc moves a position forward through the memory, and free never gives a
// single block back. When all the blocks have been freed, the position goes back to the start.
struct arena {
    struct chunk {
        chunk* next;
        std::size_t size;
    };

    static constexpr std::size_t MMAP_BYTES = 4096;
    static inline chunk* first = nullptr;
    static inline chunk* current = nullptr;
    static inline std::size_t used = 0;
    static inline std::size_t live = 0;

    static void* malloc(std::size_t size) {
        size = (size + 15) / 16 * 16;
        while (!current || used + size > current->size) {
            chunk* next;
            if (current) next = current->next;
            else next = first;
            if (!next) next = map(size);
            current = next;
            used = sizeof(chunk);
        }
        void* block = (char*)current + used;
        used += size;
        live++;
#ifdef ALLOC_STATS
        malloc_bytes += size;
        if (malloc_bytes > peak_malloc_bytes) peak_malloc_bytes = malloc_bytes;
#endif
        return block;
    }

    static void free(void* pointer) {
        if (!pointer) return;
        if (--live == 0) {
            current = first;
            used = sizeof(chunk);
#ifdef ALLOC_STATS
            malloc_bytes = 0;
#endif
        }
    }

    static chunk* map(std::size_t size) {
        std::size_t bytes = (sizeof(chunk) + size + MMAP_BYTES - 1) / MMAP_BYTES * MMAP_BYTES;
        chunk* added = (chunk*)mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (added == MAP_FAILED) {
            std::fprintf(stderr, "arena: mmap of %zu bytes failed\n", bytes);
            std::abort();
        }
#ifdef ALLOC_STATS
        mmap_bytes += bytes;
#endif
        added->next = nullptr;
        added->size = bytes;
        if (current) current->next = added;
        else first = added;
        return added;
    }

#ifdef ALLOC_STATS
    // All the bytes you got from mmap. With one huge mmap this is only the size you picked,
    // so map smaller pieces as you need them.
    static inline std::size_t mmap_bytes = 0;
    // The bytes used since the position was last at the start, and the most there ever were.
    static inline std::size_t malloc_bytes = 0;
    static inline std::size_t peak_malloc_bytes = 0;

    static void report_footprint() {
        std::printf("mmap_bytes=%zu malloc_bytes=%zu\n", mmap_bytes, peak_malloc_bytes);
    }
#endif
};

#endif
