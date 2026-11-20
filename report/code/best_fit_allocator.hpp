#ifndef BEST_FIT_ALLOCATOR_HPP
#define BEST_FIT_ALLOCATOR_HPP
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <sys/mman.h>

// Best fit allocator: malloc takes the SMALLEST free block that is big enough.
// It is organized like the worst fit example: a header in front of every block, a list of the
// free blocks sorted by address, a new block cut from the end of a free block, and a freed block
// merged with its free neighbours. It differs in three points, marked "Unlike worst fit".
struct best_fit {
    struct header {
        std::size_t size;  // of the whole block, header included
        header* next;      // next free block (only while this block is free)
    };

    // Unlike worst fit: memory is taken from the OS one page (4 KB) at a time, or more for a
    // bigger request, so that mmap_bytes follows what the program really needs.
    static constexpr std::size_t MMAP_BYTES = 4096;
    static inline header* free_list = nullptr;

    // Unlike worst fit: the smallest free block with at least `needed` bytes (the first of them, if
    // several have that size). It stops early at a block of exactly `needed` bytes: none fits better.
    // In `prev` it also gives the free block before it in the list (nullptr if there is none), to
    // take it out of the list.
    static header* find(std::size_t needed, header*& prev) {
        header* best = nullptr;
        header* before = nullptr;  // the free block before `block`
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
        if (!block) {  // no free block is big enough: map more memory and look again
            map(needed);
            block = find(needed, prev);
        }

        // Unlike worst fit: if less than two headers (32 bytes) would be left, the whole block is
        // given and taken out of the list; otherwise the new block is cut from its end.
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
        header* block = (header*)pointer - 1;  // one header (16 bytes) back
#ifdef ALLOC_STATS
        malloc_bytes -= block->size;
#endif
        insert(block);
    }

    // Maps enough whole pages for a block of `needed` bytes and puts them in the free list.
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

    // Puts a block in the free list, in address order, and merges it with the free blocks right
    // before and after it. The same as in the worst fit example.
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
