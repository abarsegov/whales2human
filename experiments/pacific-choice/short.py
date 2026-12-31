"""FL233. Compare the last form with unordered counts on its eligibility window."""

from collections import Counter
from math import exp, fsum, log
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choice as ch
import mass
from roster import archive, conflicts, select


def recent(data, cases):
    days, _ = data
    tables = {}
    for day, buckets in days.items():
        bad = conflicts(buckets)
        singles = {t: seq[0] for t, seq in buckets.items() if len(seq) == 1 and seq[0]}
        for b, mark in singles.items():
            short = Counter(item[1] for t, item in singles.items()
                            if 0 < b-t <= 10 and bad.get(item[0], 86401) > b)
            tables[mark[0]] = short
    counts = {}
    for u in cases:
        j = tables[u.rows[1]].copy()
        assert j <= u.h and j[u.a] > 0
        j.pop(u.b, None)
        assert len(j) > 1 or set(j) == {u.a}
        counts[u.rows] = j
    return counts


def support(u):
    return set(u.h)-{u.b}


def mix(u, p, j, s, parent=False):
    S = set(ch.LABELS) if parent else support(u)
    base = fsum(p[k] for k in S)
    n = sum(j.values())
    vector = p.copy()
    for k in S:
        vector[k] = 0.
    for z, freq in j.items():
        q = p.copy()
        q[z] *= exp(s)
        m = fsum(q[k] for k in S)
        for k in S:
            vector[k] += (freq/n)*q[k]*base/m
    assert abs(fsum(vector)-1) < 1e-12
    assert all(vector[k] == p[k] for k in ch.LABELS if k not in S)
    expected = (mass.ratio(u, features(u, p, j), exp(s)-1, True) if not parent
                else fsum((freq/n)*exp(s*(u.c == z))/(1+p[z]*(exp(s)-1))
                          for z, freq in j.items()))
    assert abs(vector[u.c]/p[u.c]-expected) < 1e-11
    return vector


def features(u, p, j):
    base = fsum(p[k] for k in support(u))
    n = sum(j.values())
    return [(z, p[z]/base, f/n) for z, f in j.items()]


def train_short(train, P, counts):
    design = [(u, w, features(u, p, counts[u.rows])) for u, w, p in zip(train, ch.weights(train), P)]
    gains = [fsum(w*log(mass.ratio(u, terms, exp(i/10)-1, True))
                  for u, w, terms in design) for i in range(21)]
    return next(i/10 for i, v in enumerate(gains) if v >= max(gains)-1e-12)


def panel(data, disjoint):
    cases = select(data, disjoint)
    counts = recent(data, cases)
    rows, blocks = [], []
    print("disjoint" if disjoint else "primary")
    print("group n s-A s-J order-minus J-same J-fitted parent-minus-J long-single long-multi")
    for key, train, P, lag, test, probs in ch.folds(cases):
        a, h = (mass.fit(train, P, blind) for blind in (False, True))
        short_fit = train_short(train, P, counts)
        batch = []
        for u, p in zip(test, probs):
            J = counts[u.rows]
            position = mass.full(u, p, a, False)
            blind = mass.full(u, p, h, True)
            same, fitted = (mix(u, p, J, s) for s in (a, short_fit))
            parent = ch.mult(p, u.a, lag)
            old_mix = mix(u, p, J, lag, True)
            if len(J) == 1:
                for x, y in ((position, same), (parent, old_mix)):
                    assert max(abs(v-w) for v, w in zip(x, y)) < 1e-12
            long_gain = log(position[u.c]/blind[u.c])
            result = (log(position[u.c]/same[u.c]), log(position[u.c]/fitted[u.c]),
                      log(parent[u.c]/old_mix[u.c]), long_gain*(len(J) == 1),
                      long_gain*(len(J) > 1))
            batch.append(result)
            rows.append((u, result))
        block = mass.avg(test, batch)
        blocks.append(block)
        print(key, len(test), a, short_fit, mass.fmt(block))

    total = mass.avg(*zip(*rows))
    assert abs(sum(total[-2:])-(.001040840 if disjoint else .019109431)) < 1e-8
    print("overall", mass.fmt(total))
    for single in (True, False):
        subset = [r for r in cases if (len(counts[r.rows]) == 1) == single]
        print("short types", "one" if single else "many", "n, dates, S, A", len(subset),
              len({r.day for r in subset}), sum(r.c in support(r) for r in subset),
              sum(r.c == r.a for r in subset))
    drops = [mass.avg(*zip(*[(u, v) for u, v in rows if u.block != k]))
             for k in sorted({r.block for r in cases})]
    for j in range(3):
        d = [v[j] for v in drops]
        print("contrast", j, "positive groups", sum(v[j] > 1e-12 for v in blocks),
              "deletion range", mass.fmt([min(d), max(d)]))
    if disjoint:
        return min(total[:2]) > 1e-12
    return (all(total[j] >= .01 and 4*sum(v[j] > 1e-12 for v in blocks) >= 3*len(blocks)
                for j in range(2)) and min(min(v[:2]) for v in drops) > 1e-12)


if __name__ == "__main__":
    data = archive(sys.argv[1])
    primary = panel(data, False)
    challenge = panel(data, True)
    print("primary disjoint both", primary, challenge, primary and challenge)
    print("subset, singleton equivalence, normalization, closed form and contributions checked")
