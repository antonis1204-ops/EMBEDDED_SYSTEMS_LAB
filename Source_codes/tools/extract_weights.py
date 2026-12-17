#!/usr/bin/env python3
"""Extract the float (software) weights from software_weight_definitions.h
into a NumPy archive used by the PYNQ notebook as its software reference.

usage: python3 extract_weights.py software_weight_definitions.h weights_sw.npz
"""
import re
import sys
import numpy as np

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    text = open(sys.argv[1]).read()
    out = {}
    for m in re.finditer(r"float\s+(\w+)\s*\[(\d+)\]\s*\[(\d+)\]\s*=\s*\{(.*?)\};", text, re.S):
        name, r, c, body = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        nums = re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", body)
        arr = np.array([float(x) for x in nums], dtype=np.float32)
        if arr.size != r * c:
            raise ValueError(f"{name}: expected {r*c} values, found {arr.size}")
        out[name] = arr.reshape(r, c)
        print(f"{name}: {r}x{c}")
    np.savez_compressed(sys.argv[2], **out)
    print(f"wrote {sys.argv[2]}")

if __name__ == "__main__":
    main()
