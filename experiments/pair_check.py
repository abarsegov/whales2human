"""Independent pairing and primary clock fits. Run after first_or_last.py input checks."""
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import runpy, sys
import numpy as np
from scipy.optimize import minimize
f = runpy.run_path(str(Path(sys.argv[1]) / 'forward_forecast.py'))
no_event_cut_short = 0
cu, oc, ivs, tags, ctx = f['fp']['load'](*map(Path, sys.argv[2:]), return_ctx=True)
X, Y, dates, coh, weights, role, known, use = f['data'](oc, ivs, tags, ctx)
_, anchors = f['fp']['ledger'](oc, ivs, tags, True)
lookup = {(i, a, b): j for i, entries in use.items() for j, a, b in entries}
rows = []
anchor_info = []
exclusions = Counter()
for i, js in anchors:
    v = ivs[i]
    tag = tags[v['tag']]
    k = bisect_right(tag.ends, v['E'])
    F, S = (tag.ends[k], tag.starts[k])
    duration = F - S
    issue = F - v['E'] + oc.U // 4
    a = F - v['E'] + 2 * oc.U
    b = F - v['E'] + 4 * oc.U
    anchor_info.append((v['date'], duration))
    for j in js:
        q = ivs[j]
        li, lj = (v['L'], q['L'])
        ti = li if v['event'] else float('inf')
        tj = lj if q['event'] else float('inf')
        t = min(ti, tj)
        if t > F - v['E'] + 8 * oc.U:
            exclusions['no_event_in_window'] += 1
            no_event_cut_short += int(min(li, lj) <= F - v['E'] + 8 * oc.U)
            continue
        if ti == tj:
            exclusions['tie'] += 1
            continue
        if ti < tj and lj <= ti or (tj < ti and li <= tj):
            exclusions['opposite_not_observed_past'] += 1
            continue
        ii = lookup[i, a, b]
        jj = lookup[j, a, b]
        delta = X[ii, 2:12] - X[jj, 2:12]
        base = np.r_[delta, np.log1p(issue / oc.U), np.log1p(duration / oc.U), int(S <= v['E']), int(v['cohort'] == 'S04')]
        rows.append((v['date'], v['cohort'], int(S <= v['E']), 1 / len(js), int(ti < tj), t - (F - v['E']), duration, base))
print('no event and early censor', no_event_cut_short)
print('anchors', len(anchors), 'uses', sum((len(js) for _, js in anchors)), 'informative', len(rows), 'excluded', dict(exclusions), flush=True)
day = np.array([r[0] for r in rows])
source = np.array([r[1] for r in rows])
onset = np.array([r[2] for r in rows])
w = np.array([r[3] for r in rows])
y = np.array([r[4] for r in rows])
t = np.array([r[5] for r in rows])
D = np.array([r[6] for r in rows])
base = np.array([r[7] for r in rows])
pred = np.empty((2, len(rows)))
bands = np.empty((2, len(rows)), int)
print('informative weight', w.sum(), 'wins', np.bincount(y), 'weighted wins', np.bincount(y, weights=w), flush=True)

def fit(B, C, y, w, V, Z):
    mu = np.average(B, axis=0, weights=w)
    sd = np.sqrt(np.average((B - mu) ** 2, axis=0, weights=w))
    mask = sd > 1e-10
    A = np.column_stack([np.ones(len(B)), (B[:, mask] - mu[mask]) / sd[mask], C])
    T = np.column_stack([np.ones(len(V)), (V[:, mask] - mu[mask]) / sd[mask], Z])

    def objective(b):
        z = A @ b
        loss = np.dot(w, np.logaddexp(0, z) - y * z) + 0.5 * np.dot(b[1:], b[1:])
        grad = A.T @ (w * (1 / (1 + np.exp(-np.clip(z, -700, 700))) - y))
        grad[1:] += b[1:]
        return (loss, grad)
    result = minimize(objective, np.zeros(A.shape[1]), jac=True, method='BFGS', options={'gtol': 1e-08, 'maxiter': 1000})
    assert np.max(abs(result.jac)) < 1e-05, (result.message, np.max(abs(result.jac)))
    return T @ result.x
for d in sorted(set(day)):
    train = day != d
    test = ~train
    median = np.median([duration for ad, duration in anchor_info if ad != d])
    for clock in range(2):
        L = t if clock == 0 else t + D - median
        b = np.where(L <= 2 * oc.U, 0, np.where(L <= 4 * oc.U, 1, 2))
        bands[clock, test] = b[test]
        C = np.column_stack([b == 0, b == 1]).astype(float)
        pred[clock, test] = fit(base[train], C[train], y[train], w[train], base[test], C[test])
loss = np.logaddexp(0, pred) - y * pred
improvement = loss[1] - loss[0]
discord = bands[0] != bands[1]
print('bands end/start raw', *[np.bincount(z, minlength=3).tolist() for z in bands])
print('bands end/start weight', *[np.bincount(z, weights=w, minlength=3).tolist() for z in bands])
print('disagreement n weight', discord.sum(), w[discord].sum())
for name, mask in [('pooled', np.ones(len(w), bool)), ('agree', ~discord), ('disagree', discord)] + [(s, source == s) for s in sorted(set(source))] + [('onset_before_' + str(s), onset == s) for s in (0, 1)]:
    print(name, 'n', sum(mask), 'weight', w[mask].sum(), 'gain', np.average(improvement[mask], weights=w[mask]), 'contribution', np.dot(w[mask], improvement[mask]) / sum(w))
print('equal date', np.mean([np.average(improvement[day == d], weights=w[day == d]) for d in sorted(set(day))]))
