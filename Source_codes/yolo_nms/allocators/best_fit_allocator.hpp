#ifndef BEST_FIT_ALLOCATOR_HPP
#define BEST_FIT_ALLOCATOR_HPP
#include "free_list_allocator.hpp"

// Best fit allocator: malloc takes the SMALLEST free block that is big enough (the first of them,
// if several have that size). It searches the whole list, unless it finds a block of exactly the
// size it needs: no block can fit better.
struct best_fit : free_list_allocator<best_fit> {
    static header** find(std::size_t needed) {
        header** best = nullptr;
        for (header** link = &free_list; *link; link = &(*link)->next)
            if ((*link)->size >= needed && (!best || (*link)->size < (*best)->size)) {
                best = link;
                if ((*link)->size == needed) break;
            }
        return best;
    }
};

#endif
