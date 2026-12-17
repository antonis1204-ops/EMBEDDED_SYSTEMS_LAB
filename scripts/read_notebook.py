"""Read an executed notebook (downloaded from the PYNQ Jupyter): print the text outputs and errors of every code cell
and save each image output as PNG. Usage: python -I read_notebook.py <notebook.ipynb> <output folder>"""
import base64, json, os, sys

nb_path, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
nb = json.load(open(nb_path, encoding="utf-8"))
name = os.path.splitext(os.path.basename(nb_path))[0]
n_img = 0
for k, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    print(f"===== cell {k} (execution_count {c.get('execution_count')})")
    for o in c.get("outputs", []):
        t = o.get("output_type")
        if t == "stream":
            print("".join(o["text"]), end="")
        elif t == "error":
            print("ERROR:", o.get("ename"), o.get("evalue"))
        elif t in ("execute_result", "display_data"):
            d = o.get("data", {})
            if "image/png" in d:
                n_img += 1
                f = os.path.join(out, f"{name}_img{n_img}.png")
                with open(f, "wb") as fh:
                    fh.write(base64.b64decode(d["image/png"]))
                print(f"[image -> {f}]")
            elif "text/plain" in d:
                txt = "".join(d["text/plain"])
                print(txt[:600] + (" ..." if len(txt) > 600 else ""))
print(f"images: {n_img}")
