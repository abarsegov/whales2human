import bisect
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
import hashlib
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def us(value):
    return int((Decimal(value) * 1000000).to_integral_value(rounding=ROUND_HALF_EVEN))


def component(tag):
    number = re.search(r'(\d{3})[a-z]$', tag).group(1)
    for group in (('061',), ('078', '085'), ('097',), ('100', '114', '133', '134'), ('103',), ('106',), ('115',)):
        if number in group:
            return '+'.join(group)
    return None


def load(root, retain=False):
    limits = {}
    with (root / 'deployments.csv').open(newline='', encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            match = re.search(r'(\d{3}[a-z])$', row['tag'])
            if match and row['on_whale_s'] and row['off_whale_s']:
                limits['sw' + match.group(1)] = (us(row['on_whale_s']), us(row['off_whale_s']))
    bytag = defaultdict(list)
    with (root / 'S19A' / 'dswp-2014-2016-retagged-maor-2025.csv').open(newline='', encoding='utf-8-sig') as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row['Tag']
            group = component(tag)
            if not group or tag not in limits or row['Focal'] not in ('0.0', '1.0'):
                continue
            start = us(row['TsTo'])
            low, high = limits[tag]
            if not low <= start <= high:
                continue
            gaps = []
            for i in range(1, 41):
                value = row['ICI' + str(i)]
                if not value or Decimal(value) <= 0:
                    break
                if us(value) == 0 and not retain:
                    break
                gaps.append(us(value))
            bytag[tag].append(dict(line=line, start=start, focal=row['Focal'] == '1.0', gaps=gaps, group=group))
    return limits, bytag


def count_between(values, left, right, include_right=False):
    end = bisect.bisect_right(values, right) if include_right else bisect.bisect_left(values, right)
    return end - bisect.bisect_left(values, left)


def construct(limits, bytag, index_line=None):
    issues = []
    for tag, rows in sorted(bytag.items()):
        low, high = limits[tag]
        starts = {focal: sorted(r['start'] for r in rows if r['focal'] == focal) for focal in (False, True)}
        clicks = []
        for row in rows:
            if row['focal']:
                t = row['start']
                if low <= t <= high:
                    clicks.append(t)
                for gap in row['gaps']:
                    t += gap
                    if low <= t <= high:
                        clicks.append(t)
        clicks.sort()
        prefixes = []
        for row in rows:
            if row['focal'] or len(row['gaps']) < 3 or min(row['gaps'][:3]) <= 0:
                continue
            g1, g2, g3 = row['gaps'][:3]
            t = row['start'] + g1 + g2 + g3
            if t <= high:
                prefixes.append((row, t, g1, g2 + g3, g2 - g3))
        for row, t, g1, middle2, disp2 in prefixes:
            if index_line is not None and row['line'] != index_line:
                continue
            if t - low < 30000000 or high - t < 2000000:
                continue
            if count_between(starts[True], row['start'], t, True):
                continue
            refs = [p for p in prefixes if p[1] <= t - 1000000 and abs(g1 - p[2]) <= 10000 and abs(middle2 - p[3]) <= 20000]
            if len(refs) < 3:
                continue
            numerator = sum((disp2 > p[4]) - (disp2 < p[4]) for p in refs)
            future = starts[True]
            at = bisect.bisect_right(future, t)
            y = int(at < len(future) and future[at] <= t + 1000000)
            target_line = None
            if y:
                target_line = min(r['line'] for r in rows if r['focal'] and r['start'] == future[at])
            features = []
            for focal in (True, False):
                prior = sorted(r['start'] for r in rows if r['focal'] == focal and r['line'] != row['line'] and r['start'] < t)
                age = min(30.0, (t - prior[-1]) / 1000000) if prior else 30.0
                features.append(math.log1p(age))
                features.extend(count_between(prior, t - window * 1000000, t) for window in (2, 8, 30))
            features += [count_between(starts[True], t - 1000000, t), count_between(clicks, t - 1000000, t, True), math.log(g1 / 1000000), math.log(middle2 / 2000000), math.log((t - row['start']) / 1000000), math.log1p(len(refs)), float(np.median([p[4] for p in refs])) / 2000000]
            issues.append(dict(tag=tag, t=t, line=row['line'], group=row['group'], k=len(refs), numerator=numerator, y=y, target=target_line, x=features, rank=numerator / len(refs), d=disp2 / 2000000))
    return sorted(issues, key=lambda x: (x['tag'], x['t'], x['line']))


def contest(issues):
    groups = sorted({a['group'] for a in issues})
    if len(groups) < 3:
        raise ValueError('Fewer than three components')
    y = np.array([a['y'] for a in issues], dtype=float)
    base = np.array([a['x'] for a in issues], dtype=float)
    rank = np.array([a['rank'] for a in issues])
    disp = np.array([a['d'] for a in issues])
    group_array = np.array([a['group'] for a in issues])
    results = defaultdict(list)
    for group in groups:
        train = group_array != group
        test = ~train
        if len(np.unique(y[train])) != 2:
            raise ValueError('Training set has one outcome class for ' + group)
        print('component', group, 'n', int(test.sum()), 'positive', int(y[test].sum()), 'distinct_first_positive_targets', len({a['target'] for a in issues if a['group'] == group and a['target'] is not None}), 'varying_rank', len(set(rank[test])) > 1)
        for name, extra in (('B', None), ('R', rank), ('D', disp)):
            x = base if extra is None else np.column_stack((base, extra))
            mean = x[train].mean(axis=0)
            scale = x[train].std(axis=0)
            scale[scale == 0] = 1
            z = np.clip((x - mean) / scale, -4, 4)
            xt = np.column_stack((np.ones(train.sum()), z[train]))
            xv = np.column_stack((np.ones(test.sum()), z[test]))
            def objective(beta):
                eta = xt @ beta
                loss = np.logaddexp(0, eta).sum() - y[train] @ eta + 5 * (beta[1:] @ beta[1:])
                gradient = xt.T @ (expit(eta) - y[train])
                gradient[1:] += 10 * beta[1:]
                return loss, gradient
            fit = minimize(objective, np.zeros(xt.shape[1]), jac=True, method='L-BFGS-B', options={'maxiter': 10000, 'ftol': 1e-13, 'gtol': 1e-8})
            if not fit.success:
                raise RuntimeError('Optimizer failed for ' + group + ' ' + name + ': ' + fit.message)
            loss = float(np.mean((expit(xv @ fit.x) - y[test]) ** 2))
            results[name].append(loss)
            print('  ', name, 'brier', format(loss, '.9f'), 'slope', format(fit.x[-1], '.9f') if name != 'B' else 'NA')
    for name in ('B', 'R', 'D'):
        print('overall', name, 'equal_component_brier', format(np.mean(results[name]), '.9f'))
    print('maximum_possible_gain_vs_B', format(np.mean(results['B']), '.9f'))


def main():
    if len(sys.argv) not in (2, 3) or sys.argv[2:] not in ([], ['retain']):
        raise SystemExit('Usage: python -I fr_check.py INPUT_ROOT [retain]')
    limits, bytag = load(Path(sys.argv[1]), retain=len(sys.argv)==3)
    issues = construct(limits, bytag)
    digest = hashlib.sha256()
    for a in issues:
        digest.update(f"{a['line']},{a['t']},{a['k']},{a['numerator']},{a['y']}\n".encode('utf-8'))
    print('sha256', digest.hexdigest(), 'issues', len(issues), 'positives', sum(a['y'] for a in issues))
    support = defaultdict(list)
    for a in issues:
        support[a['group']].append(a)
    gate = sum(len(items) >= 10 and len({a['y'] for a in items}) == 2 and len({a['rank'] for a in items}) > 1 for items in support.values())
    print('five_component_gate', gate, 'PASS' if gate >= 5 else 'FAIL: diagnostic fits only')
    contest(issues)


if __name__ == '__main__':
    main()
