"""Clock-independent sign diagnostic and label-blind grid screens for T-1338."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import importlib.util
import sys

import numpy as np

SHA = "1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c"
C = 1500.
DRIFT = 50e-6


def nearest(a, b):
    """Minimum temporal difference. First explicit index breaks any remaining tie."""
    x, y = a[:, None], b[None, :]
    delta = abs(x-y)
    i, j = np.where(delta == delta.min())
    return min(zip(i, j), key=lambda ij: (a[ij[0]], b[ij[1]], *ij))


def pairs(bouts):
    excluded, out = 0, []
    for i, j in combinations(range(len(bouts)), 2):
        a, b = bouts[i], bouts[j]
        if max(a[0, 0], b[0, 0]) - min(a[-1, 0], b[-1, 0]) > 60:
            continue
        l, r = nearest(a[:, 0], b[:, 0])
        t, d = a[l]
        u, e = b[r]
        if abs(t-u) > 60:
            continue
        aa, bb = a.sum(1), b.sum(1)
        x, y = nearest(aa, bb)
        if abs(t-u) <= 1e-6 or abs(aa[x]-bb[y]) <= 1e-6:
            excluded += 1
            continue
        out.append((i, j, t, d, u, e))
    return out, excluded


def forced(d, e, dt, rate, slack):
    return int(np.sign(d-e)) if C*abs(d-e) > slack + (rate+C*DRIFT)*abs(dt) else 0


def tests():
    assert forced(.3, -.1, 10, 10, 100) == forced(12.3, 11.9, 10, 10, 100) == 1
    assert forced(-.1, .3, 10, 10, 100) == -1
    assert forced(.2, .21, 5, 10, 100) == 0
    assert forced(.1, -.08, 10, 10, 100) == 1
    assert forced(.1, -.08, 10, 20, 200) == 0
    assert nearest(np.array([3, 7]), np.array([1, 5])) == (0, 0)


def geometry(edges, times, delays, depths, origin, o, p, rate, slack):
    """No cue names in these inputs."""
    raw = delays - o[:, None] - p[:, None]*(times-origin)
    floor_miss = C*abs(raw) < depths - slack/2
    rate_miss = np.zeros(len(o), dtype=int)
    votes = defaultdict(set)
    nforced = 0
    med_disagree = np.zeros(len(o), dtype=bool)
    for i, j, t, d, u, e in edges:
        x = d - o - p*(t-origin)
        y = e - o - p*(u-origin)
        wrong = C*abs(abs(x)-abs(y)) > slack + rate*abs(t-u)
        rate_miss += wrong
        sign = forced(d, e, t-u, rate, slack)
        if sign:
            votes[i].add(sign)
            votes[j].add(-sign)
            nforced += 1
            assert (x[~wrong]*sign > 0).all() and (y[~wrong]*sign < 0).all()
        med_disagree |= (np.sign(x) != np.sign(raw[:, i])) | (np.sign(y) != np.sign(raw[:, j]))
    return np.sign(raw), floor_miss, rate_miss, votes, nforced, med_disagree


def report(data, told, labels, block, first):
    signs, floor_miss, rate_miss, votes, nforced, different = data
    order = signs[:, told]
    score = (1 + order * labels[told]).sum(1) / 2
    assert (score == 45).sum() == 27
    if first:
        misses = floor_miss[:, told].sum(1)
        perfect = misses[score == 45]
        assert (perfect.min(), perfect.max(), np.median(misses)) == (0, 5, 4)
        print("Reproduced 45-name depth violations: 0..5 for perfect fits, grid median 4")
    conflict = sum(len(v) > 1 for v in votes.values())
    calls = {i: next(iter(v)) for i, v in votes.items() if len(v) == 1}
    named = [i for i in calls if told[i]]
    blocks = len({block[i] for i in named})
    pos = sum(calls[i] == 1 for i in named)
    hits = sum(calls[i] == labels[i] for i in named)
    support = len(named) >= 10 and blocks >= 5 and 0 < pos < len(named) and not conflict
    print(f"Forced pairs {nforced}, unique stretches {len(calls)}, conflicts {conflict},",
          f"unnamed {len(calls)-len(named)}, A/B {pos}/{len(named)-pos}, blocks {blocks}")
    print(f"Agreement {hits}/{len(named)}" if named else "No named forced stretches",
          "insufficient coverage" if not support else ("passes" if hits >= .8*len(named) else "below 80%"))
    count = floor_miss.sum(1)
    print(f"Minimum violations: depth {count.min()}, change {rate_miss.min()}")
    for name, ok in [("depth", count == 0), ("change", rate_miss == 0),
                     ("joint", (count == 0) & (rate_miss == 0))]:
        if not ok.any():
            print(name, "incompatible (empty set)")
            continue
        lo, hi = score[ok].min(), score[ok].max()
        stable = (order[ok] == order[ok][0]).all(0) & (order[ok][0] != 0)
        correct = ((order[ok][0] == labels[told]) & stable).sum()
        print(f"{name}: {ok.sum()} clocks, {lo:g}..{hi:g}/45, forced {stable.sum()}",
              f"({correct} agree), perfect {(score[ok]==45).sum()},",
              f"any point/median sign change {different[ok].sum()}")
        if name == "joint":
            print("Joint 80% floor:", lo >= .8*45)


def run(src, path):
    tests()
    assert hashlib.sha256(Path(src).read_bytes()).hexdigest() == SHA
    spec = importlib.util.spec_from_file_location("upstream", src)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    data = m.read(path)
    (ta, za), (tb, zb) = data[m.TEST[0]], data[m.TEST[1]]
    tb = tb + m.TEST[2]
    bouts = m.bouts(ta, tb)
    assert len(bouts) == 50
    t, d = np.array([np.median(x, 0) for x in bouts]).T
    deep = np.array([np.nanmedian(abs(np.interp(x[:, 0], ta, za)
                                     - np.interp(x.sum(1), tb, zb))) for x in bouts])
    assert np.isfinite(deep).all()
    edges, excluded = pairs(bouts)
    print(f"Stretches {len(bouts)}, eligible links {len(edges)}, shared detections excluded {excluded}")
    keep = np.array([m.maker(ta, tb, x) is not None for x in bouts])
    assert keep.sum() == 45
    mid = (t[keep].min() + t[keep].max())/2
    o = np.repeat(np.arange(-1, 1.001, .02), 21)
    p = np.tile(np.arange(-50, 51, 5)*1e-6, 101)
    sets = [geometry(edges, t, d, deep, mid, o, p, v, s) for v, s in [(10,100), (20,200)]]
    assert (sets[0][1] >= sets[1][1]).all() and (sets[0][2] >= sets[1][2]).all()
    names = np.array([{None:0, "a":1, "b":-1}[m.maker(ta, tb, x)] for x in bouts])
    block = np.full(len(t), -1)
    block[keep] = np.r_[0, np.cumsum(np.diff(t[keep]) > 600)]
    for j, result in enumerate(sets):
        print(["10 m/s + 100 m", "20 m/s + 200 m"][j])
        report(result, keep, names, block, j == 0)


if __name__ == "__main__":
    run(*sys.argv[1:])
