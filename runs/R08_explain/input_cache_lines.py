# R08 (Claude, 19/11): how many cache lines of input nms() reads in one run (all 192 frames).
# main.cpp keeps every frame as [n, Detection, Detection, ...] in floats: (1 + 38 n) x 4 bytes, each frame in its own mmap
# (so it starts on a new line). nms() reads the conf of every box and copies every candidate (74,970 of 75,501 boxes),
# so it touches practically every line. Line of 64 bytes: Cortex-A53 (knowledge outside the course material).
#   python3 runs/R08_explain/input_cache_lines.py
import os
import struct

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Source_codes', 'yolo_nms', 'data',
                    'detrac_y5s_640.bin')
f = open(path, 'rb')
magic, frames, image = struct.unpack('<3I', f.read(12))
total_bytes = lines = boxes = 0
for _ in range(frames):
    n, = struct.unpack('<I', f.read(4))
    f.read(24 * n)  # 6 floats per box in the file
    size = (1 + 38 * n) * 4
    total_bytes += size
    lines += (size + 63) // 64
    boxes += n
print(f'frames {frames}, boxes {boxes}, input as nms() sees it {total_bytes} bytes = {lines} lines of 64 bytes')
