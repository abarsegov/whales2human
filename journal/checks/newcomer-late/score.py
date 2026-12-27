"""python3 score.py DIR        the planned score of ../newcomer-course/plan.md on the three tables of cutoff.py. A newcomer without a hunter counts as a forecast of no movement"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "newcomer-course"))
import join as J  # noqa: E402
import newcomer_course as N  # noqa: E402

D, load = Path(sys.argv[1]), {}
BEFORE = N.slope(N.load(N.FIRST), 200)[0]                                       # slope of 2018-2019, fixed before the test
for k in ("same", "cut", "before"):
    (D / k).mkdir(exist_ok=True)
    (D / k / "whales.csv").write_bytes((D / f"{k}.csv").read_bytes())
    N.HERE = J.HERE = D / k
    load[k] = {n: N.load(N.TEST, **kw) for n, kw in (("all newcomers", {}), ("hunters 200 m deeper", dict(deeper=N.DEEPER)))}
    load[k].update({f"to {t}": J.cases(N.TEST, t) for t in ("middle", "nearest")})


def key(c):
    return c["place"], c["h"], c["depth"], tuple(c["v"])


NAME = {"same": "as published", "cut": "later clicks cut before smoothing", "before": "tracks built from earlier clicks only"}
for what in ("all newcomers", "hunters 200 m deeper"):
    for k in load:
        N.say(f"{what}: {NAME[k]}", load[k][what])
for t in ("middle", "nearest"):
    for k in load:
        J.say(f"{t} of the hunters: {NAME[k]}" if t == "middle" else f"nearest hunter: {NAME[k]}", load[k][f"to {t}"])
base = {key(c): c for c in load["same"]["all newcomers"]}
print()
for k in load:
    C = {key(c): c for c in load[k]["all newcomers"]}
    assert set(C) <= set(base)
    m = {q: C[q]["m"] if q in C else np.zeros(2) for q in base}
    zero = sum(c["b"] @ np.linalg.solve(c["A"], c["b"]) for c in base.values())                   # weighted squares of the newcomers' own velocities
    saved = {beta: sum(2 * beta * m[q] @ c["b"] - beta * beta * m[q] @ c["A"] @ m[q] for q, c in base.items()) / zero for beta in (BEFORE,)}
    d = np.array([np.hypot(*(m[q] - base[q]["m"])) for q in base if q in C])
    print(f"{NAME[k]:40s} {len(C)} of {len(base)} newcomers have hunters. Squared error saved with the slope of 2018-2019 ({BEFORE:.2f}), all {len(base)}: {saved[BEFORE]:.1%}. Forecast moved by {np.median(d):.3f} m/s in the middle, {np.percentile(d, 90):.3f} in one of ten, {d.max():.2f} at most")
