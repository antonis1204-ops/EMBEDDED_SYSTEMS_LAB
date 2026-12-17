"""Check that the C simulation outputs (tb_output.txt, images 0-19) reproduce the board's notebook metrics for idx 10, 11, 12.
Pure Python (no numpy): the notebook's SW is recomputed from weights_sw.npz, the HW output is the csim column of tb_output.txt.
Usage: python -I csim_vs_board.py <data.txt> <weights_sw.npz> <tb_output.txt of 4 bit> <of 8 bit> <of 10 bit>"""
import ast, math, struct, sys, zipfile

data, npz, *tb = sys.argv[1:]

def npy(blob):
    hl = struct.unpack("<H", blob[8:10])[0]
    hdr = ast.literal_eval(blob[10:10 + hl].decode())
    assert hdr["descr"] == "<f4" and not hdr["fortran_order"]
    vals = struct.unpack(f"<{len(blob[10 + hl:]) // 4}f", blob[10 + hl:])
    r, c = hdr["shape"]
    return [list(vals[i * c:(i + 1) * c]) for i in range(r)]

z = zipfile.ZipFile(npz)
W1, W2, W3 = (npy(z.read(n + ".npy")) for n in ("W1_sw", "W2_sw", "W3_sw"))
f32 = lambda v: struct.unpack("f", struct.pack("f", v))[0]
X = [[float(v) for v in line.strip().split(";")] for line in open(data) for _ in [0]][:20]

def sw(x):
    h1 = [max(f32(sum(a * b for a, b in zip(x, row))), 0.0) for row in W1]
    h2 = [max(f32(sum(a * b for a, b in zip(h1, row))), 0.0) for row in W2]
    return [f32(math.tanh(f32(sum(a * b for a, b in zip(h2, row))))) for row in W3]

u8 = lambda v: int(v * 127.5 + 127.5)
def metrics(x, ysw, yhw):
    r = [u8(v) for v in x + ysw]; t = [u8(v) for v in x + yhw]
    d = [a - b for a, b in zip(r, t)]
    mse = sum(e * e for e in d) / len(d)
    return max(abs(e) for e in d), sum(abs(e) for e in d) / len(d), (100.0 if mse == 0 else 20 * math.log10(255 / math.sqrt(mse)))

board = {4: {10: (255, 15.459, 14.05), 11: (249, 14.198, 14.63), 12: (255, 14.950, 13.53)},
         8: {10: (16, 0.486, 42.68), 11: (17, 0.534, 42.57), 12: (13, 0.247, 47.07)},
         10: {10: (5, 0.119, 54.09), 11: (5, 0.175, 52.56), 12: (4, 0.112, 53.77)}}
for bits, path in zip((4, 8, 10), tb):
    rows = [l.strip().split(";") for l in open(path)][1:]
    hw = [[float(r[1]) for r in rows[i * 392:(i + 1) * 392]] for i in range(20)]
    print(f"--- {bits} bit: {path}")
    for i in (10, 11, 12):
        m = metrics(X[i], sw(X[i]), hw[i])
        print(f"  idx {i}: board {board[bits][i]}   csim HW vs notebook SW ({m[0]}, {m[1]:.3f}, {m[2]:.2f})")
