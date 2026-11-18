# R03 check of the Massif result of nms-orig (analysis, not part of the solution).
# Replays the insertion phase of nms_orig() on the data and tracks its live heap:
#   - one std::map node per class (64 B: 32 B tree header + float key padded to 8 + 24 B std::vector),
#   - one buffer per class of capacity x 152 B; when full, std::vector allocates a buffer twice as big,
#     copies, and only then frees the old one (both alive for a moment).
# Sorting and erase allocate nothing, and everything is freed when nms() returns, so the peak of every
# frame is reached during the insertion phase.
#   python3 peak_model.py ../../Source_codes/yolo_nms/data/detrac_y5s_640.bin
import struct
import sys

DET, NODE = 152, 64
CONF = struct.unpack('<f', struct.pack('<f', 0.05))[0]  # the float 0.05f of main.cpp

best = None
with open(sys.argv[1], 'rb') as f:
    _, frames, _ = struct.unpack('<4sII', f.read(12))
    for frame in range(frames):
        (n,) = struct.unpack('<I', f.read(4))
        size, cap = {}, {}
        live = 0  # bytes alive in nms() right now
        for _ in range(n):
            *_, conf, cls = struct.unpack('<6f', f.read(24))
            if conf <= CONF:
                continue
            if cls not in size:
                size[cls], cap[cls] = 0, 0
                live += NODE
            if size[cls] == cap[cls]:
                new = max(1, 2 * cap[cls])
                live += new * DET  # new buffer allocated while the old one is still alive
                if best is None or live > best[0]:
                    best = (live, frame, len(size), cls, cap[cls], new, dict(cap), dict(size))
                live -= cap[cls] * DET  # old buffer freed
                cap[cls] = new
            size[cls] += 1

live, frame, classes, cls, old, new, caps, sizes = best
print(f'peak of nms(): {live} B in frame {frame}, {classes} classes')
print(f'  at the moment class {cls:g} grows from capacity {old} to {new} (old and new buffers both alive)')
print(f'  map nodes: {classes} x {NODE} = {classes * NODE} B')
print(f'  vector buffers: {(live - classes * NODE) // DET} elements x {DET} = {live - classes * NODE} B')
print('  capacities before the growth:', {f'{k:g}': v for k, v in sorted(caps.items())})
print('  sizes before the growth:     ', {f'{k:g}': v for k, v in sorted(sizes.items())})
