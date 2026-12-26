"""python3 figure.py gulf-other-whales.png    from score.txt, marks-score.txt and together.txt, needs matplotlib"""
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, SOFT, GRID, BLUE, GRAY = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#8a8983"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID})


def line(path, name):
    m = re.search(re.escape(name) + r": ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\), (\d+) pairs", open(path).read())
    return [float(x) for x in m.groups()]


rows = [("One whale and itself, later\ntold by its pulses", line("marks-score.txt", "one whale by its spacing"), GRAY),
        ("Two whales heard together", line("score.txt", "whales heard together"), GRAY),
        ("Two whales, 12 to 90 minutes apart\ntoo far away to be one", line("score.txt", "other whales, 0.2 to 1.5 hours apart"), BLUE),
        ("Two whales, 12 to 90 minutes apart\ntold apart by their pulses", line("marks-score.txt", "two whales by their spacing, 0.2 to 1.5 hours apart"), BLUE),
        ("Two whales, by either of the two", line("together.txt", "two whales by either mark, one whale by neither"), BLUE)]
fig, a = plt.subplots(figsize=(8.6, 3.9))
for i, (_, (m, lo, hi, n), c) in enumerate(rows):
    a.plot([lo, hi], [i, i], color=c, lw=2, solid_capstyle="round", zorder=2)
    a.plot(m, i, "o", ms=9, color=c, mec="white", mew=2, zorder=3)
    a.text(0.86, i, f"{m:+.2f}   {n:,.0f} pairs", va="center", ha="left", fontsize=9.5)
a.axvline(0, color=SOFT, lw=1, zorder=1)
a.set(yticks=range(len(rows)), yticklabels=[r[0] for r in rows], ylim=(len(rows) - 0.5, -0.6), xlim=(-0.1, 0.8), xlabel="how alike their ways are: 0 no relation, 1 always the same, 95% intervals")
a.grid(axis="x", color=GRID, lw=0.8)
a.set_axisbelow(True)
a.tick_params(length=0)
for s in ("top", "right", "left"):
    a.spines[s].set_visible(False)
fig.savefig(sys.argv[1], dpi=170, bbox_inches="tight", facecolor="white")
