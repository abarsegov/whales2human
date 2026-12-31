"""FL163. Direct reconstruction of the two-dimensional predictions."""
from collections import Counter
from hashlib import sha1
from pathlib import Path
import sys
from types import ModuleType

import numpy as np

NAMES = ('history','temporary','phase','rate','mean')
V = np.array([[1,0],[1,1],[1,2]],dtype=float)


def load(code,dialogue,retagged,links):
    raw = code.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='8c9185d1b26e65801c0d805ca42d7c1addc8de7b'
    p = ModuleType('parent')
    exec(compile(raw,'score.py','exec'),p.__dict__)
    table = p.table
    def read(path,*args,**kwargs):
        return table(links if path=='tools/coda-pairs.csv' else path,*args,**kwargs)
    p.table = read
    recs,bouts = p.inputs(dialogue,retagged)
    real,counts = p.collect(recs,bouts)
    assert sum(counts.values())-counts['issued']==988 and counts['issued']==20
    assert (len(real),len(set(c.day for c in real)))==(14,5)
    assert counts['missing two targets']==5 and counts['blocked targets']==1
    less = [c for c in real if c.day!='2015-04-01']
    tight,_ = p.collect(recs,bouts,p.D('.10'))
    iso,_ = p.collect(recs,bouts,alone=True)
    assert (len(less),len(tight),len(iso))==(7,13,1)
    for cases,want in [(real,[18.8484,19.0538,19.4685,19.4776]),
                       (less,[4.2026,4.1963,4.1827,4.1823]),
                       (tight,[17.7487,18.0223,18.5825,18.5969])]:
        _,score = p.evaluate(cases)
        assert np.max(np.abs(np.array(score)-want))<.00005
        print('parent',len(cases),fmt(score))
    print('issued 20 of 988, missing 5 blocked 1, isolated 1')
    return p,real,less,tight


def weights(cases):
    ct = Counter(c.day for c in cases)
    return np.array([1/(len(ct)*ct[c.day]) for c in cases])


def fit(train,test):
    w = weights(train)
    x = np.array([c.features+(c.cue,) for c in train+test],float)
    n = len(train)
    center = w@x[:n]
    sd = np.sqrt(w@((x[:n]-center)**2))
    keep = x[:n].min(axis=0)!=x[:n].max(axis=0)
    x = np.divide(x-center,sd,where=keep,out=np.zeros_like(x))
    h = np.column_stack([np.ones(len(x)),x[:,:-1]])
    y = np.array([c.result for c in train])
    penalty = np.diag([0.]+[.1]*(h.shape[1]-1))
    a = np.vstack((np.sqrt(w[:,None])*h[:n],penalty))
    b = np.vstack((np.sqrt(w[:,None])*y,np.zeros((h.shape[1],2))))
    beta = np.linalg.lstsq(a,b,rcond=None)[0]
    z = x[:,-1]
    yerr = y-h[:n]@beta
    slope = []
    predictions = [h[n:]@beta]
    for v in V:
        design = z[:n,None]*v
        d = np.sqrt(w[:,None])*design
        r = np.sqrt(w[:,None])*yerr
        k = min(0.,float(np.linalg.lstsq(d.reshape(-1,1),r.ravel(),rcond=None)[0][0]))
        slope.append(k)
        predictions.append(predictions[0]+k*z[n:,None]*v)
    predictions.append(np.tile(w@y,(len(test),1)))
    return np.stack(predictions,axis=1),np.array(slope),z[n:]


def held(p,cases):
    raw = np.zeros((len(cases),5,2))
    z = np.zeros(len(cases))
    yy = np.array([c.result for c in cases])
    ref,_ = p.evaluate(cases)
    for day in sorted(ref):
        train = [c for c in cases if c.day!=day]
        test = [c for c in cases if c.day==day]
        take = [j for j,c in enumerate(cases) if c.day==day]
        out,k,std = fit(train,test)
        count,loss,slopes = ref[day]
        assert count==len(take) and np.max(np.abs(k-slopes))<1e-8
        assert np.max(np.abs(((out[:,:4,:]-yy[take,None,:])**2).mean(axis=(0,2))-loss))<1e-8
        raw[take] = out
        z[take] = std
    return raw,yy,z


def polygon(g):
    return np.array([[g,g+.015],[8.,8.015],[8.,16.],[g,16.]])


def outside(f,g):
    a,b = f[...,0],f[...,1]
    return np.stack([a<g-1e-12,a>8+1e-12,b<a+.015-1e-12,b>16+1e-12],axis=-1)


def project(x,g):
    if not outside(x,g).any():
        return x.copy()
    poly = polygon(g)
    e = np.roll(poly,-1,axis=0)-poly
    t = ((x-poly)*e).sum(axis=1)/(e*e).sum(axis=1)
    path = poly+np.clip(t,0,1)[:,None]*e
    v = path[np.argmin(((x-path)**2).sum(axis=1))]
    assert not outside(v,g).any() and max((poly-v)@(x-v))<1e-10
    return v


def fmt(seq):
    return ' '.join('%.9f'%v for v in seq)


def audit(p,cases,g):
    raw,y,z = held(p,cases)
    w = weights(cases)
    out = outside(raw,g)
    assert not outside(y,g).any() and not out[:,-1].any()
    flat = [project(x,g) for r in raw for x in r]
    fit = np.array(flat).reshape(raw.shape)
    a,b = [((x-y[:,None,:])**2).mean(axis=2) for x in (raw,fit)]
    shift = ((raw-fit)**2).mean(axis=2)
    assert np.max(b+shift-a)<1e-9
    before,after = w@a,w@b
    ret = Counter(i for c in cases for i in c.key[-2:])
    anch = {c.key[1] for c in cases}
    past = {c.key[0] for c in cases}
    print('panel',len(cases),'guard',g,'outcome slots unique repeated as-anchor as-past',
          sum(ret.values()),len(ret),sum(t>1 for t in ret.values()),len(set(ret)&anch),len(set(ret)&past))
    print('infeasible rows, first early/late order second late, weighted squared move and reduction')
    for k,name in enumerate(NAMES):
        print(name,int(out[:,k].any(axis=1).sum()),*out[:,k].sum(axis=0),
              fmt([w@shift[:,k],before[k]-after[k]]))
    print('raw',fmt(before),'feasible',fmt(after))
    print('winner within four',NAMES[np.argmin(before[:4])],NAMES[np.argmin(after[:4])],
          'best incl mean',NAMES[np.argmin(after)])
    print('feasible history minus cue gains',fmt(after[0]-after[1:4]))
    for day in sorted({c.day for c in cases}):
        take = [c.day==day for c in cases]
        print(day,'feasible',fmt(b[take].mean(axis=0)))
    return after[1:4]<=.98*min(after[0],after[4])


def main(*args):
    p,real,less,tight = load(*args)
    main_pass = audit(p,real,.04)
    omit_pass = audit(p,less,.04)
    audit(p,tight,.10)
    print('beats both by 2 percent on original and omitted',*(main_pass&omit_pass))
    print('per-date coefficients and losses agree, projection and distances checked')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
