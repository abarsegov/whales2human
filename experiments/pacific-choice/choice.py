"""Rebuild the lag-two probabilities and split their log gains for #5395."""

from collections import Counter
from math import exp, fsum, log, log1p
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import archive, select

LABELS = range(100)


def norm(xs):
    z = fsum(xs)
    return [v/z for v in xs]


def mult(p, j, step):
    q = list(p)
    q[j] *= exp(step)
    return norm(q)


def weights(cases):
    counts = Counter(u.day for u in cases)
    return [1/(len(counts)*counts[u.day]) for u in cases]


def choose(lo, hi, mass, hit, w):
    values = []
    for j in range(lo, hi+1):
        s = j/10
        score = fsum(a*(s*h-log1p((exp(s)-1)*p)) for p, h, a in zip(mass, hit, w))
        values.append((score, s))
    high = max(values)[0]
    return next(s for score, s in values if score >= high-1e-12)


def local(u, prior):
    return norm([u.h[k]+4*prior[k] for k in LABELS])


def fit(train):
    w = weights(train)
    counts = [1.]*100
    for u, a in zip(train, w):
        counts[u.c] += a*len(w)
    prior = norm(counts)
    probs = [local(u, prior) for u in train]
    repeat = choose(-10, 50, [p[u.b] for u, p in zip(train, probs)], [u.b == u.c for u in train], w)
    o, e = [[[5.]*100 for _ in LABELS] for _ in range(2)]
    for u, p, a in zip(train, probs, w):
        o[u.b][u.c] += a*len(w)
        for i, v in enumerate(mult(p, u.b, repeat)):
            e[u.b][i] += v*a*len(w)
    adjustment = [[1 if i == j else max(.25, min(4., o[i][j]/e[i][j]))
                   for j in LABELS] for i in LABELS]

    def baseline(u):
        r = mult(local(u, prior), u.b, repeat)
        return norm([v*x for v, x in zip(r, adjustment[u.b])])

    return baseline


def folds(cases):
    for key in sorted({u.block for u in cases}):
        train = [u for u in cases if u.block != key]
        test = [u for u in cases if u.block == key]
        model = fit(train)
        P = [model(u) for u in train]
        s = choose(0, 20, [p[u.a] for p, u in zip(P, train)], [u.a == u.c for u in train],
                   weights(train))
        yield key, train, P, s, test, [model(u) for u in test]


def measure(u, p, s):
    q = mult(p, u.a, s)
    support = set(u.h)-{u.b}
    assert u.a in support and len(support) >= 2
    member = u.c in support
    base, changed = [fsum(v[k] for k in support) for v in (p, q)]
    total = log(q[u.c]/p[u.c])
    incidence = log(changed/base if member else (1-changed)/(1-base))
    within = log((q[u.c]/changed)/(p[u.c]/base)) if member else 0.
    binary = (u.c == u.a)*s-log1p((exp(s)-1)*p[u.a])
    assert abs(total-incidence-within) < 1e-10 and abs(total-binary) < 1e-10
    return member, -log(p[u.c]), -log(q[u.c]), total, incidence, within


def aggregate(items):
    w = weights([u for u, _ in items])
    return [fsum(a*v[i] for a, (_, v) in zip(w, items)) for i in range(6)]


def emit(name, rows):
    scores = aggregate(rows)
    print(name, len(rows), len({u.day for u, _ in rows}), sum(v[0] for _, v in rows),
          sum(u.c == u.a for u, _ in rows), *(f"{x:+.8f}" for x in scores))
    return scores


def run(cases, disjoint):
    print("disjoint" if disjoint else "primary")
    print("block cases dates in-set returns rate loss-P loss-F gain membership within")
    all_rows, results = [], []
    for k, _, _, step, test, P in folds(cases):
        rows = [(u, measure(u, p, step)) for u, p in zip(test, P)]
        all_rows.extend(rows)
        results.append(emit(k, rows)[-1])
    total = emit("overall", all_rows)
    drops = [aggregate([(u, v) for u, v in all_rows if u.block != k])[-1]
             for k in sorted({u.block for u in cases})]
    print("within positives", sum(v > 0 for v in results), "/", len(results),
          "drop range", f"{min(drops):+.8f}", f"{max(drops):+.8f}")
    if disjoint:
        assert len(cases) == 312 and len({u.day for u in cases}) == 21
        assert abs(total[3]+.001961) < 1e-6
        assert len(set(i for u in cases for i in u.rows)) == 3*len(cases)
        return total[-1] > 0
    assert (len(cases), len({u.day for u in cases}), len(results), sum(u.a == u.c for u in cases)) == (
        559, 34, 6, 133)
    assert abs(total[1]-3.050963) < 1e-6 and abs(total[2]-3.050027) < 1e-6
    return total[-1] >= .01 and sum(v > 0 for v in results)*4 >= 3*len(results) and min(drops) > 0


if __name__ == "__main__":
    data = archive(sys.argv[1])
    primary = run(select(data), False)
    challenge = run(select(data, True), True)
    print("specificity criterion", primary and challenge, "two log identities and parent checks passed")
