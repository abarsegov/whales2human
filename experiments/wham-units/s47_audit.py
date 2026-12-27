"""Independent, read-only S47 gate audit. Use --toy for in-memory checks only."""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
POLICIES = ('Matched', 'Raw')
AXES = ('C', 'A', 'H', 'L', 'R', 'O')
EFFECTS = ('Far', 'Near', 'Joint')
REGIONS = ('Full', 'Tail')
TOL = 1e-9


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, label):
    require(np.isfinite(actual) and abs(actual - expected) <= TOL,
            f'{label}: {actual!r} != {expected!r}')


def correlation(x, y):
    x, y = np.asarray(x), np.asarray(y)
    x, y = x - x.mean(), y - y.mean()
    denominator = np.linalg.norm(x) * np.linalg.norm(y)
    require(denominator > 1e-12, 'Degenerate Pearson correlation')
    return float(x @ y / denominator)


def transfer_scores(tracks, model):
    require(tracks.shape == (24, 2, 4, 2, 6, 459), 'Unexpected tracks shape')
    require(tracks.dtype == np.float64 and np.isfinite(tracks).all(),
            'Tracks must be finite float64')
    mean, sd, beta = (np.asarray(model[k], dtype=np.float64)
                      for k in ('mean', 'sd', 'beta'))
    require(all(v.shape == (25,) and np.isfinite(v).all()
                for v in (mean, sd, beta)), 'Invalid L12 vectors')
    require(np.all(sd > 0) and np.isfinite(model['intercept']), 'Invalid L12 scale')
    result = {}
    for draw, policy, edit in itertools.product(range(24), range(2), range(4)):
        a = tracks[draw, policy, edit, 0, 5]
        require(a.std() > 1e-12, 'Constant A input')
        a = (a - a.mean()) / a.std(ddof=0)
        windows = np.lib.stride_tricks.sliding_window_view(a, 25)
        prediction = ((windows - mean) / sd) @ beta + model['intercept']
        target = tracks[draw, policy, edit, 1, 0, 12:447]
        matched = correlation(prediction, target)
        rotated = correlation(prediction, np.roll(target, 217))
        result[draw, POLICIES[policy], edit] = (matched, rotated, matched - rotated)
    return result


def read_csv(path, columns):
    with path.open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == columns, f'{path.name}: unexpected columns')
        return list(reader)


def validate_transfer(rows, expected):
    seen = set()
    for row in rows:
        key = (int(row['draw']), row['policy'], int(row['edit']))
        require(key in expected and key not in seen, f'Unexpected/duplicate transfer key {key}')
        seen.add(key)
        for column, value in zip(('matched', 'rotated', 'gap'), expected[key]):
            close(float(row[column]), value, f'Transfer {key} {column}')
    require(seen == set(expected), 'Missing transfer rows')


def validate_measures(rows):
    expected = set(itertools.product(range(24), POLICIES, AXES, EFFECTS, REGIONS))
    hits = {}
    for row in rows:
        key = (int(row['draw']), row['policy'], row['axis'], row['effect'], row['region'])
        require(key in expected and key not in hits, f'Unexpected/duplicate measure key {key}')
        values = {k: float(row[k]) for k in ('rms_B', 'rms_E', 'sync', 'shift', 'excess', 'hit')}
        require(all(np.isfinite(v) for v in values.values()), f'Nonfinite measure {key}')
        require(values['rms_B'] >= 0 and values['rms_E'] >= 0, f'Negative RMS {key}')
        close(values['excess'], values['sync'] - values['shift'], f'Excess {key}')
        hit = int(min(values['rms_B'], values['rms_E']) >= .10 and values['excess'] >= .30)
        require(values['hit'] == hit, f'Incorrect hit {key}')
        hits[key] = bool(hit)
    require(set(hits) == expected, 'Missing measure rows')
    return hits


def gates(scores, hits):
    transfer = {}
    for policy in POLICIES:
        means = np.array([np.mean([scores[d, policy, e] for e in range(4)], axis=0)
                          for d in range(24)])
        matched, rotated, gap = np.median(means, axis=0)
        wins = int(np.sum(means[:, 2] >= .40))
        transfer[policy] = dict(matched=float(matched), rotated=float(rotated),
                                gap=float(gap), wins=wins,
                                passed=bool(matched >= .50 and abs(rotated) <= .10 and wins >= 20))
    local = sum(all(hits[d, p, 'A', e, 'Full'] for p in POLICIES for e in ('Near', 'Far'))
                for d in range(24))
    valid = bool(all(t['passed'] for t in transfer.values()) and local >= 20)
    counts = {}
    for effect in EFFECTS:
        by_region = {r: [all(hits[d, p, a, effect, r] for p in POLICIES for a in ('R', 'O'))
                         for d in range(24)] for r in REGIONS}
        counts[effect] = {r: sum(by_region[r]) for r in REGIONS}
        counts[effect]['Both'] = sum(x and y for x, y in zip(by_region['Full'], by_region['Tail']))
    return dict(transfer=transfer, local=local, valid=valid, counts=counts,
                passes={e: bool(valid and counts[e]['Both'] >= 20) for e in EFFECTS})


def compare_tree(actual, expected, label='gates'):
    if isinstance(expected, dict):
        require(isinstance(actual, dict) and set(actual) == set(expected), f'{label}: wrong keys')
        for key in expected:
            compare_tree(actual[key], expected[key], f'{label}.{key}')
    elif isinstance(expected, bool):
        require(type(actual) is bool and actual == expected, f'{label}: wrong boolean')
    elif isinstance(expected, int):
        require(type(actual) is int and actual == expected, f'{label}: wrong integer')
    else:
        require(type(actual) in (float, int), f'{label}: wrong numeric type')
        close(actual, expected, label)


def toy():
    rng = np.random.default_rng(4701)
    tracks = np.zeros((24, 2, 4, 2, 6, 459), dtype=np.float64)
    model = dict(mean=[0.] * 25, sd=[1.] * 25, beta=[0.] * 25, intercept=.3)
    model['beta'][15] = -2.
    a = rng.normal(size=459)
    tracks[..., 0, 5, :] = a
    tracks[..., 1, 0, 12:447] = -a[15:450]
    scores = transfer_scores(tracks, model)
    require(all(abs(v[0] - 1.) < TOL for v in scores.values()), 'Signed lag prediction failed')
    wrong = correlation(a[12:447], -a[15:450])
    require(abs(wrong) < .2, 'Toy fails to discriminate wrong lag')
    require(correlation(a[15:450], -a[15:450]) < -.99, 'Toy sign discrimination failed')
    rows = [dict(draw=d, policy=p, axis=a, effect=e, region=r,
                 rms_B=.2, rms_E=.2, sync=.7, shift=.1, excess=.6, hit=1)
            for d, p, a, e, r in itertools.product(range(24), POLICIES, AXES, EFFECTS, REGIONS)]
    hits = validate_measures(rows)
    baseline = gates(scores, hits)
    require(baseline['valid'] and all(baseline['passes'].values()), 'All-pass toy failed')
    # Disjoint four-draw failures leave region marginals passing while their
    # intersection fails the jointly required threshold.
    for d in range(4):
        hits[d, 'Matched', 'R', 'Far', 'Full'] = False
        hits[d + 4, 'Raw', 'O', 'Far', 'Tail'] = False
    partial = gates(scores, hits)
    require(partial['counts']['Far'] == dict(Full=20, Tail=20, Both=16)
            and not partial['passes']['Far'] and partial['passes']['Near'], 'Joint/partial toy failed')
    for d in range(5):
        hits[d, 'Raw', 'A', 'Near', 'Full'] = False
    failed = gates(scores, hits)
    require(failed['local'] == 19 and not failed['valid'] and not any(failed['passes'].values()),
            'Local gate propagation failed')
    rows[0]['hit'] = 0
    try:
        validate_measures(rows)
    except ValueError:
        pass
    else:
        raise ValueError('Corrupt hit was accepted')
    compare_tree(baseline, baseline)
    print('S47 independent audit toy: PASS (signed lag, joint/partial failures, local failure, corrupt hit)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    model = json.loads((ROOT / 's45-model.json').read_text(encoding='utf-8'))['L12']
    with np.load(ROOT / 's47-tracks.npz', allow_pickle=False) as archive:
        scores = transfer_scores(archive['tracks'], model)
    validate_transfer(read_csv(ROOT / 's47-transfer.csv',
                              ['draw', 'policy', 'edit', 'matched', 'rotated', 'gap']), scores)
    hits = validate_measures(read_csv(ROOT / 's47-measures.csv',
        ['draw', 'policy', 'axis', 'effect', 'region', 'rms_B', 'rms_E', 'sync', 'shift', 'excess', 'hit']))
    actual = json.loads((ROOT / 's47-gates.json').read_text(encoding='utf-8'))
    compare_tree(actual, gates(scores, hits))
    print('S47 independent audit: PASS (transfer recomputed; measure consistency and all gates verified)')


if __name__ == '__main__':
    main()
