"""Make plot_output_b{8,4,10}.ipynb from the given notebook (A7): only the Overlay name differs between them,
plus the F05 `for` over idx 10, 11, 12 and the F05 line for all N images (approved by the student). No new comments."""
import json, sys

src, outdir = sys.argv[1], sys.argv[2]
nb = json.load(open(src, encoding="utf-8"))

def cell(cid):
    return next(c for c in nb["cells"] if c.get("id") == cid)

def text(c):
    return "".join(c["source"])

def put(c, s):
    lines = s.split("\n")
    c["source"] = [l + "\n" for l in lines[:-1]] + ([lines[-1]] if lines[-1] else [])

# Quality Metrics: the F05 line for all N images (without the F05 comment)
q = cell("cdc57a5f-d9cc-475c-9205-0f97a9af56ae")
qs = text(q)
add = ('\n\nprint(f"\\nall {N} images (generated half): max error {max_error(sw, hw)}, "\n'
       '      f"mean error {mean_error(sw, hw):.3f}, PSNR {psnr(sw, hw):.2f} dB")')
assert qs.rstrip().endswith('{psnr(ref, test):>10.2f}")')
put(q, qs.rstrip() + add)

# Plots: the single idx = 10 block inside a for over 10, 11, 12 (the original comment stays on the for line)
p = cell("6944898b-f55f-4423-929f-922ac78419d7")
ps = text(p)
old = ('idx = 10 # THE ID OF THE IMAGE YOU WANT TO RECONSTRUCT\n'
       'fig, axes = plt.subplots(1, 3, figsize=(7, 2.6))\n'
       'axes[0].imshow(X[idx].reshape(14, 28), cmap="gray", vmin=-1, vmax=1)\n'
       'axes[0].set_title("input (top half)", fontsize=9); axes[0].axis("off")\n'
       'show_reconstruction(idx, Y_sw, "Software", axes[1])\n'
       'show_reconstruction(idx, Y_hw, "Hardware", axes[2])\n'
       'plt.tight_layout(); plt.show()\n')
new = ('for idx in (10, 11, 12): # THE ID OF THE IMAGE YOU WANT TO RECONSTRUCT\n'
       '    fig, axes = plt.subplots(1, 3, figsize=(7, 2.6))\n'
       '    axes[0].imshow(X[idx].reshape(14, 28), cmap="gray", vmin=-1, vmax=1)\n'
       '    axes[0].set_title("input (top half)", fontsize=9); axes[0].axis("off")\n'
       '    show_reconstruction(idx, Y_sw, "Software", axes[1])\n'
       '    show_reconstruction(idx, Y_hw, "Hardware", axes[2])\n'
       '    plt.tight_layout(); plt.show()\n')
assert ps.count(old) == 1
put(p, ps.replace(old, new))

# Bitstream cell: one notebook per bit width, only the Overlay name changes
b = cell("80c85ddc-3311-493f-8dd2-4a2ea6b282d8")
bs = text(b)
assert bs.count('Overlay("gan.bit")') == 1
for bits in (8, 4, 10):
    put(b, bs.replace('Overlay("gan.bit")', f'Overlay("gan_b{bits}.bit")'))
    with open(f"{outdir}/plot_output_b{bits}.ipynb", "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)
        f.write("\n")
print("ok")
