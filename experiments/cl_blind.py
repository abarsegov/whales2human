"""CL-01..03 frozen exploratory grouping. No behavioural data enter fitting."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import argparse
import hashlib
import json
import itertools
import numpy as np

CHOICES = tuple((d, k) for d in range(2) for k in (2, 3, 4))
BINS = 24
ITERATIONS = 30


def features(events):
    a = np.asarray(events, dtype=float)
    t = (a[:, 0] - a[0, 0]) / max(1., a[-1, 0] - a[0, 0])
    b = a[:, 1].astype(int)
    profiles = []
    for n in (6, 12, 24):
        h = np.array([np.histogram(t[b == c], bins=n, range=(0, 1))[0] for c in (0, 1)], float)
        total = h.sum(axis=0)
        activity = np.sqrt(total / max(1., total.sum()) * n)
        balance = np.abs(h[0] - h[1]) / (total + 2.)
        profiles.append(np.column_stack((activity, balance)))
    return np.concatenate([x.ravel() / np.sqrt(len(x)) for x in profiles]), profiles[-1], np.log1p([len(a), a[-1, 0]-a[0, 0]])


def distances(streams):
    fs = [features(s) for s in streams]
    x = np.array([f[0] for f in fs]); y = np.array([f[1] for f in fs])
    eu = np.sqrt(np.maximum(0., ((x[:, None]-x[None])**2).mean(axis=2)))
    # Vectorized across all ordered series pairs; DTW has fixed Sakoe-Chiba radius 4.
    n = len(x); prev = np.full((BINS+1, n, n), np.inf); prev[0] = 0.
    for i in range(1, BINS+1):
        cur = np.full_like(prev, np.inf)
        for j in range(max(1, i-4), min(BINS, i+4)+1):
            cost = ((y[:, None, i-1]-y[None, :, j-1])**2).mean(axis=2)
            cur[j] = cost + np.minimum(np.minimum(prev[j], cur[j-1]), prev[j-1])
        prev = cur
    dtw = np.sqrt(prev[BINS] / BINS)
    return (eu, dtw), np.array([f[2] for f in fs])


def medoids(d, ids, groups, k):
    ids = np.asarray(sorted(ids), int)
    if len(ids) < k: return None
    w = np.array([1./np.sum(groups[ids] == groups[i]) for i in ids])
    sub = d[np.ix_(ids, ids)]
    m = [int(np.argmin(sub @ w))]
    while len(m) < k:
        score = np.min(sub[:, m], axis=1); score[m] = -1.
        m.append(int(np.argmax(score)))
    for _ in range(ITERATIONS):
        labels = np.argmin(sub[:, m], axis=1)
        new = []
        for c in range(k):
            member = np.flatnonzero(labels == c)
            if not len(member): return None
            new.append(int(member[np.argmin(sub[np.ix_(member, member)] @ w[member])]))
        if new == m: break
        m = new
    labels = np.argmin(sub[:, m], axis=1)
    if len(np.unique(labels)) != k: return None
    return ids[np.array(m)], ids, labels


def score(d, cues, groups, fit, test, matched=False):
    if fit is None: return np.full(len(test), -1.), np.zeros(len(test), int)
    m, train, labels = fit
    assigned = np.argmin(d[np.ix_(test, m)], axis=1)
    out = []
    scale = np.maximum(cues[train].std(axis=0), 1e-6)
    for i, c in zip(test, assigned):
        means = []
        for j in range(len(m)):
            members = train[labels == j]
            if matched:
                cd = np.sum(((cues[members]-cues[i])/scale)**2, axis=1)
                members = members[np.argsort(cd, kind='stable')[:max(2, (len(members)+1)//2)]]
            # Equal training-unit weighting inside each reference cluster.
            means.append(float(np.mean([np.mean(d[i, members[groups[members] == g]]) for g in np.unique(groups[members])])) )
        a = means[c]; b = min(v for j, v in enumerate(means) if j != c)
        out.append((b-a)/max(a, b, 1e-12))
    return np.array(out), assigned


def run(streams, groups, recurring=None):
    ds, cues = distances(streams); groups = np.asarray(groups)
    units = tuple(np.unique(groups).tolist()); cache = {}; selections = {}
    def fit(choice, used):
        key = choice, tuple(used)
        if key not in cache:
            cache[key] = medoids(ds[choice[0]], np.flatnonzero(np.isin(groups, used)), groups, choice[1])
        return cache[key]
    def choose(used):
        used = tuple(used)
        if used not in selections:
            grades = []
            for choice in CHOICES:
                grades.append(np.mean([np.mean(score(ds[choice[0]], cues, groups, fit(choice, tuple(g for g in used if g != val)), np.flatnonzero(groups == val))[0]) for val in used]))
            selections[used] = CHOICES[int(np.argmax(grades))]
        return selections[used]
    folds = []
    for hold in units:
        used = tuple(g for g in units if g != hold); test = np.flatnonzero(groups == hold)
        chosen = choose(used); fitted = fit(chosen, used); d = ds[chosen[0]]
        val, labels = score(d, cues, groups, fitted, test)
        matched = score(d, cues, groups, fitted, test, True)[0]
        # Cue-only score uses acoustic assignments and reference labels, not cue fitting.
        cue_d = np.sqrt(np.mean(((cues[:, None]-cues[None])/np.maximum(cues[fitted[1]].std(axis=0), 1e-6))**2, axis=2)) if fitted is not None else np.zeros_like(d)
        cue_vals = []
        if fitted is not None:
            for i, lab in zip(test, labels):
                means = [np.mean([np.mean(cue_d[i, fitted[1][(fitted[2] == c) & (groups[fitted[1]] == g)]]) for g in np.unique(groups[fitted[1][fitted[2] == c]])]) for c in range(chosen[1])]
                a = means[lab]; b = min(v for c, v in enumerate(means) if c != lab)
                cue_vals.append((b-a)/max(a,b,1e-12))
        agree = []; comparable = 0; possible = len(test)*(len(test)-1)//2 * len(used)
        ii, jj = np.triu_indices(len(test), 1)
        for drop in used:
            reduced = tuple(g for g in used if g != drop)
            ch = choose(reduced); ff = fit(ch, reduced)
            if fitted is None or ff is None or not len(ii): continue
            alt = score(ds[ch[0]], cues, groups, ff, test)[1]
            agree.append(float(np.mean((labels[ii] == labels[jj]) == (alt[ii] == alt[jj])))); comparable += len(ii)
        support = [] if fitted is None else [len(np.unique(groups[fitted[1][fitted[2] == c]])) for c in range(chosen[1])]
        sizes = [] if fitted is None else [int(np.sum(fitted[2] == c)) for c in range(chosen[1])]
        folds.append(dict(unit=int(hold), choice=list(chosen), n=len(test), transfer=float(np.mean(val)), matched=float(np.mean(matched)), cue=float(np.mean(cue_vals)) if cue_vals else 1., stability=float(np.mean(agree)) if agree else None, comparable=comparable, possible=possible, train_sizes=sizes, train_support=support, held_sizes=np.bincount(labels, minlength=chosen[1]).tolist(), valid=fitted is not None))
    primary = float(np.mean([f['transfer'] for f in folds])); eligible = [f for f in folds if f['n'] >= 2]
    stable_values = [f['stability'] for f in eligible if f['stability'] is not None]
    stability = float(np.mean(stable_values)) if stable_values else 0.
    min_delete = min(np.mean([f['transfer'] for f in folds if f['unit'] != g]) for g in units)
    gates = dict(practical=primary >= .15, stability=stability >= .80, comparable=all(f['comparable'] == f['possible'] for f in eligible) and len(eligible)>=2, support=all(f['valid'] and min(f['train_sizes'],default=0)>=2 and min(f['train_support'],default=0)>=2 for f in folds), noncollapse=len(eligible)>=2 and np.mean([sum(n>0 for n in f['held_sizes'])>=2 for f in eligible])>=.80, deletion=min_delete>0, cues=np.mean([f['matched'] for f in folds])>=max(.15,.75*primary) and primary-np.mean([f['cue'] for f in folds])>=.05)
    gates = {k: bool(v) for k, v in gates.items()}
    return dict(primary=primary, stability=stability, min_delete=float(min_delete), gates=gates, folds=folds)


def synthetic(streams, seed, plant):
    rng = np.random.default_rng(seed); out=[]
    for stream in streams:
        counts = np.bincount(np.array(stream)[:,1].astype(int), minlength=2)
        # Labels are independent of size/group, used only in generator, never returned.
        organization = rng.integers(2)
        knots = np.linspace(0,1,9); rates = rng.lognormal(0,.45,9)
        grid = (np.arange(4096)+.5)/4096
        shared = np.interp(grid,knots,rates)
        if plant:
            envelope = .04 + np.exp(-.5*((grid-.25)/.055)**2) if organization==0 else .04+np.exp(-.5*((grid-.20)/.055)**2)+np.exp(-.5*((grid-.80)/.055)**2)
            shared *= envelope
        probs=shared/shared.sum()
        t0 = rng.choice(grid, int(counts[0]), p=probs)
        t1 = rng.choice(grid, int(counts[1]), p=probs)
        if plant and organization==1:
            coupled = rng.random(len(t1))<.85
            t1[coupled] = np.clip(rng.choice(t0, int(coupled.sum()))+.008+rng.normal(0,.001,int(coupled.sum())),0,1)
        duration=max(1,stream[-1][0]-stream[0][0])
        events=sorted([(int(round(t*duration)),0) for t in t0]+[(int(round(t*duration)),1) for t in t1])
        origin=events[0][0]; out.append([(t-origin,c) for t,c in events])
    return out


def load(path):
    from pulse_source import series
    raw, repeated=series(Path(path)); streams=[]; groups=[]
    # IDs determine folds only; no ID is passed into feature construction.
    keys=sorted(raw); mapping={k:(0 if k in repeated else 1+keys.index(k)) for k in keys}
    for key in keys:
        for s in raw[key]:
            if len({b for _,b in s})==2: streams.append(s); groups.append(mapping[key])
    assert len(streams)==82 and len(set(groups))==10 and len(repeated)==4
    return streams,np.array(groups)


def complete(streams, groups):
    result=run(streams,groups)
    ids=np.flatnonzero(groups!=0)
    omitted=run([streams[i] for i in ids],groups[ids])
    result['recurring_omitted_primary']=omitted['primary']
    result['recurring_omitted_gates']=omitted['gates']
    result['gates']['recurring']=omitted['primary']>0 and all(v for k,v in omitted['gates'].items() if k not in ('practical','cues'))
    return result


def check():
    streams=[[(j*10+(i%2)*j*j,c) for j in range(12) for c in (0,1)] for i in range(12)]
    groups=np.repeat(np.arange(6),2)
    d,c=distances(streams)
    swapped=[[(t,1-b) for t,b in s] for s in streams]
    assert all(np.allclose(a,b) for a,b in zip(d,distances(swapped)[0]))
    assert all(np.allclose(a,a.T) and np.allclose(np.diag(a),0) for a in d)
    # Outer fitting and choice depend only on training submatrices, tested directly.
    train=np.flatnonzero(groups!=5)
    for choice in CHOICES:
        original=medoids(d[choice[0]],train,groups,choice[1])
        changed=d[choice[0]].copy(); changed[10:,:]=999;changed[:,10:]=999
        other=medoids(changed,train,groups,choice[1])
        assert (original is None)==(other is None)
        if original is not None: assert all(np.array_equal(a,b) for a,b in zip(original,other))
    result=run(streams,groups)
    assert np.isfinite(result['primary'])
    altered=list(streams); altered[-2:]=[[(j*j*91,c) for j in range(12) for c in (0,1)]]*2
    changed_result=run(altered,groups)
    assert result['folds'][-1]['choice']==changed_result['folds'][-1]['choice']
    assert result['folds'][-1]['train_sizes']==changed_result['folds'][-1]['train_sizes']
    json.dumps(result, allow_nan=False)
    assert len(synthetic(streams,401,False))==12
    print('CL check passed: role invariance, distance symmetry, training isolation, degenerate fixture, synthetic shape')


def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['check','controls','real']);p.add_argument('csv',nargs='?');p.add_argument('outdir',nargs='?');p.add_argument('--part',type=int,default=0);p.add_argument('--parts',type=int,default=1);a=p.parse_args()
    if a.mode=='check': check();return
    if not a.csv or not a.outdir: p.error('CSV and OUTDIR required')
    out=Path(a.outdir);out.mkdir(parents=True,exist_ok=True)
    signature=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    streams,groups=load(a.csv)
    if a.mode=='controls':
        for plant,seeds in ((False,range(401,420)),(True,range(501,511))):
            for seed in seeds:
                if seed % a.parts != a.part: continue
                target=out/f'cl-{seed}.json'
                if target.exists(): raise FileExistsError('Refusing to replace a retained run')
                result=complete(synthetic(streams,seed,plant),groups)
                result.update(seed=seed,plant=plant,script_sha256=signature)
                target.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
                print(json.dumps(dict(kind='positive' if plant else 'negative',seed=seed,primary=result['primary'],gates=result['gates'])),flush=True)
    else:
        target=out/'cl-real.json'
        if target.exists(): raise FileExistsError('Refusing to replace a retained run')
        controls=[json.loads((out/f'cl-{s}.json').read_text()) for s in list(range(401,420))+list(range(501,511))]
        assert all(c['script_sha256']==signature for c in controls)
        negatives=[c['primary'] for c in controls if not c['plant']];positives=[c['primary'] for c in controls if c['plant']]
        ceiling=max(negatives); sensitivity=sum(v>ceiling for v in positives)>=8 and np.median(positives)>ceiling
        result=complete(streams,groups);result['script_sha256']=signature
        result['gates'].update(sensitivity=bool(sensitivity),null=result['primary']>ceiling)
        result['tail_rank']=(1+sum(v>=result['primary'] for v in negatives))/20
        result['bonferroni_3_diagnostic']=min(1.,3*result['tail_rank']);result['qualified']=all(result['gates'].values())
        target.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k!='folds'},sort_keys=True))

if __name__=='__main__': main()
