"""FL226. Simultaneous bounds using fixed predictions for unscored issues."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import rebuild, weights


def agrees(r, y):
    return int((r["recent"] > 1e-12 and y == 1) or (r["recent"] < -1e-12 and y == 0))


def gains(r, d, y):
    a, b, c = map(F, r["p"])
    return ((a-b)*(a+b-2*y)/d, (c-b)*(c+b-2*y)/d)


def pareto(states):
    # No common suffix can improve both coordinates of a dominated state.
    best, out = None, []
    for a, b, seq in sorted(states, reverse=True):
        if best is None or b > best:
            out.append((a, b, seq))
            best = b
    return out


def optimize(opts):
    front = {0: [(0, 0, ())]}
    for row in opts:
        new = defaultdict(list)
        for k, states in front.items():
            for a, b, c, label in row:
                new[k+c].extend((s+a, t+b, seq+(label,)) for s, t, seq in states)
        front = {k: pareto(v) for k, v in new.items()}
    return front


def score_map(front, x, y):
    return {k: max(min(a+x, b+y) for a, b, _ in rows) for k, rows in front.items()}


def check():
    toy = [[(i, -i, 1, 2), (i+1, -i-3, 0, 1), (-2, i, 0, 0)] for i in range(1, 6)]
    scored = defaultdict(list)
    for choices in product(*toy):
        a, b, c, _ = zip(*choices)
        scored[sum(c)].append(min(sum(a)+2, sum(b)-1))
    assert score_map(optimize(toy), 2, -1) == {k: max(v) for k, v in scored.items()}


def show(pair, den=1):
    return " ".join(f"{float(x/den):+.8f}" for x in pair)


def bounds(rows):
    wt = weights(rows)
    measured = [(r, d) for r, d in zip(rows, wt) if r["y"] is not None]
    lost = [(r, d) for r, d in zip(rows, wt) if r["y"] is None]
    print("panel issues files blocks", len(rows), len({r["key"] for r in rows}),
          len({r["block"] for r in rows}))
    base = tuple(map(sum, zip(*(gains(r, d, F(r["y"])) for r, d in measured))))
    mass = sum(F(1, d) for _, d in measured)
    print("measured mass", f"{float(mass):.6f}", "weighted contribution", show(base))
    print("observed renormalized", show([x/mass for x in base]),
          "strict agreements", sum(agrees(r, r["y"]) for r, _ in measured), "of", len(measured))
    for i, group in enumerate(sorted({r["block"] for r in rows}), 1):
        part = [(r, d) for r, d in zip(rows, wt) if r["block"] == group]
        counts = Counter(r["reason"] for r, _ in part)
        gain = [sum(gains(r, d, F(r["y"]))[j] for r, d in part if r["y"] is not None)
                for j in (0, 1)]
        print("block", i, counts["measured"], counts["missing"], counts["speed"], show(gain))
    changes = [[(*gains(r, d, F(t, 2)), agrees(r, F(t, 2)), t) for t in (0, 1, 2)]
               for r, d in lost]
    den = lcm(*(v.denominator for row in changes for step in row for v in step[:2]),
              base[0].denominator, base[1].denominator)
    a, b = (int(x*den) for x in base)
    opts = [[(int(x*den), int(y*den), k, t) for x, y, k, t in row] for row in changes]
    front = optimize(opts)
    by_k = score_map(front, a, b)
    assert by_k == score_map(optimize(opts[::-1]), a, b)
    best, r1, r2, k, cert = max((min(a+x, b+y), a+x, b+y, k, seq)
                                for k, sub in front.items() for x, y, seq in sub)
    for j, init in enumerate((a, b)):
        lo, hi = [init+sum(fn(q[j] for q in menu) for menu in opts) for fn in (min, max)]
        assert max(s[j]+init for sub in front.values() for s in sub) == hi
        assert lo <= (r1, r2)[j] <= hi
        print("own" if not j else "stale", "marginal", show((lo, hi), den))
    print("joint maximum and witness gains", show((best, r1, r2), den))
    print("fewest strict agreements out of", len(lost), "for >0 and >=0.01",
          min((k for k, v in by_k.items() if v > 0), default=None),
          min((k for k, v in by_k.items() if 100*v >= den), default=None))
    assert max(by_k.values()) == best
    # Independent rescore with direct squared losses on a common witness.
    answers = [(r, d, F(r["y"])) for r, d in measured]
    answers.extend((r, d, F(t, 2)) for (r, d), t in zip(lost, cert))
    losses = [sum((F(r["p"][j])-y)**2/d for r, d, y in answers) for j in range(3)]
    assert (losses[0]-losses[1], losses[2]-losses[1]) == (F(r1, den), F(r2, den))
    assert k == sum(agrees(r, F(t, 2)) for (r, _), t in zip(lost, cert))
    print("witness strict, ties, disagree", k, cert.count(1), len(lost)-k-cert.count(1))


def main():
    check()
    rows = rebuild()
    bounds(rows)
    bounds([r for r in rows if r["reason"] != "speed"])
    print("exhaustive toy, reverse frontier, marginal bounds and witness rescoring checked")


if __name__ == "__main__":
    main()
