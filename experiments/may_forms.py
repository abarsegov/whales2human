"""MS-02. Upper bounds from rows and count-preserving labels, not a predictor."""
from collections import Counter, defaultdict
from math import isclose
from pathlib import Path
from statistics import mean
import sys

import may_switch as ms


def complete(streams, verify):
    cases, index = {}, {}
    for name, rows in streams.items():
        for v in rows:
            p = ms.history(rows, v)
            if not p or ms.forecast(p, rows)[0] != "issued":
                continue
            q, w, u, v = p
            x, status = ms.outcome(rows, v.e+600000)
            index[name, v.i] = q.i, w.i, u.i, x.i if x else 0, status
            if status == "scored":
                cases[name, v.i] = q, w, u, v, x
    assert index == {key: val[:4]+(val[5],) for key, val in verify.items()}
    return cases, index


def window(key, p):
    q, w, u, v, x = p
    return key[0], min(q.s, w.s), x.e


def optimum(cases):
    # Independent scheduling by ascending start, then by earliest finish.
    groups = defaultdict(list)
    for k, p in cases.items():
        name, a, b = window(k, p)
        groups[name].append((a, b, k))
    keep = []
    for intervals in groups.values():
        intervals.sort()
        best = [[] for _ in range(len(intervals)+1)]
        for i in reversed(range(len(intervals))):
            a, b, k = intervals[i]
            j = i+1
            while j < len(intervals) and intervals[j][0] <= b:
                j += 1
            best[i] = max(best[i+1], [k]+best[j], key=len)
        keep.extend(best[0])
    assert len(keep) == ms.disjoint([window(k, p) for k, p in cases.items()])
    return keep


def bound(cases, side):
    def possible(p):
        return side == "any" or any(p[-1].n == p[j].n for j in side)
    options = {k: p for k, p in cases.items() if possible(p)}
    keep = optimum(options)
    # A distinct label per row, then merge each chosen return with one
    # equal-count cue. Distinct closed windows have no rows in common.
    ids = {}
    for k in keep:
        p = cases[k]
        group = {(k[0], c.i) for c in p}
        assert len(group) == 5 and not group.intersection(ids)
        ids.update({(k[0], c.i): (c.n, k[0], c.i) for c in p})
        if side != "any":
            donor = next(p[j] for j in side if p[j].n == p[-1].n)
            ids[k[0], p[-1].i] = ids[k[0], donor.i]
    for k in keep:
        q, w, u, v, x = (ids[k[0], c.i] for c in cases[k])
        assert w != v and not {w, v}.intersection({q, u})
        if side != "any":
            assert x in [(q, w, u, v)[j] for j in side]
    return len(options), len(keep)


def gain(rows, p):
    q, w, u, v, x = p
    assert ms.primary(p[:4]) and w.n != v.n
    past = [r for r in rows if r.valid and r.e < v.s]
    assert w in past and v not in past
    # H(W) >= 1/(2N), H(V) <= number of past V counts/(2N).
    dv = sum(r.n == v.n for r in past)-1
    upper = .2*(x.n == w.n)+.09*dv/len(past)
    # Construct per-case oracle attaining both bounds. Every other form
    # keeps a distinct label. Never use the resulting labels on new data.
    def form(r):
        return (r.n, v.i if r.n == v.n else r.i)
    f = Counter(map(form, past))
    a, b = form(w), form(v)
    z = a if x.n == w.n else (x.n, x.i)
    labels = set(f) | {a, b, z}
    def brier(fraction):
        probs = []
        for k in labels:
            h = .5*(f[k]/len(past)+((k == form(q))+2*(k == form(u)))/3)
            prob = .9*h+.1*(fraction*(k == a)+(1-fraction)*(k == b))
            probs.append((prob-(k == z))**2)
        return sum(probs)
    assert isclose(brier(0)-brier(1), upper, abs_tol=1e-12)
    assert isclose(brier(.5)-brier(1), upper/2-.005, abs_tol=1e-12)
    return upper


def main(folder, manifests, library=None):
    if not __debug__:
        raise ValueError("Enable assertions")
    if library:
        sys.path.insert(0, str(library))
    from may_switch_check import verify
    streams = ms.read(folder, manifests)
    second, _ = verify(folder, manifests, allow_equal=True)
    cases, index = complete(streams, second)
    print("All possible finer forms, no switch screen")
    print("date, issued, scored, unique returns, disjoint, floor, W hits/disjoint,"
          " V hits/disjoint, either hits/disjoint")
    both = []
    for day in ms.DAYS:
        issued = sum(k[0].startswith(day) for k in index)
        here = {k: p for k, p in cases.items() if k[0].startswith(day)}
        n, d = bound(here, "any")
        counts = [bound(here, side) for side in ((1,), (3,), (1, 3))]
        print(day, issued, n, len({(k[0], p[-1].i) for k, p in here.items()}),
              d, d >= 5, *(f"{x}/{y}" for x, y in counts))
        fixed = [gain(streams[k[0]], p) for k, p in here.items()
                 if ms.primary(p[:4]) and p[1].n != p[3].n]
        assert len(fixed) == (5 if day == "sw140" else 1)
        both.append(mean(fixed))
        print("fixed count-disjoint", len(fixed), "upper gains vs V and split",
              "%+.6f %+.6f" % (mean(fixed), mean(fixed)/2-.005))
    print("equal-date upper gains %+.6f %+.6f" % (mean(both), mean(both)/2-.005))
    print("Both readers, both schedulers, label witnesses and direct Brier checks agree.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
