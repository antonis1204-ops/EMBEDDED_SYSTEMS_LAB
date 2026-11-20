#!/usr/bin/env python3
# The analysis of all the measurements (R07): the tables of questions 1-4 and the Pareto plots.
# Inputs: runs/R02_board (board: time, perf, ALLOC_STATS), the Massif of the PC (R03, R04, R06) and the size of a
# std::map node (R05). Outputs in runs/R07_analysis: tables.md, pareto_z2/z3/z4 as .png (to look at) and .pdf
# (for the report), and in tex/ the tables of the report as LaTeX (report/main.tex reads them). Each decision of ΑΠΟΦΑΣΕΙΣ.md is one function here: times() A5, perf() A6, footprint() A7,
# pareto() A14, fragmentation() A16.
#   python3 scripts/analysis.py        (needs matplotlib; on Ubuntu: sudo apt install python3-matplotlib)
import os
import re
import statistics

import matplotlib
matplotlib.use('Agg')  # write files, no window
import matplotlib.pyplot as plt
import matplotlib.ticker
plt.rcParams.update({'font.size': 11})  # readable when the figure is scaled to the width of the report
from matplotlib.lines import Line2D

from massif_nms import nms_bytes  # the Massif method of [Z1.3], in the same folder

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RUNS = os.path.join(ROOT, 'runs')
BOARD = os.path.join(RUNS, 'R02_board')
OUT = os.path.join(RUNS, 'R07_analysis')
TEX = os.path.join(OUT, 'tex')

# The 9 DDTs, in the order of scripts/ddts.sh, with the short names of the report
DDTS = re.search(r'DDTS="([^"]*)"', open(os.path.join(ROOT, 'scripts', 'ddts.sh')).read()).group(1).split()
SHORT = {'vector': 'vector', 'single_linked_list': 'SLL', 'double_linked_list': 'DLL',
         'roving_single_linked_list': 'SLLR', 'roving_double_linked_list': 'DLLR',
         'single_linked_list_no_sentinel': 'SLL_NS', 'double_linked_list_no_sentinel': 'DLL_NS',
         'roving_single_linked_list_no_sentinel': 'SLLR_NS', 'roving_double_linked_list_no_sentinel': 'DLLR_NS'}
OWN = ['worst-fit', 'arena', 'first-fit', 'best-fit']
ALLOCATORS = ['glibc'] + OWN
MAX_CLASSES = 9  # the most classes in one frame (runs/R00_prelim/work_counts_output.txt)


def executable(ddt, alloc, flags):
    return f"nms-{'flag-' if flags else ''}{ddt}-{alloc}"


def times(exe):
    """A5: all 60 times (3 executions with runs=20), in ms."""
    values = []
    for rep in (1, 2, 3):
        for line in open(f'{BOARD}/time/{exe}.{rep}.txt'):
            values.append(float(line.split('=')[1]))
    return values


def perf(exe, runs):
    """A6: the mean l2d_cache_refill of `perf stat -r 20` and its +-% (runs=1: the whole program, runs=0: without nms)."""
    text = open(f'{BOARD}/perf/{exe}.runs{runs}.txt').read()
    found = re.search(r'([\d,]+)\s+l2d_cache_refill:u\s+\(\s*\+-\s*([\d.]+)%', text)
    return int(found.group(1).replace(',', '')), float(found.group(2))


def read_stats():
    """ALLOC_STATS: the 10 pairs (mmap_bytes, malloc_bytes) of every -stats executable."""
    stats = {}
    for line in open(f'{BOARD}/stats.txt'):
        exe, mmap_part, malloc_part = line.split()
        stats.setdefault(exe, []).append((int(mmap_part.split('=')[1]), int(malloc_part.split('=')[1])))
    return stats


def read_map_nodes():
    """R05: what nms() still keeps in glibc with our allocators, the std::map nodes: 9 x the node size of each DDT."""
    nodes = {}
    for line in open(f'{RUNS}/R05_massif_alloc/map_node_size_output.txt'):
        words = line.split()  # vector sizeof(Dets) 32 map node 72 B
        nodes[words[0]] = MAX_CLASSES * int(words[-2])
    return nodes


def read_massif():
    """The bytes of nms() at the Massif peak (glibc): the original (R03), question 2 (R04), question 4 (R06)."""
    nms = {'nms-orig': nms_bytes(f'{RUNS}/R03_orig/ms_print_orig.txt')[2]}
    for ddt in DDTS:
        nms[executable(ddt, 'glibc', False)] = nms_bytes(f'{RUNS}/R04_ddt/massif/ms_print-{ddt}-glibc.txt')[2]
        nms[executable(ddt, 'glibc', True)] = nms_bytes(f'{RUNS}/R06_flags/massif/ms_print-flag-{ddt}-glibc.txt')[2]
    return nms


STATS = read_stats()
MAP_NODES = read_map_nodes()
MASSIF = read_massif()


def footprint(exe, ddt, alloc):
    """A7, in bytes: (mean, min, max). glibc: the nms() of Massif. Ours: mmap_bytes + the std::map nodes, over 10 runs."""
    if alloc == 'glibc':
        return MASSIF[exe], MASSIF[exe], MASSIF[exe]
    values = [mmap_bytes + MAP_NODES[ddt] for mmap_bytes, _ in STATS[exe]]
    return statistics.mean(values), min(values), max(values)


def fragmentation(exe):
    """A16: the part of the memory taken with mmap that is never in use, 1 - malloc_bytes / mmap_bytes, per run:
    (mean, min, max)."""
    values = [1 - malloc_bytes / mmap_bytes for mmap_bytes, malloc_bytes in STATS[exe]]
    return statistics.mean(values), min(values), max(values)


def point(ddt, alloc, flags):
    """All the numbers of one executable."""
    exe = 'nms-orig' if ddt == 'orig' else executable(ddt, alloc, flags)
    t = times(exe)
    l2d_1, pct_1 = perf(exe, 1)
    l2d_0, pct_0 = perf(exe, 0)
    p = {'exe': exe, 'ddt': ddt, 'alloc': alloc, 'flags': flags,
         'time': statistics.mean(t), 'var': statistics.variance(t), 'sd': statistics.stdev(t),
         'l2d_1': l2d_1, 'pct_1': pct_1, 'l2d_0': l2d_0, 'pct_0': pct_0, 'l2d_nms': l2d_1 - l2d_0}
    if ddt == 'orig':
        p['fp'] = p['fp_min'] = p['fp_max'] = MASSIF[exe]
    else:
        p['fp'], p['fp_min'], p['fp_max'] = footprint(exe, ddt, alloc)
    return p


def pareto(points):
    """A14: the points that no other point beats, i.e. no other point has smaller or equal footprint AND time with one
    of the two smaller. Both are minimized. Sorted by footprint, for the curve."""
    front = []
    for p in points:
        beaten = any(q['fp'] <= p['fp'] and q['time'] <= p['time'] and (q['fp'] < p['fp'] or q['time'] < p['time'])
                     for q in points)
        if not beaten:
            front.append(p)
    return sorted(front, key=lambda p: p['fp'])


# ---------------------------------------------------------------- numbers in the Greek format of the report

def gr(x, decimals=0):
    """12345.678 -> '12.345,68' (thousands with '.', decimals with ',')."""
    text = f'{x:,.{decimals}f}'
    return text.replace(',', ' ').replace('.', ',').replace(' ', '.')


def label(p):
    return 'αρχική' if p['ddt'] == 'orig' else f"{SHORT[p['ddt']]} + {p['alloc']}"


def values_with_counts(values):
    """[a, a, b] -> 'a ×2, b ×1' (for the counters that change from run to run)."""
    return ', '.join(f'{gr(v)} ×{values.count(v)}' for v in sorted(set(values)))


# ---------------------------------------------------------------- plots

# The look of the Pareto plots of the first lab: every point in grey, the Pareto front as a red staircase with red dots,
# the original version as a black star and, in Z4, the points with flags as blue crosses. Red and blue pass the
# colour-blind checks. Which DDT and allocator each point of the front is, is in the tables of the report.
GREY, RED, BLUE = '#c8c8c4', '#e34948', '#2a78d6'


def draw(ax, points, front, numbers, crosses=()):
    """The points, the Pareto front and, next to the points of the front, their numbers (`numbers`: point -> number),
    which are the numbers of the tables of the report."""
    for p in points:
        x, y = p['fp'] / 1024, p['time']
        if p['ddt'] == 'orig':
            ax.plot(x, y, '*', ms=12, color='black', zorder=4)
        elif p in crosses:
            ax.plot(x, y, 'x', ms=7, mew=1.6, color=BLUE, zorder=3)
        else:
            ax.plot(x, y, 'o', ms=5, color=GREY, zorder=2)
    xs, ys = [p['fp'] / 1024 for p in front], [p['time'] for p in front]
    ax.step(xs, ys, where='post', color=RED, lw=1.8, zorder=5)
    ax.plot(xs, ys, 'o', ms=5.5, color=RED, zorder=6)
    for p, n in numbers:
        ax.annotate(str(n), (p['fp'] / 1024, p['time']), textcoords='offset points', fontsize=10, zorder=7,
                    xytext=(6, 3) if n % 2 else (6, -13),  # up and down in turn, so that close numbers do not overlap
                    bbox=dict(boxstyle='square,pad=0.05', fc='white', ec='none', alpha=0.85))
    ax.set_xlabel('Memory footprint της nms() (KB)')
    ax.set_ylabel('Χρόνος εκτέλεσης (ms)')
    ax.grid(color='#e6e6e3', lw=0.8)
    ax.set_axisbelow(True)


def save(fig, name):
    for ext in ('png', 'pdf'):
        # without a creation date, so that the same data give the same file
        fig.savefig(f'{OUT}/{name}.{ext}', dpi=150, bbox_inches='tight',
                    metadata={'CreationDate': None} if ext == 'pdf' else None)
    plt.close(fig)


def plot(name, points, names, crosses=()):
    """Two parts: all the points, with a logarithmic footprint axis (128, 256, 512, 1024 KB), and a zoom on the lists,
    where the Pareto front is. `names`: the legend labels of the grey points, of the crosses and of the front. The
    points of the front are numbered by footprint, as in the tables of the report."""
    front = pareto(points)
    near = [p for p in points if p['fp'] < 200 * 1024 and p['time'] < 120]
    numbered = list(zip(front, range(1, len(front) + 1)))
    fig, (whole, zoom) = plt.subplots(1, 2, figsize=(10, 4.4))
    draw(whole, points, front, [(p, n) for p, n in numbered if p not in near], crosses)
    whole.set_xscale('log', base=2)
    whole.set_xticks([t for t in (128, 256, 512, 1024) if t < max(p['fp'] for p in points) / 1024 * 1.2])
    whole.xaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    whole.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    whole.set_xlim(left=120)
    whole.set_title('Όλα τα σημεία', fontsize=12)
    draw(zoom, near, [p for p in front if p in near], [(p, n) for p, n in numbered if p in near], crosses)
    zoom.set_title('Μεγέθυνση στις λίστες', fontsize=12)
    handles = [Line2D([], [], ls='none', marker='o', ms=5, color=GREY, label=names[0])]
    if crosses:
        handles.append(Line2D([], [], ls='none', marker='x', ms=7, mew=1.6, color=BLUE, label=names[1]))
    handles += [Line2D([], [], color=RED, lw=1.8, marker='o', ms=5.5, label=f'{names[-1]} ({len(front)})'),
                Line2D([], [], ls='none', marker='*', ms=11, color='black', label='αρχική έκδοση')]
    fig.subplots_adjust(bottom=0.24, wspace=0.28)
    fig.legend(handles=handles, loc='lower center', ncol=len(handles), fontsize=10)
    save(fig, name)
    return front


# ---------------------------------------------------------------- tables

def table_rows(points, front, with_counters):
    columns = ['DDT + allocator', 'footprint (B)', 'χρόνος, μέσος (ms)', 'variance (ms²)', 'τυπ. απόκλιση (ms)',
               'L2 refills nms()']
    if with_counters:
        columns.append('malloc_bytes + map (B)')
    columns.append('Pareto')
    rows = ['| ' + ' | '.join(columns) + ' |', '|' + '---|' * len(columns)]
    for p in points:
        fp = gr(p['fp']) if p['fp_min'] == p['fp_max'] else f"{gr(p['fp'])} ({gr(p['fp_min'])}–{gr(p['fp_max'])})"
        cells = [label(p), fp, gr(p['time'], 2), gr(p['var'], 4), gr(p['sd'], 3), gr(p['l2d_nms'])]
        if with_counters:
            if p['alloc'] in OWN:
                cells.append(values_with_counts([b + MAP_NODES[p['ddt']] for _, b in STATS[p['exe']]]))
            else:
                cells.append('—')
        cells.append('✔' if p in front else '')
        rows.append('| ' + ' | '.join(cells) + ' |')
    return rows


# ---------------------------------------------------------------- LaTeX tables of the report

def tex_table(name, columns, align, rows, groups=()):
    """Writes tex/<name>.tex: one booktabs tabular, with a midrule before each row number in `groups`."""
    lines = [r'\begin{tabular}{' + align + '}', r'\toprule', ' & '.join(columns) + r' \\', r'\midrule']
    for i, cells in enumerate(rows):
        if i in groups:
            lines.append(r'\midrule')
        lines.append(' & '.join(cells) + r' \\')
    lines += [r'\bottomrule', r'\end{tabular}']
    open(f'{TEX}/{name}.tex', 'w').write('\n'.join(lines) + '\n')


def tex_name(p):
    return 'αρχική' if p['ddt'] == 'orig' else SHORT[p['ddt']].replace('_', r'\_')


def tex_cells(p, front):
    """DDT, allocator, footprint (with a dagger if it changes from run to run), time, variance, L2 refills, Pareto."""
    fp = gr(p['fp']) + (r'$^\dagger$' if p['fp_min'] != p['fp_max'] else '')
    alloc = '—' if p['ddt'] == 'orig' else p['alloc']
    return [tex_name(p), alloc, fp, gr(p['time'], 2), gr(p['var'], 4), gr(p['l2d_nms']),
            r'$\checkmark$' if p in front else '']


def tex_counters(p, with_fragmentation):
    """DDT, allocator, mmap_bytes and malloc_bytes of the 10 runs, and the fragmentation of A16."""
    pairs = STATS[p['exe']]
    def tex_values(values):  # the value alone if all 10 runs agree, otherwise every value with ×times
        return gr(values[0]) if len(set(values)) == 1 else values_with_counts(values)
    cells = [tex_name(p), p['alloc'], tex_values([a for a, _ in pairs]), tex_values([b for _, b in pairs])]
    if with_fragmentation:
        cells.append(gr(fragmentation(p['exe'])[0] * 100, 1) + r'\,\%')
    return cells


def write_tex(orig, z2, z3, z4, front2, front3, front4):
    os.makedirs(TEX, exist_ok=True)
    head = ['DDT', 'allocator', 'footprint (B)', 'χρόνος (ms)', 'variance (ms²)', 'αστοχίες L2', 'Pareto']
    tex_table('z2', head, 'llrrrrc', [tex_cells(p, front2) for p in [orig] + z2], groups=[1])
    tex_table('z3', head, 'llrrrrc', [tex_cells(p, front3) for p in [orig] + z3], groups=range(1, 46, 9))
    rows = []
    for p3, p4 in zip(z3, z4):
        cells = tex_cells(p4, front4)
        change = (p4['time'] / p3['time'] - 1) * 100
        sign = '+' if change > 0 else '−'  # a real minus sign, not a hyphen
        rows.append(cells[:6] + [sign + gr(abs(change), 1) + r'\,\%', cells[6]])
    tex_table('z4', head[:6] + ['έναντι Ζ3', 'Pareto'], 'llrrrrrc', rows, groups=range(9, 45, 9))
    counters = ['DDT', 'allocator', r'mmap\_bytes', r'malloc\_bytes (αιχμή)']
    tex_table('z3_counters', counters, 'llrr', [tex_counters(p, False) for p in z3 if p['alloc'] in OWN],
              groups=range(9, 36, 9))
    tex_table('z4_counters', counters + ['fragmentation'], 'llrrr',
              [tex_counters(p, True) for p in z4 if p['alloc'] in OWN], groups=range(9, 36, 9))


def main():
    os.makedirs(OUT, exist_ok=True)
    orig = point('orig', 'glibc', False)
    z2 = [point(d, 'glibc', False) for d in DDTS]
    z3 = [point(d, a, False) for a in ALLOCATORS for d in DDTS]  # z3 includes the 9 glibc points of z2
    z4 = [point(d, a, True) for a in ALLOCATORS for d in DDTS]

    front2 = plot('pareto_z2', [orig] + z2, ['τα 9 DDT με glibc', 'καμπύλη Pareto'])
    front3 = plot('pareto_z3', [orig] + z3, ['9 DDT × 5 allocators (45)', 'καμπύλη Pareto'])
    front4 = plot('pareto_z4', [orig] + z4 + z3, ['Ζ3, με erase (45)', 'Ζ4, με flags (45)', 'καμπύλη Pareto της ένωσης'],
                  crosses=z4)

    out = ['# R07 — Ανάλυση των μετρήσεων (παράγεται από το `scripts/analysis.py`· μην το διορθώνεις με το χέρι)', '',
           'Χρόνος: μέσος όρος, variance και τυπική απόκλιση των 60 τιμών (3 εκτελέσεις × runs=20, Α5). L2 refills nms():',
           'perf runs=1 μείον runs=0 (Α6). Footprint: glibc = nms() του Massif· δικοί μας allocators = mmap_bytes + κόμβοι',
           'του std::map, μέσος όρος των 10 εκτελέσεων και, αν αλλάζει, (ελάχιστο–μέγιστο) (Α7). Pareto: ελαχιστοποίηση',
           'footprint και χρόνου (Α14). Αριθμοί σε ελληνική μορφή (χιλιάδες με «.», δεκαδικά με «,»).', '']
    out += ['## Ζ1 — Αρχική έκδοση', '']
    out += table_rows([orig], [], False)
    out += ['', f"perf: runs=1 {gr(orig['l2d_1'])} (±{gr(orig['pct_1'], 2)}%), runs=0 {gr(orig['l2d_0'])} "
            f"(±{gr(orig['pct_0'], 2)}%).", '']

    out += ['## Ζ2 — 9 DDT με glibc (με την αρχική για σύγκριση)', '']
    out += table_rows([orig] + z2, front2, False)
    fastest = min(z2, key=lambda p: p['time'])
    smallest = min(z2, key=lambda p: p['fp'])
    out += ['', f"Ελάχιστος χρόνος: {label(fastest)} ({gr(fastest['time'], 2)} ms). "
            f"Ελάχιστο footprint: {label(smallest)} ({gr(smallest['fp'])} B).", '']

    out += ['## Ζ3 — 9 DDT × 5 allocators', '']
    out += table_rows([orig] + z3, front3, True)
    out += ['', '### Ζ3 — μετρητές ALLOC_STATS (10 εκτελέσεις· «×n» = πόσες φορές βγήκε η τιμή)', '',
            '| DDT + allocator | mmap_bytes | malloc_bytes (αιχμή) |', '|---|---|---|']
    for p in z3:
        if p['alloc'] in OWN:
            pairs = STATS[p['exe']]
            out.append(f"| {label(p)} | {values_with_counts([a for a, _ in pairs])} | "
                       f"{values_with_counts([b for _, b in pairs])} |")

    out += ['', '## Ζ4 — εκδοχή με flags, 9 DDT × 5 allocators', '',
            'Pareto: της ένωσης Ζ3 + Ζ4 (Α15)· ✔ = σημείο του Ζ4 πάνω στην καμπύλη.', '']
    out += table_rows([orig] + z4, front4, True)
    out += ['', '### Ζ4 — αλλαγή σε σχέση με το Ζ3 (ίδιο DDT και allocator)', '',
            '| DDT + allocator | χρόνος Ζ3 → Ζ4 (ms) | μεταβολή χρόνου | footprint Ζ3 → Ζ4 (B) | μεταβολή footprint |',
            '|---|---|---|---|---|']
    for p3, p4 in zip(z3, z4):
        out.append(f"| {label(p4)} | {gr(p3['time'], 2)} → {gr(p4['time'], 2)} | {gr((p4['time'] / p3['time'] - 1) * 100, 1)}% "
                   f"| {gr(p3['fp'])} → {gr(p4['fp'])} | {gr((p4['fp'] / p3['fp'] - 1) * 100, 1)}% |")
    on_front3 = [label(p) for p in front4 if p in z3]
    out += ['', f"Σημεία του Ζ3 που μένουν στην καμπύλη της ένωσης: {', '.join(on_front3) if on_front3 else 'κανένα'}.", '']

    out += ['### Ζ4 — fragmentation των δικών μας allocators (Α16)', '',
            '1 − malloc_bytes / mmap_bytes ανά εκτέλεση: μέσος όρος (ελάχιστο–μέγιστο, αν αλλάζει).', '',
            '| DDT + allocator | mmap_bytes | malloc_bytes | 1 − malloc/mmap |', '|---|---|---|---|']
    for p in z4:
        if p['alloc'] in OWN:
            pairs = STATS[p['exe']]
            mean, low, high = fragmentation(p['exe'])
            share = f"{gr(mean * 100, 1)}%"
            if gr(low * 100, 1) != gr(high * 100, 1):  # a range only if it shows at one decimal
                share += f" ({gr(low * 100, 1)}–{gr(high * 100, 1)}%)"
            out.append(f"| {label(p)} | {values_with_counts([a for a, _ in pairs])} | "
                       f"{values_with_counts([b for _, b in pairs])} | {share} |")
    out += ['', 'Internal fragmentation ανά κόμβο λίστας (υπολογισμός, Α16): block = ζητημένο + header 16 B (free-list',
            'allocators) ή χωρίς header (arena), στρογγυλεμένο στα 16.', '',
            '| κόμβος | ζητημένο (B) | block free-list (B) | internal | block arena (B) | internal |', '|---|---|---|---|---|---|']
    for node, size in (('SLL, SLLR (next + Detection)', 160), ('DLL, DLLR (next, prev + Detection)', 168)):
        block = (16 + size + 15) // 16 * 16
        arena = (size + 15) // 16 * 16
        out.append(f'| {node} | {size} | {block} | {gr((block - size) / block * 100, 1)}% | {arena} | '
                   f'{gr((arena - size) / arena * 100, 1)}% |')

    out += ['', '## Α5 — το 1ο run κάθε εκτέλεσης', '']
    excess, change = [], []
    for p in [orig] + z3 + z4:
        values = times(p['exe'])
        for rep in range(3):
            run = values[rep * 20:(rep + 1) * 20]
            excess.append((run[0] / statistics.mean(run[1:]) - 1) * 100)
        without_first = values[1:20] + values[21:40] + values[41:60]
        change.append(abs(statistics.mean(values) / statistics.mean(without_first) - 1) * 100)
    out += [f'1ο run έναντι των άλλων 19 της ίδιας εκτέλεσης: διάμεσος {gr(statistics.median(excess), 2)}%, '
            f'από {gr(min(excess), 2)}% έως {gr(max(excess), 2)}% ({len(excess)} εκτελέσεις).',
            f'Μεταβολή του μέσου όρου (απόλυτη) αν αφαιρεθούν τα 1α runs: διάμεσος {gr(statistics.median(change), 2)}%, '
            f'το πολύ {gr(max(change), 2)}%.', '']
    open(f'{OUT}/tables.md', 'w').write('\n'.join(out))
    write_tex(orig, z2, z3, z4, front2, front3, front4)
    print(f'written {OUT}/tables.md, pareto_z2/z3/z4 (.png, .pdf) and the LaTeX tables in {TEX}')


if __name__ == '__main__':
    main()
