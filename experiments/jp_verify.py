"""Independent JP-04 reconstruction and outer-fold ridge scoring."""
import hashlib
import importlib.util
import math
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def reconstruct(study):
    """Return (line, outcome, join, 22 features) in parent anchor order."""
    rows = []
    for k in study.all:
        t = k.t
        end = t + 1
        # Snapshot only records and clicks visible at the issue time.
        visible = [(x, [q for q in x.clicks if q <= end])
                   for x in k.home.codas if x.t <= end]
        opener = next(x for x, _ in visible if x.line == k.line)
        oc = next(clicks for x, clicks in visible if x is opener)
        prior_w = [x for x, _ in visible if x.t < t and x.focal == 1]
        prior_c = [x for x, _ in visible if x.t < t and x.focal == 0]
        features = []
        for prior in (prior_w, prior_c):
            features.extend(sum(x.t >= t - n for x in prior) for n in (2, 5, 15, 30))
            ages = sorted(float(t - x.t) for x in prior)
            features.extend(math.log1p(min(30.0, ages[i]) if len(ages) > i else 30.0)
                            for i in (0, 1))
        features.append(len({x.voice for x in prior_c if x.t >= t - 15}))
        starts = [(x, clicks) for x, clicks in visible if x.focal == 1 and t <= x.t <= end]
        gaps = [float(b - a) for a, b in zip(oc, oc[1:])]
        features.extend([len(starts), sum(len(clicks) for _, clicks in starts), len(oc),
                         float(end - oc[-1]), float(end - max(x.t for x, _ in starts)),
                         gaps[0] if gaps else 0.0,
                         sum(gaps[1:]) / len(gaps[1:]) if len(gaps) > 1 else 0.0,
                         int(len(oc) >= 2), int(len(oc) >= 3)])
        def is_copy(a, b):
            close = sum(any(abs(p - q) <= Decimal('0.002') for q in b) for p in a)
            if close >= 2:
                return True
            return len(a) == len(b) and len(a) >= 3 and all(
                abs((a[i + 1] - a[i]) - (b[i + 1] - b[i])) <= Decimal('0.002')
                for i in range(len(a) - 1))
        joined = any(x.focal == 0 and t + Decimal('0.010') <= x.t <= end
                     and not is_copy(clicks, oc) for x, clicks in visible)
        outcome = any(x.focal == 1 and end < x.t <= t + 4 for x in k.home.codas)
        rows.append((k.line, int(outcome), int(joined), features))
    return rows


def fit_predict(train, test, y):
    mean = train.mean(axis=0)
    sd = train.std(axis=0)
    sd[sd == 0] = 1
    a = np.column_stack((np.ones(len(train)), np.clip((train - mean) / sd, -4, 4)))
    b = np.column_stack((np.ones(len(test)), np.clip((test - mean) / sd, -4, 4)))
    def objective(coef):
        z = a @ coef
        loss = np.logaddexp(0, z).sum() - y @ z + 5 * (coef[1:] @ coef[1:])
        grad = a.T @ (expit(z) - y)
        grad[1:] += 10 * coef[1:]
        return loss, grad
    result = minimize(objective, np.zeros(a.shape[1]), jac=True, method='L-BFGS-B',
                      options={'maxiter': 5000, 'ftol': 1e-13, 'gtol': 1e-8})
    if not result.success:
        raise RuntimeError('Optimizer failed: ' + result.message)
    return expit(b @ result.x), result.x


def block(date):
    if date in ('078', '085'):
        return '078+085'
    if date in ('090', '091'):
        return '090+091'
    return date


def main():
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python -I jp_verify.py PARENT DATA')
    parent, data = map(Path, sys.argv[1:])
    score = parent / 'score.py'
    raw = score.read_bytes().replace(b'\r\n', b'\n')
    digest = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if digest != '8079c5f3883ca5684c7b275074c5d93081eaa683':
        raise SystemExit('Parent score.py does not match the pinned blob')
    spec = importlib.util.spec_from_file_location('jp_parent', score)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.censor(True)
    codas, _ = module.read_s19a(data)
    module.mark_disputed(codas)
    study = module.Study([x for x in codas if x.tag in module.FIRST])
    if len(study.all) != 846 or len(study.cases) != 806:
        raise SystemExit('Parent anchor or resolved count mismatch')
    expected = [(sum(k.y for k in study.cases if k.cue == arm),
                 sum(k.cue == arm for k in study.cases)) for arm in (1, 0)]
    if expected != [(98, 262), (323, 544)]:
        raise SystemExit('Parent arm count mismatch')
    rows = reconstruct(study)
    if any(j != k.cue for (_, _, j, _), k in zip(rows, study.all)):
        raise SystemExit('Independent join reconstruction mismatch')
    y = np.array([r[1] for r in rows], dtype=float)
    x = np.array([r[3] for r in rows], dtype=float)
    j = np.array([r[2] for r in rows], dtype=float)
    groups = np.array([block(k.date) for k in study.all])
    losses = np.zeros((len(rows), 2))
    print('Fold coefficients are standardized training-scale coefficients, intercept first.')
    for group in sorted(set(groups)):
        test = groups == group
        train = ~test
        for col, name, design in ((0, 'B', x), (1, 'J', np.column_stack((x, j)))):
            pred, coef = fit_predict(design[train], design[test], y[train])
            losses[test, col] = (pred - y[test]) ** 2
            print(f'{group} {name} Brier {losses[test, col].mean():.9f} coefficients ' +
                  ' '.join(f'{v:.9f}' for v in coef))
    means = np.array([losses[groups == g].mean(axis=0) for g in sorted(set(groups))])
    for label, values in (('Equal-block', means.mean(axis=0)), ('Case-weighted', losses.mean(axis=0))):
        print(f'{label} B {values[0]:.9f} J {values[1]:.9f} gain {values[0]-values[1]:+.9f}')


if __name__ == '__main__':
    main()
