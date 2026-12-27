"""Independent, read-only S48 gate audit. Use --toy for in-memory checks only."""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
POLICIES = ('Matched', 'Raw')
AXES = ('C', 'A', 'H', 'L', 'R', 'O')
STATES = ('Local', 'Early', 'Late', 'Absent')
EFFECTS = STATES + ('LEarly', 'LLate', 'LAbsent', 'Remote')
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
    require(tracks.shape == (24, 2, 8, 2, 6, 459), 'Unexpected tracks shape')
    require(tracks.dtype == np.float64 and np.isfinite(tracks).all(),
            'Tracks must be finite float64')
    mean, sd, beta = (np.asarray(model[k], dtype=np.float64)
                      for k in ('mean', 'sd', 'beta'))
    require(all(v.shape == (25,) and np.isfinite(v).all()
                for v in (mean, sd, beta)), 'Invalid L12 vectors')
    require(np.all(sd > 0) and np.isfinite(model['intercept']), 'Invalid L12 scale')
    result = {}
    for draw, policy, edit in itertools.product(range(24), range(2), range(8)):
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


def validate_shapes(rows):
    expected = set(itertools.product(range(24), POLICIES, ('R', 'O'),
                                    STATES[1:], REGIONS, ('B', 'E')))
    stable = {}
    for row in rows:
        key = (int(row['draw']), row['policy'], row['axis'], row['state'], row['region'], row['view'])
        require(key in expected and key not in stable, f'Unexpected/duplicate shape key {key}')
        relative, cosine, actual = (float(row[k]) for k in ('relative', 'cosine', 'stable'))
        require(all(np.isfinite(v) for v in (relative, cosine, actual)), f'Nonfinite shape {key}')
        expected_stable = int(relative <= .30 and cosine >= .80)
        require(actual == expected_stable, f'Incorrect stable {key}')
        stable[key] = bool(expected_stable)
    require(set(stable) == expected, 'Missing shape rows')
    return stable


def gates(scores, hits, stable):
    transfer = {}
    for policy in POLICIES:
        transfer[policy] = {}
        for state_index, state in enumerate(STATES):
            means = np.array([np.mean([scores[d, policy, 2*state_index+b] for b in range(2)], axis=0)
                              for d in range(24)])
            matched, rotated, gap = np.median(means, axis=0)
            wins = int(np.sum(means[:, 2] >= .40))
            transfer[policy][state] = dict(matched=float(matched), rotated=float(rotated),
                                          gap=float(gap), wins=wins,
                                          passed=bool(matched >= .50 and abs(rotated) <= .10 and wins >= 20))
    local = sum(all(hits[d, p, 'A', e, 'Full'] for p in POLICIES for e in STATES)
                for d in range(24))
    valid = bool(local >= 20 and all(t['passed'] for branch in transfer.values() for t in branch.values()))
    names = EFFECTS + ('Persistence', 'Modulation', 'Stability')
    flags = {}
    for name in names:
        for region in REGIONS:
            if name == 'Stability':
                values = [all(stable[d,p,a,s,region,v] for p in POLICIES for a in ('R','O')
                              for s in STATES[1:] for v in ('B','E')) for d in range(24)]
            else:
                effects = STATES if name == 'Persistence' else (EFFECTS[4:7] if name == 'Modulation' else (name,))
                values = [all(hits[d,p,a,e,region] for p in POLICIES for a in ('R','O')
                              for e in effects) for d in range(24)]
            flags[name,region] = values
    counts = {n: dict(Full=sum(flags[n,'Full']), Tail=sum(flags[n,'Tail']),
                      Both=sum(x and y for x,y in zip(flags[n,'Full'],flags[n,'Tail']))) for n in names}
    passes = {n: bool(valid and counts[n]['Both'] >= 20) for n in names}
    passes['Modulation'] = bool(passes['Modulation'] and counts['Remote']['Both'] <= 3)
    passes['Stability'] = bool(passes['Stability'] and counts['Persistence']['Both'] >= 20)
    return dict(transfer=transfer, local=local, valid=valid, counts=counts, passes=passes)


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
    rng = np.random.default_rng(4801)
    tracks = np.zeros((24, 2, 8, 2, 6, 459), dtype=np.float64)
    model = dict(mean=[0.] * 25, sd=[1.] * 25, beta=[0.] * 25, intercept=.3)
    model['beta'][15] = -2.
    a = rng.normal(size=459)
    tracks[..., 0, 5, :] = a
    tracks[..., 1, 0, 12:447] = -a[15:450]
    scores = transfer_scores(tracks, model)
    require(len(scores)==384 and all(abs(v[0]-1.) < TOL for v in scores.values()), 'Signed lag prediction failed')
    require(abs(correlation(a[12:447], -a[15:450])) < .2, 'Wrong lag discrimination failed')
    require(correlation(a[15:450], -a[15:450]) < -.99, 'Sign discrimination failed')
    transfer_rows = [dict(draw=k[0], policy=k[1], edit=k[2], matched=v[0], rotated=v[1], gap=v[2])
                     for k,v in scores.items()]
    validate_transfer(transfer_rows,scores)
    rows = [dict(draw=d,policy=p,axis=a,effect=e,region=r,rms_B=.2,rms_E=.2,
                 sync=.7,shift=.1,excess=.6,hit=1)
            for d,p,a,e,r in itertools.product(range(24),POLICIES,AXES,EFFECTS,REGIONS)]
    shape_rows = [dict(draw=d,policy=p,axis=a,state=s,region=r,view=v,relative=.30,cosine=.80,stable=1)
                  for d,p,a,s,r,v in itertools.product(range(24),POLICIES,('R','O'),STATES[1:],REGIONS,('B','E'))]
    require(len(rows)==4608 and len(shape_rows)==1152,'Wrong manufactured row counts')
    hits, stable = validate_measures(rows), validate_shapes(shape_rows)
    baseline = gates(scores,hits,stable)
    require(baseline['valid'] and baseline['passes']['Stability'] and not baseline['passes']['Modulation'], 'Baseline failed')
    for d,p,a,r in itertools.product(range(24),POLICIES,('R','O'),REGIONS):
        hits[d,p,a,'Remote',r] = False
    require(gates(scores,hits,stable)['passes']['Modulation'], 'Remote exclusion failed')
    # Disjoint failures require the joint draw intersection, not marginal counts.
    for d in range(4):
        hits[d,'Matched','R','Local','Full'] = False
        hits[d+4,'Raw','O','Local','Tail'] = False
        stable[d,'Matched','R','Early','Full','B'] = False
        stable[d+4,'Raw','O','Absent','Tail','E'] = False
    partial = gates(scores,hits,stable)
    for name in ('Local','Persistence','Stability'):
        require(partial['counts'][name] == dict(Full=20,Tail=20,Both=16),f'Joint {name} failed')
    require(not partial['passes']['Stability'] and partial['passes']['Modulation'],'Partial propagation failed')
    # One failed state cannot be masked by averaging across states.
    bad_scores = dict(scores)
    for d in range(24):
        for edit in (6,7):
            bad_scores[d,'Raw',edit] = (0.,0.,0.)
    failed_transfer = gates(bad_scores,hits,stable)
    require(not failed_transfer['valid'] and not failed_transfer['transfer']['Raw']['Absent']['passed']
            and failed_transfer['transfer']['Raw']['Local']['passed'],'State independence failed')
    for d in range(5):
        hits[d,'Raw','A','Absent','Full'] = False
    failed = gates(scores,hits,stable)
    require(failed['local']==19 and not failed['valid'] and not any(failed['passes'].values()),'Local propagation failed')
    for validator, bad_rows, column in ((validate_measures,rows,'hit'),(validate_shapes,shape_rows,'stable')):
        bad_rows[0][column] = 0
        try:
            validator(bad_rows)
        except ValueError:
            pass
        else:
            raise ValueError('Corrupt flag accepted')
    compare_tree(baseline,baseline)
    print('S48 independent audit toy: PASS (384 transfer, 4608 measure, 1152 shape rows; lag, state, joint, local, remote and corrupt-flag checks)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    model = json.loads((ROOT / 's45-model.json').read_text(encoding='utf-8'))['L12']
    with np.load(ROOT / 's48-tracks.npz', allow_pickle=False) as archive:
        scores = transfer_scores(archive['tracks'], model)
    validate_transfer(read_csv(ROOT / 's48-transfer.csv',
                              ['draw', 'policy', 'edit', 'matched', 'rotated', 'gap']), scores)
    hits = validate_measures(read_csv(ROOT / 's48-measures.csv',
        ['draw', 'policy', 'axis', 'effect', 'region', 'rms_B', 'rms_E', 'sync', 'shift', 'excess', 'hit']))
    stable = validate_shapes(read_csv(ROOT / 's48-shapes.csv',
        ['draw', 'policy', 'axis', 'state', 'region', 'view', 'relative', 'cosine', 'stable']))
    actual = json.loads((ROOT / 's48-gates.json').read_text(encoding='utf-8'))
    compare_tree(actual, gates(scores, hits, stable))
    print('S48 independent audit: PASS (transfer recomputed; measure consistency and all gates verified)')


if __name__ == '__main__':
    main()
