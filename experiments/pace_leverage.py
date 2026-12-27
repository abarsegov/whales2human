"""Paired pace, possible repeats and a sign forecast. See pace-leverage-plan.md."""
import csv
import gzip
import hashlib
import itertools
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EDGES = [.04, .15, .3, 1.]
REFS = ["disjoint", "overlap"]


def f(a, n=6):
    return " ".join(f"{v:.{n}f}" for v in np.ravel(a))


class Trains:
    def __init__(self, path):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == (
            "a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee")
        with gzip.open(path, "rt", encoding="utf8") as stream:
            rows = list(csv.DictReader(stream))

        def col(k):
            return np.array([float(r[k]) for r in rows])

        self.h, self.pace, self.sp = map(col, ("hour", "pace", "spacing"))
        assert np.all((col("jitter") < .045) & (self.pace < 1.2) &
                      (col("peak") > np.maximum(5, 1.3 * col("second"))) &
                      (self.sp > 2.2) & (self.sp < 9))
        rec, ix = np.unique([r["recorder"] for r in rows], return_inverse=True)
        self.rec = ix
        self.station = np.array([v.split("_")[1] for v in rec])[ix]
        _, self.week = np.unique(ix * 1000 + (self.h // 168).astype(int), return_inverse=True)
        self.m = self.week.max() + 1
        self.rosters = []
        self.z = np.log(self.pace)
        for code in range(len(rec)):
            a = np.flatnonzero(ix == code)
            self.z[a] -= self.z[a].mean()
            self.rosters.append(a[np.argsort(self.h[a], kind="stable")])
        files = defaultdict(list)
        for i, r in enumerate(rows):
            files[r["file"]].append(i)
        i, j = np.array([e for a in files.values() for e in itertools.combinations(a, 2)]).T
        start, end = col("start"), col("end")
        apart = np.maximum(start[i], start[j]) > np.minimum(end[i], end[j])
        assert np.all(ix[i] == ix[j]) and np.all(self.h[i] == self.h[j])
        self.refs = [(i[ok], j[ok]) for ok in (apart, ~apart)]
        self.near = self.window(.5, 3.1)

    def window(self, lo, hi):
        ii, jj = [], []
        for order in self.rosters:
            h = self.h[order]
            left, right = np.searchsorted(h, h + lo), np.searchsorted(h, h + hi)
            n = right - left
            ii.append(np.repeat(order, n))
            idx = np.repeat(left - np.cumsum(n) + n, n) + np.arange(n.sum())
            jj.append(order[idx])
        return np.concatenate(ii), np.concatenate(jj)

    def gap(self, ij):
        i, j = ij
        return abs(self.sp[i] - self.sp[j])

    def cls(self, ij):
        return np.searchsorted(EDGES, self.gap(ij), side="left")

    def terms(self, ij):
        i, j = ij
        k = np.bincount(np.r_[i, j])
        w = (k[i] * k[j])**(-.5)
        a, b = self.z[i], self.z[j]
        return a*b*w, .5*w*(a*a+b*b)

    def hist(self, ij, val=None):
        return np.bincount(5*self.week[ij[0]] + self.cls(ij), weights=val,
                           minlength=5*self.m).reshape(self.m, 5)

    def A(self):
        return subset(self.near, self.gap(self.near) >= .15)


def subset(pair, ok):
    return tuple(v[ok] for v in pair)


def resamples(m, n, seed):
    r = np.random.default_rng(seed)
    return np.vstack([np.ones(m), *[np.bincount(r.integers(m, size=m), minlength=m)
                                    for _ in range(n)]])


def fractions(near, far, single):
    a, b, c = [h/h.sum(axis=-1, keepdims=True) for h in (near, far, single)]
    rate = (a[..., 0] - b[..., 0]) / (c[..., 0] - b[..., 0])
    return rate, np.clip(rate[..., None]*c/a, 0, 1)


def regression(q, top, bot):
    X = np.stack([np.ones_like(q), q], axis=-1)
    left = X.swapaxes(-2, -1)
    params = np.linalg.solve(left @ (X*bot[..., None]), left @ top[..., None])[..., 0]
    return params[..., 0], params.sum(axis=-1)


def anchor(t):
    a = t.A()
    u, d = t.terms(a)
    week = t.week[a[0]]
    ids = resamples(t.m, 4000, 0)
    draws = (ids @ np.bincount(week, u, t.m)) / (ids @ np.bincount(week, d, t.m))
    print("A pairs weeks score boot95", len(u), len(set(week)), f(draws[0]),
          f(np.percentile(draws[1:], [2.5, 97.5])))
    assert len(u) == 44857 and len(set(week)) == 566
    weights = ids[:2001]
    n = weights @ t.hist(t.near)
    far = weights @ t.hist(t.window(120, 720))
    u, d = t.terms(t.near)
    top, bot = [weights @ t.hist(t.near, x) for x in (u, d)]
    print("trains", len(t.h), "weeks", t.m, "near", len(u))
    print("near counts", f(n[0], 0))
    print("far counts", f(far[0], 0))
    print("class likeness", f(top[0] / bot[0]))
    for key, ref in zip(REFS, t.refs):
        one = weights @ t.hist(ref)
        rate, q = fractions(n, far, one)
        print(key, "counts", f(one[0], 0), "r", f(rate[0]), "q", f(q[0]))
        for name, b in zip(("other", "repeat"), regression(q, top, bot)):
            print(name, f(b[0]), "boot95", f(np.percentile(b[1:], [2.5, 97.5])))


def keep(v, groups, q, lower):
    left = np.ones(len(v))
    for ids, frac in zip(groups, q):
        if not len(ids):
            continue
        order = ids[np.argsort(v[ids], kind="stable")]
        if lower:
            order = order[::-1]
        cut = frac*len(ids)
        n = int(cut)
        left[order[:n]] = 0
        if n < len(order):
            left[order[n]] -= cut-n
        assert abs(left[ids].sum() + cut - len(ids)) < 1e-8
    return left


def ratio_bound(u, d, c, q, lower):
    groups = [np.flatnonzero(c == k) for k in range(5)]
    z = 0.
    for j in range(60):
        left = keep(u-z*d, groups, q, lower)
        if not j:
            zero = (u @ left)/d.sum()
        ratio = (u @ left)/(d @ left)
        if abs(ratio-z) < 1e-13:
            return ratio, 1 - d @ left / d.sum(), zero
        z = ratio
    raise ArithmeticError("no convergence")


def limits(t):
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("solver", Path(__file__).with_name("pcl_verify.py"))
    solver = module_from_spec(spec)
    spec.loader.exec_module(solver)
    near = t.hist(t.near).sum(0)
    far = t.hist(t.window(120, 720)).sum(0)
    top, bot = [t.hist(t.near, v).sum(0) for v in t.terms(t.near)]
    for name, ref in zip(REFS, t.refs):
        _, q = fractions(near, far, t.hist(ref).sum(0))
        print(name, "relative_mean_d other repeat")
        for k in (.25, .5, 1., 2., 4.):
            alt = k*q/(1-q+k*q)
            print(k, f(regression(alt, top, bot)))
        for panel, ij in (("all", t.near), ("A", t.A())):
            u, d = t.terms(ij)
            c = t.cls(ij)
            a = 1-q[c]
            print(panel, "return_rate uniform_removal_ratio", f([1-a.mean(), (u @ a)/(d @ a)]))
            for lower in [True, False]:
                ratio, mass, zero = ratio_bound(u, d, c, q, lower)
                alt = solver.extreme(u, d, c, q, lower)
                assert abs(alt-ratio) < 1e-10
                print("min" if lower else "max", "ratio removed_d sign_numerator_scaled",
                      f([ratio, mass, zero]))
    print("Second solver agrees on all eight extremes.")


def worst(counts, q):
    """Margins ordered -1,0,+1. Remove +1 first, then 0 then -1."""
    size = counts.sum(axis=-1)
    remaining = size * (1 - np.asarray(q)[..., None])
    neg, tie, pos = np.moveaxis(counts, -1, 0)
    return (np.maximum(remaining-neg-tie, 0) - np.minimum(neg, remaining)) / remaining


def check_margins():
    balanced = np.array([[50, 0, 50]])
    planted = np.array([[10, 0, 90]])
    assert abs(worst(balanced, .1)[0] + 1/9) < 1e-12
    assert abs(worst(planted, .1)[0] - 7/9) < 1e-12
    for a, b, c in itertools.product(range(1, 5), repeat=3):
        v = np.repeat([-1, 0, 1], [a, b, c])
        for frac in (0, .15, .5, .95):
            n = len(v)*(1-frac)
            w = np.clip(n - np.arange(len(v)), 0, 1)
            assert abs(worst(np.array([[a, b, c]]), frac)[0] - v @ w / n) < 1e-12


def history(t):
    med = np.full(len(t.h), np.nan)
    last = med.copy()
    for idx in t.rosters:
        hours = t.h[idx]
        cut = np.searchsorted(hours, hours-24, side="left")
        for k in np.unique(cut[cut >= 100]):
            ids = idx[cut == k]
            assert np.all(t.h[idx[k-1]] < t.h[ids]-24)
            assert np.all(t.h[idx[k]] >= t.h[ids]-24)
            med[ids] = np.median(t.pace[idx[:k]])
            last[ids] = t.pace[idx[k-1]]
    return med, last


def audit_predictions(t, pair, med, last, label):
    i, j = subset(pair, t.gap(pair) > 1.)
    flag = t.pace[j] > med[i]
    pred = t.pace[i] > med[i]
    lag = last[i] > med[i]
    hits = np.column_stack([flag == pred, ~flag, flag, flag == lag]).astype(int)
    print(label, "pairs weeks", len(i), len(set(t.week[i])), "earlier low high last",
          f(hits.mean(axis=0)))
    h = hits[:, :1]-hits[:, 1:]
    hist = np.zeros((t.m, 3, 3))
    for k in range(3):
        np.add.at(hist[:, k], (t.week[i], h[:, k] + 1), 1)
    assert np.all(hist.sum(axis=(0, 2)) == len(i))
    return hist


def forecast(t):
    check_margins()
    med, last = history(t)

    def eligible(pair):
        return subset(pair, np.isfinite(med[pair[0]]))

    near = eligible(t.near)
    hist = audit_predictions(t, near, med, last, "near")
    audit_predictions(t, eligible(t.window(24, 72)), med, last, "later")
    place = np.empty(t.m, dtype=t.station.dtype)
    place[t.week] = t.station
    assert np.array_equal(place[t.week], t.station)
    stations = np.unique(place)
    weights = resamples(t.m, 2000, 4020)
    weights = np.vstack([weights, *[place != x for x in stations]])
    n = weights @ t.hist(near)
    far = weights @ t.hist(eligible(t.window(120, 720)))
    counts = (weights @ hist.reshape(t.m, 9)).reshape(-1, 3, 3)
    assert np.array_equal(n[:, 4], counts[:, 0].sum(1))
    scores = []
    for key, ref in zip(REFS, t.refs):
        single = weights @ t.hist(eligible(ref))
        rate, q = fractions(n, far, single)
        if (not np.isfinite(q).all() or not np.isfinite(rate).all()
                or np.any((rate < 0) | (rate > 1)) or np.any(q[:, 4] >= 1)):
            print("invalid reference draws", key)
            return
        delta = worst(counts, q[:, 4])
        scores.append(delta.min(1))
        print(key, "eligible_all_return rate_gt1ms", f([rate[0], q[0, 4]]))
        print("remaining_pp_vs_low_high_last", f(100 * delta[0]))
    margins = 100*np.minimum(*scores)
    ci = np.percentile(margins[1:2001], [2.5, 97.5])
    print("weaker_margin_pp boot95", f(margins[0]), f(ci))
    print("omit", *stations)
    print("weakest_pp_by_omission", f(margins[2001:]))
    print("passes", bool(margins[0] >= 2 and ci[0] > 0 and margins[2001:].min() > 0))
    print("Fair coin, planted hit, fractional deletions and history checks pass.")


def partition(t, files, ij, cls, benefit, quota, trial, goal='sign'):
    # All affected edges are counted on each union, including induced ties.
    orders = [(0, 1, 4, 2, 3), (4, 0, 1, 2, 3), (0, 4, 1, 3, 2), (0, 1, 2, 4, 3)]
    precedence = np.argsort(orders[trial % 4])
    i, j = ij
    degree = np.bincount(np.r_[i, j])
    priority = [0, 1, -1][(trial//4) % 3] * (degree[i]+degree[j])
    ties = np.random.default_rng(40204 + trial).random(len(i))
    order = np.lexsort((ties, priority, -benefit, precedence[cls]))
    if goal == "blind":
        order = np.lexsort((ties, priority, precedence[cls]))
    elif goal == "pace":
        # Switch between shared and class-specific product order.
        size = np.sqrt(degree[i]*degree[j])
        score = benefit * size**[0., -.5, .5][(trial//4) % 3]
        if trial % 4 == 0:
            order = np.lexsort((ties, -score))
        elif trial % 4 == 1:
            order = np.lexsort((ties, -score, cls >= 2))
        elif trial % 4 == 2:
            order = np.lexsort((ties, -score, precedence[cls]))
        else:
            order = np.lexsort((ties, -score, np.where(cls < 2, cls + 1, 0)))
    check = goal == "pace" and trial < 12
    edges = defaultdict(dict)
    products = defaultdict(dict)
    for a, b, k, g in zip(i.tolist(), j.tolist(), cls.tolist(), benefit.tolist()):
        edges[a][b] = edges[b][a] = k if goal != "sign" or g >= 0 else -1
        if check:
            products[a][b] = products[b][a] = g
    remaining = quota.tolist()
    root = list(range(len(t.h)))
    members = [[k] for k in root]
    sources = [{file} for file in files]
    hours = t.h.tolist()
    for e in order.tolist():
        if remaining[cls[e]] == 0 or (goal == "sign" and benefit[e] < 0):
            continue
        a, b = root[i[e]], root[j[e]]
        if a == b or not sources[a].isdisjoint(sources[b]):
            continue
        group = members[a]+members[b]
        if max(map(hours.__getitem__, group)) - min(map(hours.__getitem__, group)) >= 120:
            continue
        cross = [edges[v][w] for v in members[a] for w in members[b] if w in edges[v]]
        if -1 in cross:
            continue
        if check and sum(products[v].get(w, 0.) for v in members[a] for w in members[b]) < 0:
            continue
        after = [r-cross.count(k) for k, r in enumerate(remaining)]
        if min(after) < 0:
            continue
        remaining = after
        for v in members[b]:
            root[v] = a
        members[a] = group
        members[b] = []
        sources[a].update(sources[b])
        sources[b].clear()
    return np.array(root), np.array(remaining)


def recount(t, files, med, labels):
    # Recreate the eligible graph within each label without the original edges.
    by = defaultdict(list)
    for k, lab in enumerate(labels):
        by[lab].append(k)
    counts = np.zeros(5, int)
    saved = 0
    for ids in by.values():
        assert len(set(files[k] for k in ids)) == len(ids)
        assert len(set(t.rec[k] for k in ids)) == 1
        assert max(t.h[ids]) - min(t.h[ids]) < 120
        for a, b in itertools.combinations(sorted(ids, key=t.h.__getitem__), 2):
            if np.isfinite(med[a]) and t.h[a]+.5 <= t.h[b] < t.h[a]+3.1:
                gap = abs(t.sp[a]-t.sp[b])
                k = sum(gap > e for e in EDGES)
                counts[k] += 1
                if k == 4 and t.pace[a] > med[a]:
                    saved += 1 if t.pace[b] > med[a] else -1
    return counts, saved


def graph(t, path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        files = [r["file"] for r in csv.DictReader(stream)]
    med, _ = history(t)

    def eligible(pair):
        return subset(pair, np.isfinite(med[pair[0]]))

    ij = i, j = eligible(t.near)
    cls = t.cls(ij)
    near = np.bincount(cls)
    far = t.hist(eligible(t.window(120, 720))).sum(0)
    wide = cls == 4
    first, second = t.pace[i] > med[i], t.pace[j] > med[i]
    correct = (first == second).astype(int)
    base = (~second).astype(int)
    benefit = (correct - base) * wide
    required = benefit.sum()
    print("eligible", *near, "minimum_favorable", required)
    for key, ref in zip(REFS, t.refs):
        _, q = fractions(near, far, t.hist(eligible(ref)).sum(0))
        quota = np.floor(near*q).astype(int)
        print(key, "quota", *quota)
        best = None
        for trial in range(24):
            labels, remaining = partition(t, files, ij, cls, benefit, quota, trial)
            same = labels[i] == labels[j]
            gain_removed = benefit[same].sum()
            assert np.array_equal(np.bincount(cls[same], minlength=5), quota-remaining)
            assert np.all(benefit[same] >= 0)
            deficit = int(remaining.sum()) + max(0, required - gain_removed)
            if best is None or deficit < best[0]:
                best = (deficit, trial, labels, remaining, gain_removed)
            if deficit == 0:
                break
        deficit, trial, labels, remaining, removed = best
        counts, saved = recount(t, files, med, labels)
        assert np.array_equal(counts, quota-remaining) and saved == removed
        keep = wide & (labels[i] != labels[j])
        assert (correct[keep]-base[keep]).sum() == required-removed
        digest = hashlib.sha256(labels.astype("<i8").tobytes()).hexdigest()
        print("verified_witness", bool(deficit == 0), "trial", trial, "quota_missing", *remaining)
        print("removed_advantage", removed, "left", keep.sum(), "hits", correct[keep].sum(),
              "low_hits", base[keep].sum(), "rates", f([correct[keep].mean(), base[keep].mean()]))
        print("labels", len(set(labels)), "largest_group", np.bincount(labels).max(), "sha256", digest)


def check_A(t, files, labels, quota):
    # Enumerate A by walking each recorder in time and recompute all degrees.
    groups = defaultdict(list)
    for i, label in enumerate(labels):
        groups[label].append(i)
    for block in groups.values():
        assert len(set(files[k] for k in block)) == len(block)
        assert len(set(t.rec[k] for k in block)) == 1
        assert np.ptp(t.h[block]) < 120
    counts = np.zeros(5, int)
    degree = np.zeros(len(labels), int)
    residual = []
    for order in t.rosters:
        for ix, i in enumerate(order):
            for j in order[ix+1:]:
                if t.h[j] >= t.h[i] + 3.1:
                    break
                if t.h[j] < t.h[i] + .5:
                    continue
                gap = abs(t.sp[i]-t.sp[j])
                if labels[i] == labels[j]:
                    counts[sum(gap > e for e in EDGES)] += 1
                if gap >= .15:
                    degree[i] += 1
                    degree[j] += 1
                    if labels[i] != labels[j]:
                        residual.append((i, j))
    assert np.array_equal(counts, quota) and degree.sum() == 2*44857
    first, second = np.array(residual).T
    value = t.z[first]*t.z[second]
    scale = (t.z[first]**2 + t.z[second]**2)/2
    inv = 1/np.sqrt(degree[first]*degree[second])
    return (value @ inv)/(scale @ inv)


def continuous(t, path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        files = [r["file"] for r in csv.DictReader(stream)]
    cls = t.cls(t.near)
    near = np.bincount(cls)
    far = t.hist(t.window(120, 720)).sum(0)
    use = t.gap(t.near) >= .15
    signal = np.zeros(len(cls))
    a = t.A()
    u, d = t.terms(a)
    signal[use] = u
    for name, proxy in zip(REFS, t.refs):
        _, q = fractions(near, far, t.hist(proxy).sum(0))
        quota = np.floor(near*q).astype(int)
        print(name, "quota", *quota)
        for goal, runs in [("blind", 8), ("pace", 24)]:
            best = None
            for trial in range(runs):
                lab, missing = partition(t, files, t.near, cls, signal, quota, trial, goal)
                same = lab[t.near[0]] == lab[t.near[1]]
                assert np.array_equal(np.bincount(cls[same], minlength=5), quota-missing)
                keep = ~same[use]
                score = u[keep].sum()/d[keep].sum()
                key = (missing.sum(), score)
                if best is None or key < best[0]:
                    best = key, trial, lab, missing, keep
                if not missing.any() and (goal == "blind" or score <= 0):
                    break
            (_, score), trial, lab, missing, keep = best
            verified = check_A(t, files, lab, quota-missing)
            assert abs(score-verified) < 1e-11
            num, den = t.terms(subset(a, keep))
            print(goal, "trial", trial, "missing", *missing, "left", keep.sum())
            print("fixed new_degrees removed_mass", f([score, num.sum()/den.sum(),
                                                        d[~keep].sum()/d.sum()]))
            digest = hashlib.sha256(lab.astype("<i8").tobytes()).hexdigest()
            print("labels", len(set(lab)), "largest_group", np.bincount(lab).max(), "sha256", digest)


if __name__ == "__main__":
    mode, path = sys.argv[1:]
    t = Trains(Path(path))
    if mode == "anchor":
        anchor(t)
    elif mode == "limits":
        limits(t)
    elif mode == "forecast":
        forecast(t)
    elif mode == "graph":
        graph(t, Path(path))
    elif mode == "continuous":
        continuous(t, Path(path))
    else:
        raise SystemExit("expected anchor, limits, forecast, graph or continuous")
