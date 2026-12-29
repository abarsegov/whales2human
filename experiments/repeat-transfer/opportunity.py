"""Exact assignment accounting for FL66. No new decisions or fitted rule."""
from collections import Counter
from math import exp, fsum, log, log1p
from pathlib import Path
import sys
import numpy as np

from inputs import P, PAIRS, load_data, roster
from joint import key, score
from persistence import cases, MODES


def same(a, b, tol=1e-10):
    assert np.allclose(a, b, rtol=0, atol=tol), (a, b)


def state(r):
    return int(r.x), tuple(r.both)


def softplus(v):
    return max(v, 0.) + log1p(exp(-abs(v)))


def scalar_values(train, representatives):
    """One scalar log-loss contrast per distinct local state per row."""
    rows = list(representatives)
    c = P["forecast"](train, rows, "both", "y")
    logits = P["forecast"](train, rows, "both", "x")
    vals = []
    for r, a, q in zip(rows, c, logits):
        prob = 1 / (1 + exp(-q))
        step = log(1.5) * (r.x - prob)
        vals.append(r.y * step + softplus(a) - softplus(a + step))
    return vals


def mean_value(counts, values, allowed):
    keys = [k for k in counts if k in allowed]
    return fsum(counts[k] * values[k] for k in keys) / sum(counts[k] for k in keys)


def toy():
    # Two shared states receive unequal mass on each side.
    c, a = Counter("0012"), Counter("01113")
    values = dict(zip("0123", (0., 1., 2., 3.)))
    both = c.keys() & a.keys()
    same([mean_value(c, values, c), mean_value(c, values, both),
          mean_value(a, values, both), mean_value(a, values, a)],
         [3/4, 1/3, 3/4, 6/5])


def weights(train, c, a, shared):
    # Direct predictions on expanded lists, including multiplicities.
    streams = [c] + [[[r for r in v if state(r) in allowed]
                      for v, allowed in zip(arm, shared)] for arm in (c, a)] + [a]
    direct = [score(train, stream) for stream in streams]
    observed, original = direct[0]
    for check, _ in direct:
        same(observed, check)
    means = np.column_stack([v for _, v in direct])
    # Independently condense choices, keeping occurrence counts and computing
    # log loss from the canonical log-partition identity.
    maps = [{state(r): r for r in x + y} for x, y in zip(c, a)]
    vals = iter(scalar_values(train, (row for table in maps for row in table.values())))
    for i, table in enumerate(maps):
        f = {k: next(vals) for k in table}
        exact = []
        for arm in (c, a):
            count = Counter(map(state, arm[i]))
            exact.extend([mean_value(count, f, count), mean_value(count, f, shared[i])])
        same(means[i], [exact[0], exact[1], exact[3], exact[2]])
        same(observed[i], f[state(c[i][0])])
    assert next(vals, None) is None
    return observed - original, observed - means[:, -1], np.diff(means, axis=1)


def split(train, test, pair, batches, mode):
    c, a = batches["circular"], batches[mode]
    assert len(c) == len(a) == len(test[pair])
    shared, labels, returns, raw, variation = [], [], [], [], []
    for i, (left, right) in enumerate(zip(c, a)):
        orig = test[pair][i]
        assert all((key(r), r.y) == (key(orig), orig.y) for r in left + right)
        assert state(left[0]) == state(right[0]) == state(orig)
        sc, sa = set(map(state, left)), set(map(state, right))
        sn = set(map(state, batches["nested"][i]))
        assert state(orig) in sn and sn <= sc & sa
        shared.append(sc & sa)
        x, u = len({s[0] for s in sc}) == 2, len({s[0] for s in sa}) == 2
        labels.append("both" if x and u else "lost" if x else "new" if u else "fixed")
        returns.append(int(orig.y))
        variation.append((len(sc & sa) >= 2, len({s[0] for s in sc & sa}) == 2))
        raw.append([log(1.5) * orig.y * (orig.x - sum(r.x for r in arm) / len(arm))
                    for arm in (left, right)])
    stats = [weights(fit, c, a, shared) for fit in
             (train, [r for g in PAIRS if g != pair for r in test[g]])]
    dc = np.column_stack([stats[0][0], stats[1][0], np.array(raw)[:, 0]])
    da = np.column_stack([stats[0][1], stats[1][1], np.array(raw)[:, 1]])
    terms = np.stack([v[2] for v in stats], axis=1)
    same(terms.sum(axis=2), (dc - da)[:, :2])
    return dc, da, terms, np.array(labels), np.array(returns), np.array(variation)


def fmt(a):
    return " ".join(f"{v:+.9f}" for v in a)


def decide(loss, lost):
    return "".join("Y" if l > 1e-10 and t >= l/2 - 1e-10 else "N"
                   for l, t in zip(loss[:2], lost[:2]))


def main(path):
    toy()
    train, _, tags = load_data(path)
    test = roster(tags, True)
    assert len(train) == 494
    book = {g: {} for g in PAIRS}
    for g, mode, _, batch in cases(tags, test, False):
        book[g][mode] = batch
    previous = {}
    for line in Path(__file__).with_name("persistence.txt").read_text().splitlines():
        if " D historic " in line:
            fields = line.split()
            previous[fields[0], fields[1]] = [float(fields[k]) for k in (4, 6, 8)]
    assert len(previous) == 12
    print("columns: earlier fit, 2019 fit, count term")
    for mode in ("all", "nested"):
        print("comparison", mode)
        pieces = []
        total = Counter()
        for pair in PAIRS:
            dc, da, terms, labels, ret, mv = split(train, test, pair, book[pair], mode)
            same(dc.mean(0), previous[str(pair), "circular"], 1e-8)
            same(da.mean(0), previous[str(pair), mode], 1e-8)
            loss = dc - da
            lost = (labels == "lost") & (ret == 1)
            loss_mean = loss.mean(0)
            lost_mean = loss[lost].sum(0) / len(ret)
            print("pair", pair, "L", fmt(loss_mean), "lost returns", sum(lost), fmt(lost_mean))
            pieces.append((loss, labels, ret, loss_mean, lost_mean, terms.mean(0)))
            total.update(shared=int(mv[:, 0].sum()), shared_x=int(mv[:, 1].sum()))
        mean = lambda seq: np.mean(list(seq), axis=0)
        L, R, parts = [mean(p[i] for p in pieces) for i in (3, 4, 5)]
        print("total L", fmt(L), "lost fraction", fmt(R/L), "gate", decide(L, R))
        print("common multi-state", total["shared"], "common both x", total["shared_x"])
        summed = np.zeros(3)
        for group in ("both", "lost", "new", "fixed"):
            for yy in (1, 0):
                n, vals = 0, []
                for value, labels, ret, *_ in pieces:
                    take = (labels == group) & (ret == yy)
                    n += int(sum(take))
                    vals.append(value[take].sum(0) / len(value))
                v = mean(vals)
                summed += v
                print(group, "y", yy, "n", n, fmt(v))
        same(summed, L)
        for j, name in enumerate(("early", "2019")):
            same(parts[j].sum(), L[j])
            print(name, "remove, reweight, add", fmt(parts[j]))
        for pair, item in zip(PAIRS, pieces):
            dl = (4 * L - item[3]) / 3
            dr = (4 * R - item[4]) / 3
            print("omit", pair, "L", fmt(dl), "lost", fmt(dr), "gate", decide(dl, dr))
    print("all reference, state support, scalar multiplicity and sum checks passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
