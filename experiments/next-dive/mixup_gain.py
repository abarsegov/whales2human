"""What gain would mix-ups of whales give by themselves? As power.py with a share of 0, but in a part of the cases the next dive is that of the others.

    python3 mixup_gain.py CASES.csv"""
import json
import sys
from pathlib import Path

import numpy as np

import next_dive as N

rng = np.random.default_rng(4)
B = json.load(open(Path(__file__).with_name("formulas.json")))
d = N.table(sys.argv[1:])
m = np.isfinite(d["others"])
y, x, o = (np.log(d[k][m]) for k in ("next", "last", "others"))
run = N.runs(d["start"][m], ["a"] * m.sum())
rest = y - N.say(N.fit(y, [x, o], N.weight(run)), [x, o])
N.REPS = 1000
for part in (0, .04, .08, .15, .25):
    line = []
    for K in (24, 32, 40):
        won, gain, share = 0, [], []
        for _ in range(400):
            i, r = [], []
            for j, k in enumerate(rng.integers(run.max() + 1, size=K)):
                q = np.flatnonzero(run == k)
                i.append(q), r.append(np.full(len(q), j))
            i, r = np.concatenate(i), np.concatenate(r)
            wrong = rng.random(len(i)) < part
            yy = N.say(B["own"], [np.where(wrong, o[i], x[i])]) + rng.choice([-1, 1], K)[r] * rest[i]
            g, p, *_ = N.judge(yy - N.say(B["own"], [x[i]]), yy - N.say(B["both"], [x[i], o[i]]), r, rng)
            won += p < 0.025
            gain.append(g)
            share.append(N.fit(yy, [x[i], o[i]], N.weight(r))[-1])
        line.append(f"{K} runs: passes in {won / 4:.0f}%, gain {np.median(gain):+.1%} ({np.percentile(gain, 5):+.1%} to {np.percentile(gain, 95):+.1%}), fitted share {np.median(share):+.2f}")
    print(f"{part:.0%} of the next dives are another whale's. " + ". ".join(line), flush=True)
