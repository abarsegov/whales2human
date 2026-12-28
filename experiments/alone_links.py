"""Clayoquot eligibility, overlap and algebraic checks. No current vectors required."""
from collections import Counter
from hashlib import sha1
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacific_current as pc
import uln_verify

OBSERVED = np.array([[.10, .27, -.09], [-.10, .20, -.27]])
# all, unpaired. Hourly, slow (25 hours), residual.


def panel(path, report):
    raw = report.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == "e0bd7ca97f92e8df4054f33f5b33b183fa47c909"
    files = {k: v for k, v in pc.load(path).items() if pc.site(k) == "CQSH"}
    tracks = {(r, i): x for r, d in files.items() for i, x in d.items()}
    runs = pc.grouped(files)
    names = pc.chains(files)
    members = {(r, k) for group in runs for r, i, j, *_ in group for k in (i, j)}
    assert len(members) == 165 and sum(map(len, runs)) == 131
    other, paired = uln_verify.verify(files)
    assert names == other and members == paired
    eligible = {k for k, v in tracks.items() if len(v) >= 6}
    p, u = eligible & members, eligible - members
    assert len(u) >= 233 and len(p) >= 147
    date = {k: pc.date(k[0]).date() for k in tracks}
    block, prev, idx = {}, None, -1
    for day in sorted({date[k] for k in eligible}):
        if prev is None or (day - prev).days > 1:
            idx += 1
        block[day], prev = idx, day
    fields = {
        "name": names,
        "recording": {k: k[0] for k in tracks},
        "hour": {k: pc.date(k[0]).replace(minute=0, second=0) for k in tracks},
        "date": date,
        "run": {k: block.get(date[k], ("outside", date[k])) for k in tracks},
    }
    return files, tracks, members, eligible, p, u, fields


def units(keys, lookup):
    return {lookup[k] for k in keys}


def counts(tracks, eligible, p, u, fields):
    print("both panel implementations agree on names and pair membership")
    print("rows before current coverage / names / dates / median abs drift / excess rows")
    for label, keys, n, names, days, drift in [
            ("all", eligible, 380, 168, 68, .109), ("unpaired", u, 233, 139, 66, .105),
            ("paired", p, 147, None, None, None)]:
        nn = len(units(keys, fields["name"]))
        nd = len(units(keys, fields["date"]))
        d = np.median([abs(pc.rate(tracks[k])[1]) for k in keys])
        print(label, len(keys), nn, nd, "%.8f" % d, len(keys) - n)
        if names is not None:
            assert 0 <= nn - names <= len(keys) - n
            assert 0 <= nd - days <= len(keys) - n
            if len(keys) == n:
                assert (nn, nd, round(float(d), 3)) == (names, days, drift)


def overlap(members, p, u, fields):
    for label, compare, missing in [("paired six-window", p, len(p) - 147),
                                    ("all original paired", members, 0)]:
        print(label, "shared units min max / unpaired rows touching min max")
        touched, at_risk = {}, {}
        for field, lookup in fields.items():
            common = units(compare, lookup) & units(u, lookup)
            hit = {k for k in u if lookup[k] in common}
            touched[field] = hit
            # Removing one paired row can release at most one group of U rows.
            risk = sum(sorted(Counter(lookup[k] for k in hit).values(), reverse=True)[:missing])
            at_risk[field] = risk
            lo = max(0, len(common) - (len(u)-233) - missing)
            hi = len(common)
            if compare is p and field in ("name", "date"):
                gap = 29 if field == "name" else 2
                lo = max(lo, len(units(p, lookup)) - missing - gap)
                hi = min(hi, len(units(p, lookup)) - gap)
            assert lo <= hi
            print(field, lo, hi, max(lo, len(hit) - risk - (len(u)-233)), min(233, len(hit)))
        clear = u - touched["name"] - touched["run"]
        print("unpaired rows outside both linked names and date runs",
              max(0, len(clear) - (len(u)-233)),
              min(233, len(clear) + at_risk["name"] + at_risk["run"]))


def example(target, eps):
    # Rows: hourly / slow / tide. Columns: six signed rays on each subgroup.
    rays = np.array([[1., -1, 1, -1, 0, 0], [1., -1, 0, 0, 1, -1],
                     [0., 0, 1, -1, -1, 1]])
    empty = np.zeros_like(rays)
    total, unpaired, paired = (np.hstack(c) for c in
                                [(rays, rays), (rays, empty), (empty, rays)])
    bounds, rhs = [], []
    for block in (unpaired, paired):
        bounds.extend(-abs(block))
        rhs.extend([-1e-6] * 3)
    for block, scores in zip((total, unpaired), OBSERVED):
        for v, score in zip(block, scores):
            bounds.extend([v - (score+eps)*abs(v), (score-eps)*abs(v) - v])
            rhs.extend([0., 0.])
    eq = [abs(total[0]), paired[0] - target*abs(paired[0])]
    ans = linprog(abs(total).sum(axis=0), A_ub=bounds, b_ub=rhs,
                  A_eq=eq, b_eq=[1., 0.], bounds=(0, None), method="highs")
    if ans.status == 2:
        print("infeasible at", target, eps)
        return
    assert ans.success and min(ans.x) >= -1e-10
    x = np.maximum(ans.x, 0)
    # Rebuild from individual slow and tide contributions.
    u, p = (rays[1:].T * weights[:, None] for weights in np.split(x, 2))
    def ratios(c):
        v = np.column_stack((c.sum(axis=1), c))
        mass = abs(v).sum(axis=0)
        assert min(mass) >= 1e-6 - 1e-10
        return v.sum(axis=0) / mass, mass[0]
    all_s, mass = ratios(np.vstack((u, p)))
    u_s, _ = ratios(u)
    p_s, f = ratios(p)
    assert abs(mass-1) < 1e-9 and abs(p_s[0] - target) < 1e-8
    assert np.max(abs(np.array([all_s, u_s]) - OBSERVED)) <= eps + 1e-8
    print("feasible target %.2f eps %.3f mass share %.8f" % (target, eps, f))
    if eps == 0:
        for name, values in (("U", u), ("P", p)):
            print(name, "weights", *("%.9f" % w for w in abs(values).max(axis=1)))


def separate():
    f = 147 / 380
    print("hourly score envelope for P = [.19/f - .095, .21/f - .105] intersect [-1,1]")
    print("P score .46 requires mass share %.8f to %.8f" % (.19/.555, .21/.565))
    print("at row fraction %.8f implied score %.8f to %.8f" % (f, .19/f-.095, .21/f-.105))
    for target in (.46, .20):
        for eps in (.005, 0):
            example(target, eps)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, source, report = sys.argv[1:]
    _, tracks, members, eligible, p, u, fields = panel(Path(source), Path(report))
    if mode == "panel":
        counts(tracks, eligible, p, u, fields)
    elif mode == "overlap":
        overlap(members, p, u, fields)
    elif mode == "scores":
        separate()
    else:
        raise ValueError("choose panel, overlap or scores")
