"""Independent, read-only S52 decision audit."""
import hashlib
from threadpoolctl import threadpool_limits
import csv
import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
POLICIES = ('Matched', 'Raw')
STATES = ('Local','Early','Late','Solo')
EFFECTS = STATES + ('LocalGap', 'EarlyGap', 'LateGap', 'Remote') + tuple(
    k+s for k in ('Core','Wide') for s in ('In','Out','WithIn','WithOut','Cross'))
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


def validate_controls(tracks, ticks, refs, model):
    passed=0
    worst=0.
    beta=np.asarray(model['beta'])/model['sd']
    for d in range(24):
        ok=True
        starts=[np.argmin(abs(ticks.mean(0)-int(r)*88200))-12 for r in refs[d]]
        tail=np.concatenate([np.arange(t,t+15) for t in starts])
        for c in range(2):
            x=tracks[d,c,:,:,5]
            scale=np.array([np.std(x[:,v]) for v in (0,1)])
            # Constant terms of the predictor cancel on the pooled scale.
            diff=(x[1::2]-x[::2])/scale[None,:,None]
            a=diff[:,:,12:-12]
            linear=np.stack([np.correlate(w,beta,'valid') for w in diff.reshape(8,459)]).reshape(4,2,435)
            for pair in a:
                b,e=pair
                size=np.sqrt(np.mean(pair**2,axis=1))
                excess=b@(e-np.roll(e,217))/(435*np.prod(size)) if min(size)>0 else 0.
                ok=ok and min(size)>=.10 and excess>=.30
                worst=max(worst,float(np.sqrt(np.mean(pair[:,tail]**2,1)).max()))
            for i,j in itertools.combinations(range(4),2):
                for arm in (a,linear):
                    gap=(arm[i]-arm[j])*.5
                    for z in (gap,gap[:,tail]):
                        worst=max(worst,float(np.sqrt(np.mean(z**2,axis=1)).max()))
        passed+=int(ok)
    assert worst<1e-10
    return passed,worst


def audit(scores, local, worst):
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
    with (ROOT/'s52-measures.csv').open() as f:
        source=list(csv.DictReader(f))
    summary={}
    for e,p,r in itertools.product(EFFECTS,POLICIES,REGIONS):
        rows=[w for w in source if (w['effect'],w['policy'],w['region'])==(e,p,r)]
        assert len(rows)==24
        q={k:float(np.median([float(w[k]) for w in rows])) for k in list(rows[0])[4:-2]}
        for test in ('aligned','large'):
            q[test]=sum(int(w[test]) for w in rows)
        q['joint']=sum(int(w['aligned'])*int(w['large']) for w in rows)
        summary[e,p,r]=q
    with (ROOT/'s52-summary.csv').open() as f:
        for w in csv.DictReader(f):
            for key,value in summary.pop((w['effect'],w['policy'],w['region'])).items():
                close(float(w[key]),value,key)
    assert not summary
    sets={}
    for flag in ('aligned','large'):
        for r in REGIONS:
            for e in EFFECTS:
                sets[flag,r,e]=set.intersection(*({int(q['draw']) for q in source
                    if (q['policy'],q['region'],q['effect'],q[flag])==(p,r,e,'1')} for p in POLICIES))
            for name,group in [('Persistence',STATES),('RemoteContext',('EarlyGap','LateGap')),
                               ('Exterior',('WideWithIn','CoreWithIn','CoreOut','WideOut'))]:
                sets[flag,r,name]=set.intersection(*(sets[flag,r,e] for e in group))
    expected={}
    counts={}
    for e in EFFECTS+('Persistence','RemoteContext','Exterior'):
        allsets={}
        for test in ('aligned','large'):
            for r in REGIONS:
                allsets[test+r]=sets[test,r,e]
            allsets[test]=allsets[test+'Full']&allsets[test+'Tail']
        allsets['joint']=allsets['large']&allsets['aligned']
        counts[e]={k:len(v) for k,v in allsets.items()}
        for d in range(24):
            expected[d,e]={k:int(d in group) for k,group in allsets.items()}
    with (ROOT/'s52-draws.csv').open() as f:
        for w in csv.DictReader(f):
            key=int(w.pop('draw')),w.pop('effect')
            assert {k:int(v) for k,v in w.items()}==expected.pop(key)
    assert not expected
    with (ROOT/'s52-support.csv').open() as f:
        good=sum(1 for x in csv.DictReader(f) if x['state'] in STATES[1:3] and
                 min(int(x[k]) for k in ('moved','context'))>0 and
                 not any(int(x[k]) for k in ('inside','outside','overlap')))
    valid=local>=20 and counts['Persistence']['aligned']>=20 and all(
        transfer[p][s]['passed'] for p,s in itertools.product(POLICIES,STATES))
    return dict(transfer=transfer,acoustic=local,zero_max=worst,counts=counts,valid=valid,
                crossed=good,primary=valid and good==192 and counts['RemoteContext']['aligned']>=20,
                secondary=valid and counts['Exterior']['aligned']>=20)


def main():
    def sha(name):
        return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    ledger=json.loads((ROOT/'s52-ledger.json').read_text())
    assert ledger['seal']==sha('s52-seal.json') and len(ledger['files'])==6
    for k,v in ledger['files'].items():
        assert v==sha(k)
    seal=json.loads((ROOT/'s52-seal.json').read_text())
    assert seal['tracks']==sha('s52-tracks.npz')
    for k,v in seal['sources'].items():
        assert hashlib.sha256((ROOT/k).read_text(encoding='utf8').encode()).hexdigest()==v
    assert seal['replays']==192 and seal['hybrids']==768 and seal['replay_error']<=1e-8
    assert seal['seconds']<3600 and seal['projection_error']<1.e-8 and seal['prior']==20530
    assert len(seal['ids'])==len({w['codec'] for w in seal['ids']})==768
    model=json.loads((ROOT/'s45-model.json').read_text())['L12']
    with np.load(ROOT/'s52-tracks.npz',allow_pickle=False) as data:
        t=data['tracks']
        local,worst=validate_controls(t,data['ticks'],data['targets'],model)
        scores=transfer_scores(t,model)
    validate_transfer(read_csv(ROOT/'s52-transfer.csv',
                              ['draw','policy','edit','matched','rotated','gap']),scores)
    actual=json.loads((ROOT/'s52-gates.json').read_text())
    assert actual['zero_max']<1e-10
    compare_tree(actual,audit(scores,local,worst))
    print('PASS 384 forecasts, 72 summaries, 504 decisions, acoustic controls and ledger')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
