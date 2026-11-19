R05 (Claude, x86-64, 19/11; valgrind 3.22, g++ 13.3, the same as the student's PC): Massif with OUR allocators.

1) The method of the exercise (sum of the nms() entries in the (peak) snapshot, F01 p.5) gives 0 B for nms():
   ms_print-double_linked_list-first-fit.txt and ms_print-vector-arena.txt (scripts/massif_nms.py):
     peak 53, useful-heap 702,464, nms 0, rest 702,464   (double_linked_list + first fit)
     peak 80, useful-heap 702,464, nms 0, rest 702,464   (vector + arena)
   Why: Massif does not see the memory our allocators take with mmap (F01 p.8), so in the glibc heap nms() keeps only
   the nodes of std::map (a few hundred bytes). The glibc heap is then highest AFTER nms(), when the first printf
   allocates the 4,096 B buffer of stdout: 698,368 (main and the C++ runtime) + 4,096 = 702,464, with no nms() in it.

2) What nms() keeps in glibc with our allocators is only the std::map nodes, one per class of the frame, and at most
   9 classes in a frame (runs/R00_prelim/work_counts_output.txt). Node size (map_node_size.cpp, map_node_size_output.txt):
   72 B (vector, SLL, DLL), 88 B (roving SLL/DLL), 64 B (SLL/DLL without sentinel), 80 B (roving without sentinel).
   So at most 9 x 72 = 648, 9 x 88 = 792, 9 x 64 = 576, 9 x 80 = 720 B.
   Independent check: in the glibc Massif of double_linked_list (runs/R04_ddt/massif/ms_print-double_linked_list-glibc.txt,
   peak snapshot = frame 44, 6 classes) the std::map nodes are 432 B = 6 x 72.
