"""Compare the narrow control margin to changes from solving the fits another way."""
from collections import Counter
from itertools import cycle
from pathlib import Path
import json
import runpy
import sys

import numpy as np

d = Path(__file__).resolve().parent
q = runpy.run_path(str(d/"joint.py"))
p = q["parent"](sys.argv[1])
tr, graph, rows, (base, resid, slope) = q["inputs"](p)
days = sorted(set(r.group for r in rows))
counts = Counter(r.b for r in rows)
x = np.array([r.x + [r.nearest()] for r in rows])
y = np.array([r.y for r in rows])
weight = np.array([1/counts[r.b] for r in rows])
ctrl = np.empty(len(rows))
ref = np.empty(len(rows))
err_bound = np.empty(len(rows))
for day, other in zip(days,days[1:]+days[:1]):
    test = np.array([r.group == day for r in rows])
    train = x[~test]
    xtw = train.T * weight[~test]
    beta = np.linalg.solve(xtw @ train, xtw @ y[~test])
    def ordered(g):
        return sorted([i for i,r in enumerate(rows) if r.group == g],
                      key=lambda i:(rows[i].t,rows[i].b))
    for i,j in zip(ordered(day),cycle(ordered(other))):
        alt = y[i] - x[i,:-1] @ beta[:-1]
        ctrl[i] = alt - beta[-1]*x[j,-1]
        ref[i] = resid[i] - slope[i]*x[j,-1]
        # Every retained mean is within the range of the earlier paces.
        m = max(map(abs, rows[i].earlier.values()))
        change = abs(resid[i]-alt)+abs(slope[i]-beta[-1])*m
        err_bound[i] = change*(2*(abs(resid[i])+abs(slope[i])*m)+change)
record = json.loads((d/"certificate.json").read_text())
assert all(f["upper"] - f["joint"] < 1e-10 for panel in record.values() for f in panel)
margin = weight @ (ref**2) - sum(f["upper"] for f in record["all"])
delta = weight @ err_bound + abs(weight @ (ref**2 - ctrl**2))
print("cycled minus worst loss",format(margin, ".10f"))
print("refit perturbation estimate for the comparison",format(delta, ".4g"))
assert delta < 1e-9 and margin > .001
