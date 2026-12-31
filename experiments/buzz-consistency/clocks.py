"""FL157. Exhaust the seven-date product of whole-tag displacements."""
from contextlib import contextmanager
from itertools import permutations,product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import original


@contextmanager
def date_scope(p,g):
    groups = p.GROUPS
    p.GROUPS = [groups[g]]
    try:
        yield
    finally:
        p.GROUPS = groups


def offsets(group):
    day,prefix,tags = group
    values = (-3,3) if len(tags)==2 else (-6,0,6)
    for choice in permutations(values):
        shift = {prefix+tag:z*60000 for tag,z in zip(tags,choice,strict=True)}
        assert all(abs(x-y) in (360000,720000) for x,y in permutations(shift.values(),2))
        yield shift


def shift(tables,delta):
    return {tag:dict(r,t=r['t']+delta.get(tag,0)) for tag,r in tables.items()}


def identities(d,delta):
    keys = []
    for di,t,x,y,cue in zip(d['direction'],d['t'],d['X'],d['y'],d['C']):
        a,b = di.split('>')
        keys.append((di,int(t)-delta.get(b,0)))
    assert len(set(keys))==len(keys)
    return set(keys)


def audit(p,tables,d,delta):
    assigned = {}
    for di,t,x,y,c in zip(d['direction'],d['t'],d['X'],d['y'],d['C']):
        a,b = di.split('>')
        s = int(t-60000-round(60000*x[15]))
        assert t-180000<s<=t-120000
        i = p.locate(tables[a],s-delta.get(a,0))
        j = p.locate(tables[b],t-delta.get(b,0))
        assert i>=0 and j>=0 and tables[a]['flag'][i]==c and tables[b]['flag'][j]==y
        assert assigned.setdefault((a,i),c)==c and assigned.setdefault((b,j),y)==y
        earlier = p.locate(tables[a],s-delta.get(a,0)-60000)
        assert earlier>=0 and tables[a]['flag'][earlier]==0
        assert assigned.setdefault((a,earlier),0)==0


def support(d):
    cell = 4*d['g']+2*d['X'][:,6].astype(int)+d['C'].astype(int)
    counts = np.bincount(cell,minlength=28).reshape((7,4))
    return int(np.sum((counts.min(axis=1)>=10)&(counts.sum(axis=1)>=100)))


def combine(parts):
    return {key:np.concatenate([q[key] for q in parts]) for key in parts[0]}


def cache_panels(p,tables,real):
    observed = identities(real,{})
    out = []
    for g,group in enumerate(p.GROUPS):
        variants = []
        for delta in offsets(group):
            with date_scope(p,g):
                v,_ = p.extract(shift(tables,delta))
            v['g'].fill(g)
            audit(p,tables,v,delta)
            keys = identities(v,delta)
            complete = set(v['direction'])==set(real['direction'][real['g']==g])
            variants.append((v,delta,len(keys&observed),complete))
        out.append(variants)
    assert list(map(len,out))==[6,2,2,2,2,6,2]
    return out


def evaluate(p,d):
    n = len(d['y'])
    scores = {k:np.full(n,np.nan) for k in 'RCG'}
    for cols in (7,16):
        for f in p.folds(d,.1,cols):
            idx = f[2]
            if cols==7:
                scores['R'][idx],_ = p.fit(f,d)
            else:
                for name in 'CG':
                    scores[name][idx],_ = p.fit(f,d,d['C'],name=='G')
    weights = p.weights(d,np.arange(n))
    assert all(np.isfinite(x).all() for x in scores.values())
    return {k:weights@((x-d['y'])**2) for k,x in scores.items()}


def crosscheck(p,tables,d,delta,scores):
    whole,_ = p.extract(shift(tables,delta))
    assert whole.keys()==d.keys()
    for k in whole:
        if k=='future':
            assert np.array_equal(whole[k],d[k],equal_nan=True)
        else:
            assert np.array_equal(whole[k],d[k]),k
    ref = p.score(whole)
    assert support(d)==ref['supported']
    assert all(abs(scores[k]-ref['brier'][k])<1e-12 for k in scores)
    print('full extraction and score check',len(d['C']),*('%.12f'%scores[k] for k in 'RCG'))


def main(root):
    p,tables,real,_ = original(root)
    audit(p,tables,real,{})
    obs = evaluate(p,real)
    crosscheck(p,tables,real,{},obs)
    variants = cache_panels(p,tables,real)
    results = []
    missed = []
    for i,mix in enumerate(product(*variants)):
        d = combine([v for v,_,_,_ in mix])
        intact = all(x[-1] for x in mix)
        if not intact:
            missed.append((len(np.unique(d['direction'])),len(np.unique(d['g']))))
            continue
        scores = evaluate(p,d)
        shared = sum(x[2] for x in mix)
        if i in (0,1151):
            move = {k:v for _,delta,_,_ in mix for k,v in delta.items()}
            assert len(move)==16
            crosscheck(p,tables,d,move,scores)
            assert shared==len(identities(d,move)&identities(real,{}))
        results.append((len(d['y']),shared,support(d),scores['C']-scores['G'],scores['R']-scores['G']))
    assert len(results)+len(missed)==1152
    print('complete and incomplete',len(results),len(missed),'missing directions or dates',
          sum(n<22 for n,g in missed),sum(g<7 for n,g in missed))
    if not results:
        return
    table = np.asarray(results)
    for name,col in zip(('rows','shared original recipient keys','supported dates'),table.T[:3]):
        print(name,'min median max',int(min(col)),float(np.median(col)),int(max(col)))
    for lab,part in [('complete',table),('at least five supported dates',table[table[:,2]>=5])]:
        print(lab,len(part))
        if not len(part):
            continue
        for k,vec in zip('CR',part.T[3:]):
            observed = obs[k]-obs['G']
            print(k+'-G','observed %.12f'%observed,'at least',int(sum(vec>=observed-1e-12)),
                  'positive',int(sum(vec>0)),'min median max',
                  *('%.12f'%q for q in (min(vec),np.median(vec),max(vec))))
    print('all displaced tag clocks distinct within encounter, full product checked')


if __name__=='__main__':
    main(Path(sys.argv[1]))
