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
fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.8))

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
            ax.plot(x, y, 'x', ms=8, mew=2, color='#2a78d6', zorder=2.5)   # above the grey points (D3 sits on D4-D6)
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
    # οι ετικέτες: των x δίπλα τους, των σημείων της καμπύλης από πάνω, των υπόλοιπων από κάτω,
    # και προς το κέντρο του γραφήματος, ώστε να μην πέφτουν η μία πάνω στην άλλη
    middle = (max(p[0] for p in points) + min(p[0] for p in points)) / 2
    on_front = [p[2] for p in front]
    for x, y, names in labels:
        dx = -5 if x > middle else 5
        if all(n in NOT_IMPLEMENTABLE for n in names):
            dy, va = 0, 'center'
        elif any(n in on_front for n in names):
            dy, va = 4, 'bottom'
        else:
            dy, va = -4, 'top'
        ax.annotate(', '.join(sorted(names)), (x, y), textcoords='offset points', xytext=(dx, dy),
                    ha='right' if dx < 0 else 'left', va=va, fontsize=9,
                    bbox=dict(boxstyle='square,pad=0.05', fc='white', ec='none', alpha=0.85))
    ax.set_yscale('log')
    ax.set_xlabel(res + ' (BRAM_18K)' if res == 'BRAM' else res)
    ax.set_ylabel('Κύκλοι ρολογιού')
    ax.grid(color='#e6e6e3', lw=0.8)
    ax.set_axisbelow(True)

fig.tight_layout()
os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
fig.savefig(os.path.join(HERE, 'figures', 'pareto.pdf'), metadata={'CreationDate': None})
fig.savefig(os.path.join(HERE, 'figures', 'pareto.png'), dpi=300)   # for the Word file
