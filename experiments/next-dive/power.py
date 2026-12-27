"""How many runs of dates does the test need? Runs of the development year are drawn again, the next pace is made anew with a known share of the others.

    python3 power.py CASES.csv"""
import sys

import numpy as np

import next_dive as N

rng = np.random.default_rng(3)
d = N.table(sys.argv[1:])
m = np.isfinite(d["others"])
y, x, o = (np.log(d[k][m]) for k in ("next", "last", "others"))
run = N.runs(d["start"][m], ["a"] * m.sum())
w = N.weight(run)
both = N.fit(y, [x, o], w)
rest = y - N.say(both, [x, o])
B0, B1 = N.fit(y, [x], w), both
N.REPS = 1000
print(f"{m.sum()} cases, {run.max() + 1} runs, cases in each: {sorted(np.bincount(run))[::-1]}")
for part in (1.0, 0.75, 0.5):
    B1 = np.append(B0, 0) + part * (both - np.append(B0, 0))
    print(f"formula that goes {part:.0%} of the way: {np.round(B1, 3).tolist()}")
    for share in (0, 0.07, 0.14, 0.20):
      # the own part keeps the pace of the whale itself, so that a share of 0 is a world in which the others tell nothing beside it
      line = []
      for K in (12, 24, 36, 48):
          won, gain = 0, []
          for _ in range(400):
              i, r = [], []
              for j, k in enumerate(rng.integers(run.max() + 1, size=K)):
                  q = np.flatnonzero(run == k)
                  i.append(q), r.append(np.full(len(q), j))
              i, r = np.concatenate(i), np.concatenate(r)
              s = rng.choice([-1, 1], K)[r]                                    # errors of a run keep their likeness, their sign is drawn
              yy = B0[0] + (B0[1] - share * 0.5) * x[i] + share * o[i] + s * rest[i] if share else N.say(B0, [x[i]]) + s * rest[i]
              c = np.average(yy - N.say(B0, [x[i]]), weights=N.weight(r)) if share else 0.0
              g, p, *_ = N.judge(yy - c - N.say(B0, [x[i]]), yy - c - N.say(B1, [x[i], o[i]]), r, rng)
              won += p < 0.025
              gain.append(g)
          line.append(f"{K} runs {won / 4:.0f}% (gain {np.median(gain):+.0%})")
      print(f"share {share:.2f}: found in " + ", ".join(line))
