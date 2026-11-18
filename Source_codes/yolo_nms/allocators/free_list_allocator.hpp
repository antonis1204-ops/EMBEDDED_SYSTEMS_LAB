#ifndef FREE_LIST_ALLOCATOR_HPP
#define FREE_LIST_ALLOCATOR_HPP
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <sys/mman.h>

// What first fit and best fit share: the same block layout and free list as the worst fit example.
// The free blocks are kept in a list sorted by address. malloc takes the block that Fit::find()
// chooses and splits it if enough is left over; free puts the block back in the list and merges it
// with its free neighbours. Fit (first_fit or best_fit) only has to say which free block to take.
template <class Fit>
struct free_list_allocator {
    // In front of every block. 16 bytes, and all sizes are multiples of 16, so the memory that
    // malloc returns is aligned to 16 bytes.
    struct header {
        std::size_t size;  // of the whole block, header included
        header* next;      // next free block (only while this block is free)
    };

    // Memory is taken from the OS in pieces of one page (or more, for a bigger request).
    static constexpr std::size_t MMAP_BYTES = 4096;
    // The smallest block worth keeping in the free list: a header and 16 bytes of data.
    static constexpr std::size_t MIN_BLOCK = 2 * sizeof(header);
    static inline header* free_list = nullptr;

    static void* malloc(std::size_t size) {
        std::size_t needed = (sizeof(header) + size + 15) / 16 * 16;

        // Fit::find() returns the link (free_list or a next field) that points to the chosen
        // block, so that the block can be taken out of the list. Nothing fits: map more memory.
        header** link;
        while (!(link = Fit::find(needed)))
            map(needed);

        header* block = *link;
        if (block->size - needed >= MIN_BLOCK) {
            // Split: cut the new block from the end, so the free block stays where it is in the list.
            block->size -= needed;
            block = (header*)((char*)block + block->size);
            block->size = needed;
        } else {
            *link = block->next;  // too little would be left: take the whole block out of the list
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

    // Maps enough whole pages for a block of `needed` bytes and adds them to the free list.
    static void map(std::size_t needed) {
        std::size_t bytes = (needed + MMAP_BYTES - 1) / MMAP_BYTES * MMAP_BYTES;
        void* memory = mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (memory == MAP_FAILED) {
            std::fprintf(stderr, "free_list_allocator: mmap of %zu bytes failed\n", bytes);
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
    // before and after it (the same code as in the worst fit example).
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
    // All the bytes taken from mmap.
    static inline std::size_t mmap_bytes = 0;
    // The bytes of the blocks that are live now, headers included, and the most there ever were.
    static inline std::size_t malloc_bytes = 0;
    static inline std::size_t peak_malloc_bytes = 0;

    static void report_footprint() {
        std::printf("mmap_bytes=%zu malloc_bytes=%zu\n", mmap_bytes, peak_malloc_bytes);
    }
#endif
};

#endif
