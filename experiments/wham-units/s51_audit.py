"""Independent, read-only S51 gate audit. Use --toy for in-memory checks only."""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
POLICIES = ('Matched', 'Raw')
AXES = ('C', 'A', 'H', 'L', 'R', 'O')
STATES = ('Local','Early','Late','Solo')
EFFECTS = STATES + ('LocalGap','EarlyGap','LateGap','LEarly','LLate','Remote')
PAIRS = [('Solo',s) for s in STATES[:3]] + [('Early','Local'),('Late','Local'),('Early','Late')]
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


def validate_predictions(rows):
    keys = set(itertools.product(range(24),POLICIES,'CRO',PAIRS,REGIONS))
    flags = {}
    for row in rows:
        key = int(row['draw']),row['policy'],row['axis'],(row['source'],row['state']),row['region']
        require(key in keys and key not in flags, f'Duplicate or extra {key}')
        g,h,s,t,v,q = [float(row[n]) for n in ('gain_B','gain_E','excess_B','excess_E','shared','q')]
        require(all(np.isfinite([g,h,s,t,v,q])) and (v>=.01 or q==0.), f'Numeric problem {key}')
        flags[key] = g>0 and h>0 and s>=.30 and t>=.30
        require(int(row['forecast'])==int(flags[key]), f'Bad forecast flag {key}')
    require(set(flags)==keys, 'Missing predictions')
    return flags


def gates(scores, hits, forecasts):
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
    def usable(table, a, s, r):
        return set.intersection(*({d for d in range(24) if table[d,p,a,s,r]} for p in POLICIES))
    regions = {}
    for r in REGIONS:
        sets = {e:usable(hits,'R',e,r) & usable(hits,'O',e,r) for e in EFFECTS}
        sets['Persistence'] = set.intersection(*(sets[e] for e in STATES))
        sets['Proximity'] = sets['LEarly'] & sets['LLate']
        sets['Omission'] = sets['EarlyGap'] & sets['LateGap']
        for pair in PAIRS:
            src,tgt=pair
            label='_'+src+'_'+tgt
            for a in 'CRO':
                sets[a+label] = usable(hits,a,tgt,r) & usable(hits,a,src,r) & usable(forecasts,a,pair,r)
            sets['Joint'+label] = sets['C'+label] & sets['R'+label] & sets['O'+label]
        regions[r] = sets
    counts = {n:dict(Full=len(x), Tail=len(regions['Tail'][n]), Both=len(x & regions['Tail'][n]))
              for n,x in regions['Full'].items()}
    passes = {n:bool((valid or (n[:2]=='C_' and local>=20)) and t['Both']>=20)
              for n,t in counts.items()}
    if counts['Remote']['Both']>3:
        passes['Proximity']=False
        passes['Omission']=False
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
    preds = [dict(draw=d,policy=p,axis=a,source=src,state=s,region=r,gain_B=.2,gain_E=.1,
                  excess_B=.3,excess_E=.4,shared=.05,q=.6,forecast=1)
             for d,p,a,(src,s),r in itertools.product(range(24),POLICIES,'CRO',PAIRS,REGIONS)]
    hits, flags = validate_measures(rows), validate_predictions(preds)
    baseline = gates(scores,hits,flags)
    require(baseline['valid'] and not baseline['passes']['Proximity'] and not baseline['passes']['Omission'],
            'Remote control failed')
    for d in range(3,24):
        hits[d,'Raw','O','Remote','Tail']=False
    ok=gates(scores,hits,flags)
    require(ok['passes']['Proximity'] and ok['passes']['Omission'],'Three is allowed')
    for d in range(4):
        hits[d,'Matched','R','Solo','Full'] = False
        flags[d+4,'Raw','C',('Solo','Local'),'Tail'] = False
        hits[d,'Raw','O','LEarly','Full'] = False
        hits[d+4,'Matched','R','LLate','Tail'] = False
    partial = gates(scores,hits,flags)
    for name in ('Joint_Solo_Local','Proximity'):
        require(partial['counts'][name] == dict(Full=20,Tail=20,Both=16),f'Joint {name} failed')
        require(not partial['passes'][name],f'{name} passed despite only 16')
    require(partial['passes']['Persistence'] and partial['passes']['C_Solo_Local'],'Incorrect individual')
    bad = dict(scores)
    for d in range(24):
        for j in (6,7):
            bad[d,'Raw',j] = (0.,0.,0.)
    failed = gates(bad,hits,flags)
    require(not failed['valid'] and failed['passes']['C_Solo_Local'] and
            not failed['passes']['Persistence'],'Transfer propagation failed')
    for d in range(5):
        hits[d,'Raw','A','Solo','Full'] = False
    failed = gates(scores,hits,flags)
    require(failed['local']==19 and not any(failed['passes'].values()),'Local propagation failed')
    for validator, bad_rows, column in ((validate_measures,rows,'hit'),(validate_predictions,preds,'forecast')):
        bad_rows[0][column] = 0
        try:
            validator(bad_rows)
        except ValueError:
            pass
        else:
            raise ValueError('Corrupt flag accepted')
    compare_tree(baseline,baseline)
    print('S51 independent audit toy PASS (transfer, joint decisions and control failures)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    model = json.loads((ROOT / 's45-model.json').read_text(encoding='utf-8'))['L12']
    with np.load(ROOT / 's51-tracks.npz', allow_pickle=False) as archive:
        scores = transfer_scores(archive['tracks'], model)
    validate_transfer(read_csv(ROOT / 's51-transfer.csv',
                              ['draw', 'policy', 'edit', 'matched', 'rotated', 'gap']), scores)
    hits = validate_measures(read_csv(ROOT / 's51-measures.csv',
        ['draw', 'policy', 'axis', 'effect', 'region', 'rms_B', 'rms_E', 'sync', 'shift', 'excess', 'hit']))
    flags = validate_predictions(read_csv(ROOT / 's51-predictions.csv',
        ['draw','policy','axis','source','state','region','gain_B','gain_E','excess_B','excess_E','shared','q','forecast']))
    actual = json.loads((ROOT / 's51-gates.json').read_text(encoding='utf-8'))
    compare_tree(actual, gates(scores, hits, flags))
    print('S51 independent audit: PASS (transfer recomputed; measure consistency and all gates verified)')


if __name__ == '__main__':
    main()
