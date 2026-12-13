# Pareto <Resource>-κύκλοι της 1Δ από το runs/R02_1D_csynth/results.csv (C synthesis, 10 ns).
# Γκρι: τα σχέδια που υλοποιούνται. Μπλε x: D1 (δεν πιάνει τα 10 ns), D2 και D3 (δεν χωρούν στη συσκευή).
# Αστέρι: το αρχικό σχέδιο (D0). Κόκκινη γραμμή: η καμπύλη Pareto των σχεδίων που υλοποιούνται.
#   python3 pareto.py
import csv
import os
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, '..', 'runs', 'R02_1D_csynth', 'results.csv')
NOT_IMPLEMENTABLE = ['D1', 'D2', 'D3']

designs = list(csv.DictReader(open(CSV)))
fig, axes = plt.subplots(2, 2, figsize=(10, 7.5))

for ax, res in zip(axes.flat, ['LUT', 'FF', 'DSP', 'BRAM']):
    points = [(int(d[res]), int(d['cycles']), d['design']) for d in designs]
    valid = [p for p in points if p[2] not in NOT_IMPLEMENTABLE]
    # Pareto: κανένα άλλο σχέδιο δεν έχει και λιγότερους (ή ίσους) πόρους και λιγότερους (ή ίσους) κύκλους
    front = sorted(p for p in valid
                   if not any(q[0] <= p[0] and q[1] <= p[1] and (q[0], q[1]) != (p[0], p[1]) for q in valid))
    ax.step([p[0] for p in front], [p[1] for p in front], where='post', color='#e34948', lw=1.8, zorder=3)
    ax.plot([p[0] for p in front], [p[1] for p in front], 'o', ms=5, color='#e34948', zorder=3)
    for x, y, name in points:
        if name == 'D0':
            ax.plot(x, y, '*', ms=14, color='black', zorder=4)
        elif name in NOT_IMPLEMENTABLE:
            ax.plot(x, y, 'x', ms=8, mew=2, color='#2a78d6', zorder=2)
        else:
            ax.plot(x, y, 'o', ms=7, color='#b0b0b0', zorder=2)
    # σχέδια σχεδόν στο ίδιο σημείο παίρνουν μία κοινή ετικέτα (π.χ. «D3, D4, D5, D6»)
    span = max(p[0] for p in points) - min(p[0] for p in points)
    labels = []
    for x, y, name in sorted(points):
        for label in labels:
            if abs(x - label[0]) < 0.08 * span and 0.8 < y / label[1] < 1.25:
                label[2].append(name)
                break
        else:
            labels.append([x, y, [name]])
    middle = (max(p[0] for p in points) + min(p[0] for p in points)) / 2
    for x, y, names in labels:
        right = x > middle
        ax.annotate(', '.join(sorted(names)), (x, y), textcoords='offset points', xytext=(-7, 5) if right else (7, 5),
                    ha='right' if right else 'left', fontsize=10)
    ax.set_yscale('log')
    ax.set_xlabel(res + ' (BRAM_18K)' if res == 'BRAM' else res)
    ax.set_ylabel('Κύκλοι ρολογιού')
    ax.grid(color='#e6e6e3', lw=0.8)
    ax.set_axisbelow(True)

fig.tight_layout()
os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'figures', 'pareto.pdf'), metadata={'CreationDate': None})
fig.savefig(os.path.join(HERE, 'figures', 'pareto.png'), dpi=150)
