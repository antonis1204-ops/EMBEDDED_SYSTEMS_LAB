#ifndef FIRST_FIT_ALLOCATOR_HPP
#define FIRST_FIT_ALLOCATOR_HPP
#include "free_list_allocator.hpp"

// First fit allocator: malloc takes the FIRST free block that is big enough.
// The free list is sorted by address, so this is the free block with the lowest address.
struct first_fit : free_list_allocator<first_fit> {
    static header** find(std::size_t needed) {
        for (header** link = &free_list; *link; link = &(*link)->next)
            if ((*link)->size >= needed) return link;
        return nullptr;
    }
};

#endif
