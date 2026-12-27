"""S63. Anonymous gap decisions and reproducibility of within-group geometry."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_source import sha,code,ARMS,DEN
from s61_predict import vectors,infer

BANK=ROOT/'s63-bank.npz'
SEAL=ROOT/'s63-seal.json'
PRED=ROOT/'s63-predictions.json'
LOCK=ROOT/'s63-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(768,459)
    for k in ('times','H','D','native','B'):
        p=data[k+'_ptr']
        assert p.shape==(769,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['groups'].shape==(192,4)
    assert np.array_equal(np.sort(data['groups'].ravel()),np.arange(768))
    return data


def entries(g,labels):
    out=[]
    for s in (-1,1):
        ii=np.flatnonzero(np.asarray(labels)==s)
        n=len(ii)
        if n<4:
            return None
        a=g[np.ix_(ii,ii)].copy()
        np.fill_diagonal(a,0.)
        t=a.sum(axis=1)
        a-=(t[:,None]+t[None,:]-t.sum()/(n-1))/(n-2)
        np.fill_diagonal(a,0.)
        out.append(a.ravel())
    return np.concatenate(out)


def cosine(g,h,labels):
    u=entries(g,labels)
    v=entries(h,labels)
    if u is None or v is None:
        return None
    a,b=np.linalg.norm(u),np.linalg.norm(v)
    if min(a,b)<=1e-10:
        return None
    return float(np.dot(u,v)/(a*b))


def compare(rows,grams):
    ready=all(p['call'] for p in rows) and len({len(p['times']) for p in rows})==1
    if ready:
        ready=bool(np.all(np.ptp([p['times'] for p in rows],axis=0)<=1120*DEN))
    values=[]
    if ready:
        for i,j in ((0,3),(1,2)):
            for k in (i,j):
                values.append(cosine(grams[i],grams[j],rows[k]['labels']))
    veto=int(ready and all(x is not None and x>=.25 for x in values))
    for p in rows:
        p.update(ready=int(ready),cos=values,veto=veto,kept=p['call']*(1-veto))


def main(check):
    start=time.process_time()
    data=load()
    predictions=[]
    for group in data['groups'].tolist():
        tracks=[vectors(data,i) for i in group]
        for a in ARMS:
            rows=[infer(i,a,*v[a]) for i,v in zip(group,tracks)]
            compare(rows,[v[a][1] for v in tracks])
            predictions.extend(rows)
    assert len(predictions)==3072
    if check:
        assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
        previous=json.loads(PRED.read_text())
        assert len(predictions)==len(previous)
        for p,q in zip(predictions,previous):
            np.testing.assert_allclose(p.pop('axis'),q.pop('axis'),rtol=1e-7,atol=1e-9)
            np.testing.assert_allclose([x if x is not None else -2 for x in p.pop('cos')],
                                       [x if x is not None else -2 for x in q.pop('cos')],atol=1e-8)
            assert p==q
    else:
        with PRED.open('x') as f:
            json.dump(predictions,f,separators=(',',':'),allow_nan=False)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PRED)),f,indent=2)
    print('PASS 3072 anonymous decisions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
