#ifndef ARENA_ALLOCATOR_HPP
#define ARENA_ALLOCATOR_HPP
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <sys/mman.h>

// Arena allocator: malloc moves a position forward through the memory, and free never gives a
// single block back. When all the blocks have been freed, the position goes back to the start.
// The memory is a list of mapped chunks that are kept, so the next round reuses them.
struct arena {
    struct chunk {
        chunk* next;       // the chunk mapped after this one
        std::size_t size;  // of the whole chunk, this header included (16 bytes)
    };

    // Memory is taken from the OS in pieces of one page (or more, for a bigger request).
    static constexpr std::size_t MMAP_BYTES = 4096;
    static inline chunk* first = nullptr;    // the first chunk mapped
    static inline chunk* current = nullptr;  // the chunk the position is in
    static inline std::size_t used = 0;      // bytes used in the current chunk, its header included
    static inline std::size_t live = 0;      // blocks given out and not freed yet

    static void* malloc(std::size_t size) {
        size = (size + 15) / 16 * 16;  // keeps every block aligned to 16 bytes; no header is needed
        // Not enough room left in the current chunk: go on to the next one, which is mapped if
        // there is none. A chunk too small for this block is skipped.
        while (!current || used + size > current->size) {
            chunk* next;
            if (current) next = current->next;
            else next = first;  // only for the very first malloc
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
        if (--live == 0) {  // every block is free: start again from the first chunk
            current = first;
            used = sizeof(chunk);
#ifdef ALLOC_STATS
            malloc_bytes = 0;
#endif
        }
    }

    // Maps enough whole pages for a block of `size` bytes as a new chunk after the last one.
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
        // map() is called only when current is the last chunk (or there is no chunk yet)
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
