#!/usr/bin/env python3
# Memory of nms() at the peak, from the output of ms_print (the method of [Z1.3], ΨΕΥΔΟΑΝΑΦΟΡΑ):
# finds the peak snapshot, walks its allocation tree and adds up the bytes of the highest node of
# every call path that goes through nms() (or nms_orig()), so nothing is counted twice.
#   scripts/massif_nms.py <ms_print output> ...      prints one line per file
import os
import re
import sys

NMS = re.compile(r'\bnms(_orig)?\(')  # the function, not the binary path ".../yolo_nms/bin/nms-..."
NODE = re.compile(r'^([ |]*)->\s*[\d.]+% \(([\d,]+)B\) (.*)$')


def number(text):
    return int(text.replace(',', ''))


def nms_bytes(path):
    lines = open(path).read().splitlines()
    peak = re.search(r'(\d+) \(peak\)', '\n'.join(lines)).group(1)
    row = next(i for i, line in enumerate(lines) if re.match(rf'^\s*{peak}\s+[\d,]+\s+[\d,]+\s+[\d,]+', line))
    useful = number(lines[row].split()[3])
    nms, top, skip = 0, 0, None
    for line in lines[row + 1:]:
        if line.startswith('---'):  # end of the peak snapshot
            break
        node = NODE.match(line)
        if not node:
            continue
        depth, size, name = len(node.group(1)) // 2, number(node.group(2)), node.group(3)
        if depth == 0:
            top += size
        if skip is not None and depth > skip:
            continue  # inside a path already counted
        skip = None
        if NMS.search(name):
            nms += size
            skip = depth
    assert top == useful, f'{path}: entries {top} != useful-heap {useful}'
    return int(peak), useful, nms


if __name__ == '__main__':
    print(f'{"ms_print output":62s} {"peak":>4s} {"useful-heap B":>14s} {"nms B":>10s} {"rest B":>10s}')
    for path in sys.argv[1:]:
        peak, useful, nms = nms_bytes(path)
        print(f'{os.path.basename(path):62s} {peak:4d} {useful:14,d} {nms:10,d} {useful - nms:10,d}')
