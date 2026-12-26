"""Independent MILP check of nominal SW-02 bounds; prints aggregates only."""
import csv
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, vstack, csr_matrix


def read_links(path):
    groups = defaultdict(list)
    with open(path, newline='', encoding='utf-8') as source:
        for row in csv.DictReader(source):
            if row['clock'] == 'nominal' and row['earlier'] == '0':
                groups[row['sender'], int(row['cue_s'])].append(row)
    flows = defaultdict(list)
    labels = {}
    ranks = {}
    for (sender, cue), rows in groups.items():
        cue_rows = [r for r in rows if r['arm'] == 'cue']
        controls = [r for r in rows if r['arm'] == 'control']
        if len(cue_rows) != 1 or len(controls) != int(cue_rows[0]['controls']):
            raise ValueError('Malformed locator group')
        if int(cue_rows[0]['tick_s']) != cue:
            raise ValueError('Malformed cue')
        for row in rows:
            tick, rank, status = int(row['tick_s']), int(row['target_rank']), row['status']
            if status not in ('miss', 'other', 'near', 'repeat') or (rank == 0) != (status == 'miss'):
                raise ValueError('Malformed target')
            key = sender, tick
            if key in labels and labels[key] != (rank, status):
                raise ValueError('Inconsistent endpoint target')
            labels[key] = rank, status
            if rank:
                key = sender, rank
                if key in ranks and ranks[key][0] != status:
                    raise ValueError('Inconsistent rank status')
                ranks.setdefault(key, (status, set()))[1].add(tick)
        for row in controls:
            control = int(row['tick_s'])
            # The pressure grid of #3338 starts at b's origin on a's clock.
            if abs(cue - control) < 10 or (cue-4230) // 60 != (control-4230) // 60:
                raise ValueError('Ineligible link')
            flows[sender].append((cue, control))
    # Each first-mark rank must fall in a single ten-second span of issue ticks.
    for _, ticks in ranks.values():
        if max(ticks) - min(ticks) >= 10:
            raise ValueError('A target rank can occur in two selected windows')
    if set(flows) != {'a', 'b'}:
        raise ValueError('Expected both directions')
    return flows, labels


def solve_flow(links, labels, sender):
    if len(set(links)) != len(links):
        raise ValueError('Duplicate links')
    n = len(links)
    events = sorted({t for pair in links for t in pair})
    rr, cc, vv = [], [], []
    # Every interval [t, t+10) anchored at an observed endpoint is constrained.
    for i, t in enumerate(events):
        for j, pair in enumerate(links):
            count = sum(t <= x < t + 10 for x in pair)
            if count:
                rr.append(i); cc.append(j); vv.append(count)
    spacing = coo_matrix((vv, (rr, cc)), shape=(len(events), n)).tocsr()
    ones = np.ones(n, dtype=int)
    distance = np.array([abs(a - b) for a, b in links], dtype=int)
    scores = {k: [] for k in ('raw', 'screened', 'lower', 'upper')}
    for cue, control in links:
        cs, ts = labels[sender, cue][1], labels[sender, control][1]
        other_c, other_t = int(cs == 'other'), int(ts == 'other')
        disputed_c = int(cs in ('near', 'repeat'))
        disputed_t = int(ts in ('near', 'repeat'))
        base = other_c - other_t
        scores['raw'].append(int(cs != 'miss') - int(ts != 'miss'))
        scores['screened'].append(base)
        scores['lower'].append(base - disputed_t)
        scores['upper'].append(base + disputed_c)
    scores = {k: np.array(v, dtype=int) for k, v in scores.items()}

    def optimize(objective, maximize=False, count=None, dist=None):
        rows = [spacing]
        lows = [np.full(len(events), -np.inf)]
        highs = [np.ones(len(events))]
        if count is not None:
            rows.append(csr_matrix(ones.reshape(1, -1)))
            lows.append(np.array([count])); highs.append(np.array([count]))
        if dist is not None:
            rows.append(csr_matrix(distance.reshape(1, -1)))
            lows.append(np.array([dist])); highs.append(np.array([dist]))
        res = milp((-1 if maximize else 1) * objective, integrality=ones,
                   bounds=Bounds(np.zeros(n), ones),
                   constraints=LinearConstraint(vstack(rows, format='csr'),
                                                np.concatenate(lows), np.concatenate(highs)),
                   options={'mip_rel_gap': 0.0})
        if not res.success or res.x is None:
            raise RuntimeError('MILP failed to prove optimality')
        x = np.rint(res.x).astype(int)
        if np.max(np.abs(res.x - x)) > 1e-6 or np.any((x < 0) | (x > 1)):
            raise RuntimeError('Nonintegral solution')
        chosen = sorted(t for j, pair in enumerate(links) if x[j] for t in pair)
        if any(b - a < 10 for a, b in zip(chosen, chosen[1:])):
            raise RuntimeError('Spacing violation')
        if count is not None and int(ones @ x) != count:
            raise RuntimeError('Count mismatch')
        if dist is not None and int(distance @ x) != dist:
            raise RuntimeError('Distance mismatch')
        value = int(objective @ x)
        if abs(res.fun - (-value if maximize else value)) > 1e-5:
            raise RuntimeError('Objective mismatch')
        return value

    m = optimize(ones, maximize=True)
    d = optimize(distance, count=m)
    bounds = []
    for limit in (None, d):
        bounds.append({
            'raw': (optimize(scores['raw'], count=m, dist=limit),
                    optimize(scores['raw'], maximize=True, count=m, dist=limit)),
            'screened': (optimize(scores['screened'], count=m, dist=limit),
                         optimize(scores['screened'], maximize=True, count=m, dist=limit)),
            'credit': (optimize(scores['lower'], count=m, dist=limit),
                       optimize(scores['upper'], maximize=True, count=m, dist=limit)),
        })
    return m, d, bounds


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: slow_windows_milp.py DETAILS_CSV')
    flows, labels = read_links(sys.argv[1])
    results = {sender: solve_flow(flows[sender], labels, sender) for sender in ('a', 'b')}
    for sender, (m, d, bounds) in results.items():
        print(sender, 'pairs', m, 'minimum_distance_seconds', d)
        for name, endpoints in zip(('maximum_count', 'minimum_distance'), bounds):
            print(sender, name, *(f'{k}={v[0]}:{v[1]}' for k, v in endpoints.items()))
    print('pooled pairs', sum(x[0] for x in results.values()),
          'minimum_distance_seconds', sum(x[1] for x in results.values()))
    for index, name in enumerate(('maximum_count', 'minimum_distance')):
        print('pooled', name, *(f'{k}={sum(x[2][index][k][0] for x in results.values())}:'
                                f'{sum(x[2][index][k][1] for x in results.values())}'
                                for k in ('raw', 'screened', 'credit')))


if __name__ == '__main__':
    main()
