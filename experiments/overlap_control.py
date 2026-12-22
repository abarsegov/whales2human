"""Same-clip restoration randomization for the overlap/audio experiment."""
from collections import defaultdict
from itertools import combinations, product
import math
import random
import numpy as np


def control(c, restored):
    restored = set(restored)
    if not restored <= c.a:
        raise ValueError('restored must be a subset of audio-near IDs')
    bins = defaultdict(list)
    for i in sorted(c.a):
        bins[c.clip[i]].append(i)
    strata = [(v, len(restored.intersection(v))) for _, v in sorted(bins.items())]
    space = math.prod(math.comb(len(v), n) for v, n in strata)
    flexible = sum(len(v) for v, n in strata if 0 < n < len(v))
    ids = sorted(c.a)
    index = {v: j for j, v in enumerate(ids)}
    risks = c.oc.risk_sets(c.iv)
    baseline = c.build(c.a)(c.iv)
    starts, events, xs, membership = [], [], [], []
    for (i, risk, elapsed), (_, X, pos) in zip(risks, baseline, strict=True):
        starts.append(len(xs))
        events.append(len(xs) + pos)
        for k, x in zip(risk, X, strict=True):
            t = c.iv[k]['E'] + elapsed
            tag = c.iv[i]['tag']
            members = [index[j] for j in ids if c.rows[j]['tag'] == tag
                       and 0 <= t - c.rows[j]['end'] < c.oc.CUE]
            membership.append(members)
            xs.append(list(x))
    X = np.asarray(xs, dtype=float)
    starts = np.asarray(starts, dtype=int)
    events = np.asarray(events, dtype=int)
    rowidx = np.array([j for j, m in enumerate(membership) for _ in m], dtype=int)
    colidx = np.array([k for m in membership for k in m], dtype=int)
    basecue = X[:, 0].copy()

    def fit(chosen, check=False):
        active = np.zeros(len(ids), dtype=bool)
        active[[index[i] for i in chosen]] = True
        extra = np.zeros(len(X), dtype=bool)
        np.logical_or.at(extra, rowidx, active[colidx])
        X[:, 0] = np.maximum(basecue, extra)
        beta = np.zeros(3)
        for _ in range(100):
            eta = X @ beta
            w = np.exp(eta - np.repeat(np.maximum.reduceat(eta, starts), np.diff(np.r_[starts, len(X)])))
            den = np.add.reduceat(w, starts)
            mu = np.add.reduceat(w[:, None] * X, starts, axis=0) / den[:, None]
            second = np.add.reduceat(w[:, None, None] * X[:, :, None] * X[:, None, :], starts, axis=0) / den[:, None, None]
            g = X[events].sum(axis=0) - mu.sum(axis=0) - c.oc.LAM * beta
            h = (second - mu[:, :, None] * mu[:, None, :]).sum(axis=0) + c.oc.LAM * np.eye(3)
            step = np.linalg.solve(h, g)
            beta += step
            if np.max(np.abs(step)) < 1e-10:
                break
        else:
            raise RuntimeError('fit did not converge')
        if check:
            D = c.build(c.a - set(chosen))(c.iv)
            reference = np.asarray([x for _, rows, _ in D for x in rows])
            if not np.allclose(X, reference, atol=1e-12, rtol=0):
                raise AssertionError('design differs from original')
            original = c.oc.fit(D, c.aa.WHICH)
            if not np.allclose(beta, original, atol=1e-9, rtol=0):
                raise AssertionError('fit differs from original')
        return math.exp(beta[0])

    observed = fit(restored, True)
    rng = random.Random(1132)
    if space <= 999:
        schedules = product(*(combinations(v, n) for v, n in strata))
        adjust = 0
    else:
        schedules = ([rng.sample(v, n) for v, n in strata] for _ in range(999))
        adjust = 1
    fits = []
    for j, groups in enumerate(schedules):
        chosen = set().union(*groups)
        fits.append(fit(chosen, j in (0, 498, 998)))
    count = sum(v <= observed + 1e-10 for v in fits)
    return {'n': len(fits), 'flexible_ids': flexible, 'space': space,
            'observed_hr': observed, 'lower_tail_count': count,
            'lower_tail_fraction': (count + adjust) / (len(fits) + adjust),
            'hr_quantiles': np.percentile(fits, [2.5, 50, 97.5]).tolist(),
            'monte_carlo': bool(adjust)}
