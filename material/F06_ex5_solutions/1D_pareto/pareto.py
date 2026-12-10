# pareto.py  Γραφήματα Pareto για το ερώτημα 1Δ
# Χρήση  python3 pareto.py results.csv
# Το results.csv έχει στήλες design,cycles,LUT,FF,DSP,BRAM (μία γραμμή ανά σχέδιο).
# Βγάζει ένα PNG για κάθε πόρο (pareto_LUT.png κτλ) στον ίδιο φάκελο με το csv.
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ALL = "#84b9f3"      # όλα τα σχέδια
FRONT = "#f47230"    # σημεία Pareto
TEXT = "#191919"
MUTED = "#666666"

def pareto_front(points):
    # Ελαχιστοποιούμε και τους πόρους και τους κύκλους.
    # Ταξινόμηση κατά πόρους και κρατάμε όποιο σημείο έχει λιγότερους κύκλους από όλα τα προηγούμενα.
    front, best = [], float("inf")
    for p in sorted(points, key=lambda p: (p[0], p[1])):
        if p[1] < best:
            front.append(p)
            best = p[1]
    return front

def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    outdir = os.path.dirname(os.path.abspath(path))
    for res in ("LUT", "FF", "DSP", "BRAM"):
        pts = [(float(r[res]), float(r["cycles"]), r["design"]) for r in rows]
        front = pareto_front(pts)
        fig, ax = plt.subplots(figsize=(6, 4.2), dpi=150)
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=40, color=ALL,
                   edgecolor="white", linewidth=1.5, zorder=3, label="Σχέδια")
        fx = [p[0] for p in front]; fy = [p[1] for p in front]
        ax.step(fx, fy, where="post", color=FRONT, linewidth=2, zorder=2, label="Καμπύλη Pareto")
        ax.scatter(fx, fy, s=56, color=FRONT, edgecolor="white", linewidth=1.5, zorder=4)
        for x, y, name in pts:
            ax.annotate(name, (x, y), xytext=(6, 4), textcoords="offset points", fontsize=8, color=TEXT)
        ax.set_yscale("log")
        ax.set_xlabel(f"{res} (πλήθος)", color=MUTED)
        ax.set_ylabel("Latency (κύκλοι, λογαριθμική κλίμακα)", color=MUTED)
        ax.set_title(f"{res} και latency για κάθε σχέδιο", color=TEXT, fontsize=11)
        ax.grid(True, color="#e6e6e6", linewidth=0.8, zorder=0)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.legend(frameon=False, fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, f"pareto_{res}.png"))
        plt.close(fig)
        print(res, "Pareto:", ", ".join(p[2] for p in front))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results.csv")
