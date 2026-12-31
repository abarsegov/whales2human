"""FL232. Separate archive support and fitting. Bound all maximal-size subsets."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import log, prod
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choice
import mass
from roster import archive, select


def predict(training, testing):
    result = {}
    for key in sorted({r.block for r in testing}):
        train = [r for r in training if r.block != key]
        baseline = choice.fit(train)
        train_probs = [baseline(r) for r in train]
        order = mass.fit(train, train_probs, False)
        blind = mass.fit(train, train_probs, True)
        for r in testing:
            if r.block != key:
                continue
            p = baseline(r)
            q = mass.full(r, p, order, False)
            m = mass.full(r, p, blind, True)
            result[r.rows] = (F(log(q[r.c]/p[r.c])), F(log(q[r.c]/m[r.c])))
    return result


def pack(keys, x):
    # (size, count, sum of totals, minimum total, maximum total).
    dp = [(0, 1, F(), F(), F())]
    for i, key in enumerate(keys):
        here = set(key)
        k = i
        while k and not here.isdisjoint(keys[k-1]):
            k -= 1
        assert all(here.isdisjoint(earlier) for earlier in keys[:k])
        n, m, total, lo, hi = dp[k]
        add = n+1, m, total+m*x[i], lo+x[i], hi+x[i]
        skip = dp[-1]
        if add[0] != skip[0]:
            dp.append(max(add, skip))
        else:
            dp.append((n+1, m+skip[1], add[2]+skip[2], min(add[3], skip[3]),
                       max(add[4], skip[4])))
    return dp[-1]


def greedy(keys):
    used, keep = set(), []
    for key in keys:
        if used.isdisjoint(key):
            keep.append(key)
            used.update(key)
    return keep


def check():
    for starts in ((0, 1, 2, 3, 4, 5, 7, 10), (2, 3, 6, 8), (1, 4, 8, 10, 11)):
        keys = [(s, s+1, s+2) for s in starts]
        scores = [F((17*i) % 11-5, 13) for i in range(len(keys))]
        pool = defaultdict(list)
        for mask in product((0, 1), repeat=len(keys)):
            chosen = [k for k, bit in zip(keys, mask) if bit]
            if len({i for k in chosen for i in k}) == len(chosen)*3:
                pool[len(chosen)].append(sum(a*b for a, b in zip(mask, scores)))
        best = pool[max(pool)]
        assert pack(keys, scores) == (max(pool), len(best), sum(best), min(best), max(best))


def groups(cases):
    by_day = defaultdict(list)
    for r in cases:
        by_day[r.day].append(r.rows)
    return by_day


def evaluate(panel, scores):
    return [mean(mean(scores[key][col] for key in day) for day in panel.values())
            for col in range(2)]


def fmt(pair):
    return " ".join(f"{float(v):+.9f}" for v in pair)


def envelopes(common, small, scores):
    for col, name in enumerate(("P", "blind")):
        values = []
        counts = []
        for day, keys in common.items():
            early = greedy(keys)
            late = greedy(keys[::-1])
            assert early == small[day]
            x = [scores[k][col] for k in keys]
            result = pack(keys, x)
            assert result == pack(keys[::-1], x[::-1])
            n, count, total, low, high = result
            assert n == len(early) == len(late)
            ends = [sum(scores[k][col] for k in v) for v in (early, late)]
            assert low <= min(ends) <= max(ends) <= high
            counts.append(count)
            values.append([v/n for v in (low, total/count, high, *ends)])
        stats = list(map(mean, zip(*values)))
        print(name, "min uniform max first last", fmt(stats), "robust",
              stats[0] > 0 and stats[1] >= F(1, 100))
        if not col:
            print("flexible dates", sum(n > 1 for n in counts), "joint sets", prod(counts))


def main():
    check()
    data = archive(sys.argv[1])
    all_cases, disjoint = select(data), select(data, True)
    full, small = groups(all_cases), groups(disjoint)
    common = {k: v for k, v in full.items() if k in small}
    for day, keys in full.items():
        n = pack(keys, [F(0)]*len(keys))[0]
        assert n == len(greedy(keys)) and (n >= 5) == (day in common)
    assert len(small) == 21 and sum(map(len, small.values())) == 312
    matrix = []
    print("test panel n dates order-v-P order-v-blind")
    for label, train in (("all", all_cases), ("disjoint", disjoint)):
        print("train", label)
        scores = predict(train, all_cases)
        stages = []
        for name, panel in (("full", full), ("retained", common), ("earliest", small)):
            mv = evaluate(panel, scores)
            print(name, sum(map(len, panel.values())), len(panel), fmt(mv))
            stages.append(mv)
        matrix.append(stages)
        envelopes(common, small, scores)
    a, b, c = matrix[0]
    d, e, f = matrix[1]
    assert fmt(a) == "+0.018714479 +0.019109431"
    assert fmt(f) == "+0.001001077 +0.001040840"
    for label, x, y, u, v in (("dates", a, b, d, e), ("triples", b, c, e, f), ("fit", c, f, a, d)):
        change = [l-r for l, r in zip(x, y)]
        reverse = [l-r for l, r in zip(u, v)]
        dominant = all(2*change[i] > a[i]-f[i] > 0 and reverse[i] > 0 for i in range(2))
        print(label, "loss forward", fmt(change), "other order", fmt(reverse), "dominant", dominant)
    print("endpoints, greedy counts, exact forward and reverse recursions, small subsets checked")


if __name__ == "__main__":
    main()
