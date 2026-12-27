"""RP-01/02. Adversarial reductions in the common-target depth forecast."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

import repeat_check

PIN = {
    "check.py": "499f0032596c932ab272e7f01ec70283f908e526520ccb377dbb10f2410d6e57",
    "forecast.py": "3bf025dd5bfad84a2b525463d94662bbe66b173f22f78afe750f157dceac4fe4",
}
TABLE = "lander-moved/tables/whales.csv"
SHA = "00243be18d901d27cc2f64eca07a049083a0fe1d3c68417bc394cd5d17593e64"


def inputs(parent):
    ex = Path(parent).resolve()/"experiments"
    for name, digest in PIN.items():
        assert sha256((ex/"track-gap"/name).read_text().rstrip().encode()).hexdigest() == digest
    assert sha256((ex/TABLE).read_bytes()).hexdigest() == SHA
    sys.path.insert(0, str(ex/"track-gap"))
    import forecast as f
    # Python 3.10 lacks the basic ISO format used in these file names.
    if sys.version_info < (3, 11):
        class BasicDate(f.datetime):
            @classmethod
            def fromisoformat(cls, value):
                parsed = cls.strptime(value, "%Y%m%dT%H%M%S")
                assert parsed.strftime("%Y%m%dT%H%M%S") == value
                return parsed
        f.datetime = BasicDate
    rows, groups = f.load(TABLE)
    z, development, test = f.inputs(rows, groups)
    old, _ = f.means(z, development)
    b = f.learn(old, z)
    assert abs(b-.4108559262) < 1e-10
    assert (len(development), len(old), len(test), sum(int(k) for i, j, k in test)) == (3000, 1228, 3081, 1206)
    assert len(set((i, j) for i, j, _ in test)) == len(test)
    print("development pairs, targets, coefficient", len(development), len(old), f"{b:.10f}")
    print("test pairs, duration pass", len(test), sum(int(k) for i, j, k in test))
    return f, rows, list(map(float, z)), float(b), test


def best(edges, budget=None):
    if not edges or budget == 0:
        return [], 0., 0.
    vertices = sorted({i for a, b, _ in edges for i in (a, b)})
    index = {v: k for k, v in enumerate(vertices)}
    n, m = len(vertices), len(edges)
    rhs = [1.]*n
    rows = [index[v] for i, j, _ in edges for v in (i, j)]
    cols = [k for k in range(m) for _ in range(2)]
    if budget is not None:
        rows.extend([n]*m)
        cols.extend(range(m))
        rhs.append(float(budget))
    constraints = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(rhs), m)).tocsc()
    w = np.array([v for i, j, v in edges])
    # Units are percentage points. Scaling keeps small objective terms visible.
    scale = 100000
    r = milp(-w*scale, integrality=np.ones(m), bounds=Bounds(0, 1),
             constraints=LinearConstraint(constraints, 0., rhs), options={"mip_rel_gap": 0.})
    if not r.success:
        raise RuntimeError(r.message)
    assert np.max(abs(r.x-np.round(r.x))) < 1e-7
    chosen = [e for x, e in zip(r.x, edges) if x > .5]
    assert len({v for i, j, _ in chosen for v in (i, j)}) == 2*len(chosen)
    assert budget is None or len(chosen) <= budget
    loss = fsum(w for i, j, w in chosen)
    bound = -float(r.mip_dual_bound)/scale
    assert abs(loss+r.fun/scale) < 1e-7 and abs(loss-bound) < 1e-7
    return chosen, loss, max(loss, bound)


def selfcheck():
    repeat_check.selfcheck()
    example = [(0, 1, 1.), (0, 2, 2.), (1, 2, 3.), (2, 3, 1.5),
               (1, 4, 1.9), (4, 5, .74), (6, 2, .04)]
    for k in (0, 1, 2, 3, None):
        opt = max(fsum(w for i, j, w in t) for n in range((k if k is not None else len(example))+1)
                  for t in combinations(example, n)
                  if len({v for i, j, _ in t for v in (i, j)}) == 2*n)
        assert abs(best(example, k)[1]-opt) < 1e-10


def sensitivity(f, rows, z, b, test, name):
    weights = name == "equal-date"
    groups, safe = defaultdict(list), defaultdict(list)
    for i, j, keep in test:
        if name == "omit-busy" and rows[j].day in f.HEAVY:
            continue
        groups[j].append(i)
        if keep:
            safe[j].append(i)
    assert len(groups) == (234 if name == "omit-busy" else 634)
    assert len(safe) == (100 if name == "omit-busy" else 362)
    targets = sorted(groups if name == "full" else safe)
    days = Counter(rows[j].day for j in targets)
    weight = {j: 1/days[rows[j].day] if weights else 1 for j in targets}
    denom = fsum(weight[j]*z[j]**2 for j in targets)

    def gain(selected):
        losses = []
        for j in targets:
            zs = [z[i] for i in selected.get(j, [])]
            estimate = b*fsum(zs)/len(zs) if zs else 0.
            losses.append(weight[j]*(z[j]-estimate)**2)
        return 100*(1-fsum(losses)/denom)

    original, duration = gain(groups), gain(safe)
    known = {"common": (12.371699, 1.726448), "omit-busy": (10.376299, 2.462613),
             "full": (12.317869, 1.055740)}
    if name in known:
        assert max(abs(x-y) for x, y in zip((original, duration), known[name])) < 1e-6
    print(name, "targets, dates, original, duration", len(targets), len(days),
          f"{original:.8f} {duration:.8f}")
    allowed = set()
    edges = []
    solo = {}
    for j in targets:
        donors = groups[j]
        total = fsum(z[i] for i in donors)
        n = len(donors)
        base = (z[j]-b*total/n)**2
        for i in donors:
            if i in safe.get(j, ()):
                continue
            if name == "zero-spare" and f.margin(rows[i], rows[j], spare=0) > 0:
                continue
            assert rows[i].last+60 <= rows[j].first
            allowed.add((i, j))
            estimate = b*(total-z[i])/(n-1) if n > 1 else 0.
            change = (z[j]-estimate)**2-base
            w = 100*weight[j]*change/denom
            if w > 0:
                edges.append((i, j, w))
                solo[j] = max(w, solo.get(j, 0.))
    print("allowed, adverse, targets with adverse link", len(allowed), len(edges), len(solo))

    cache = {}
    def optimize(k):
        if k not in cache:
            pairs, loss, bound = best(edges, k)
            discard = {(i, j) for i, j, _ in pairs}
            assert discard <= allowed
            altered = {j: [i for i in groups[j] if (i, j) not in discard] for j in targets}
            outcome = gain(altered)
            assert abs(outcome+loss-original) < 1e-8
            cache[k] = outcome, original-bound, pairs
        return cache[k]

    actual, lower, pairs = optimize(None)
    lp = original-repeat_check.upper(edges)
    loose = original-fsum(solo.values())
    assert max(lp, loose) <= actual+1e-7
    print("minimum, solver lower, fractional lower, reuse earlier",
          f"{actual:.8f} {lower:.8f} {lp:.8f} {loose:.8f}")
    print("pairs, later dates in one optimum", len(pairs), len({rows[j].day for i, j, w in pairs}))
    if name != "common":
        return
    for label, target in (("half", original/2), ("duration", duration), ("zero", 0.)):
        if lower > target:
            print(label, "unreachable")
            continue
        assert actual <= target < original
        left, right = 0, len(pairs)
        while right-left > 1:
            mid = (left+right)//2
            score, bound, _ = optimize(mid)
            if score <= target:
                right = mid
            else:
                assert bound > target
                left = mid
        assert optimize(left)[1] > target >= optimize(right)[0]
        prices = original-repeat_check.upper(edges, left)
        assert prices <= optimize(left)[0]+1e-7
        print(label, "minimum pairs, score, prior budget minimum, prior fractional lower",
              right, f"{optimize(right)[0]:.8f} {optimize(left)[0]:.8f} {prices:.8f}")


def main(parent, stage):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    selfcheck()
    data = inputs(parent)
    tasks = {"primary": ["common"], "challenge": ["omit-busy", "equal-date", "zero-spare", "full"]}
    for name in tasks[stage]:
        sensitivity(*data, name)
    print("Verified disjoint assignments, prediction rebuilds and solver bounds.")


if __name__ == "__main__":
    main(*sys.argv[1:])
