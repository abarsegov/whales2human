"""FL231. Keep the membership mass fixed and compare to an unordered predictor."""

from math import exp, fsum, log
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choice import folds, weights
from roster import archive, select


def spec(u, p):
    s = sorted(set(u.h)-{u.b})
    v = fsum(p[j] for j in s)
    m = sum(u.h[j] for j in s)
    return [(j, p[j]/v, u.h[j]/m) for j in s]


def ratio(u, elements, bonus, blind):
    if u.c == u.b or u.c not in u.h:
        return 1.
    if blind:
        return fsum(freq*(1+bonus*(u.c == j))/(1+bonus*q)
                    for j, q, freq in elements)
    q = next(q for j, q, _ in elements if j == u.a)
    return (1+bonus*(u.c == u.a))/(1+bonus*q)


def fit(cases, probs, blind):
    w = weights(cases)
    prepared = [(u, spec(u, p), a) for u, p, a in zip(cases, probs, w)]
    scores = []
    for i in range(21):
        h = exp(i/10)-1
        scores.append(fsum(a*log(ratio(u, e, h, blind)) for u, e, a in prepared))
    return next(i/10 for i, v in enumerate(scores) if v >= max(scores)-1e-12)


def full(u, p, shift, blind):
    # Explicit hundred-class distribution made without looking at C.
    members = sorted(set(u.h)-{u.b})
    old = fsum(p[i] for i in members)
    n = sum(u.h[i] for i in members)
    result = p.copy()
    for j in members:
        result[j] = 0.
    for z in members if blind else [u.a]:
        trial = [p[j]*exp(shift) if j == z else p[j] for j in members]
        factor = (u.h[z]/n if blind else 1)*old/fsum(trial)
        for j, x in zip(members, trial):
            result[j] += x*factor
    assert abs(fsum(result)-1) < 1e-12
    assert abs(fsum(result[i] for i in members)-old) < 1e-12
    assert all(v == p[i] for i, v in enumerate(result) if i not in members)
    return result


def score(cases, verbose):
    items, blocks = [], []
    for key, train, t_probs, lag, test, probs in folds(cases):
        order = fit(train, t_probs, False)
        blind = fit(train, t_probs, True)
        gains = []
        for u, p in zip(test, probs):
            row = []
            for shift, flag in [(order, False), (blind, True), (lag, False)]:
                v = full(u, p, shift, flag)
                r = ratio(u, spec(u, p), exp(shift)-1, flag)
                assert abs(v[u.c]/p[u.c]-r) < 1e-11
                row.append(log(r))
            result = row[0], row[1], row[0]-row[1], row[2]
            items.append((u, result))
            gains.append(result)
        this = avg(test, gains)
        blocks.append(this)
        if verbose:
            print(key, len(test), order, blind, lag, fmt(this))
    total = avg(*zip(*items))
    wins = [sum(v[j] > 1e-12 for v in blocks) for j in (0, 2)]
    return total, min(wins)*4 >= len(blocks)*3, wins


def avg(cases, scores):
    w = weights(cases)
    return [fsum(a*x for a, x in zip(w, col)) for col in zip(*scores)]


def fmt(values):
    return " ".join(f"{v:+.9f}" for v in values)


def run(cases, disjoint):
    print("disjoint" if disjoint else "primary")
    print("block n step-order step-blind parent order-v-P blind-v-P order-v-blind parent-within")
    total, gate, wins = score(cases, True)
    print("pooled", fmt(total), "positive blocks", wins)
    assert abs(total[3]-(.00019354 if disjoint else .01003355)) < 1e-8
    drops = []
    for b in sorted({u.block for u in cases}):
        v, _, _ = score([u for u in cases if u.block != b], False)
        drops.append(v)
        print("refit-without", b, fmt(v[:3]))
    if disjoint:
        return min(total[0], total[2]) > 1e-12
    return (gate and min(total[0], total[2]) >= .01
            and min(min(r[0], r[2]) for r in drops) > 1e-12)


if __name__ == "__main__":
    data = archive(sys.argv[1])
    primary = run(select(data), False)
    challenge = run(select(data, True), True)
    print("primary, disjoint, both", primary, challenge, primary and challenge)
    print("normalization, invariant masses, closed gains and parent identity checked")
