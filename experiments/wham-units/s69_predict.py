"""S69. Frozen blind searches on anonymous pairs."""
import sys,time,json
from functools import lru_cache
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s69_source import sha,code,ARMS,DEN,MODES
from s61_predict import vectors,part,axis,decide,center

BANK=ROOT/'s69-bank.npz'
SEAL=ROOT/'s69-seal.json'
PRED=ROOT/'s69-predictions.json'
LOCK=ROOT/'s69-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(1920,459)
    for k in ('times','H','D','native','B','J','K','U'):
        p=data[k+'_ptr']
        assert p.shape==(1921,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['pairs'].shape==(960,2)
    assert np.array_equal(np.sort(data['pairs'].ravel()),np.arange(1920))
    return data


def matrices(data,i):
    arms=vectors(data,i)
    t=arms['B'][0]
    for a in ('J','K','U'):
        arms[a]=(t,part(data,a,i).reshape(len(t),len(t)))
    return arms


def unit(x):
    n=np.linalg.norm(x)
    return x/n if n>1e-10 else None


def combine(tracks):
    t=tracks[0][0]
    if any(len(u)!=len(t) or np.any(abs(u-t)>1120*DEN) for u,g in tracks[1:]):
        return 0,None
    if len(t)<10:
        return 1,None
    g=[unit(center(x)) for _,x in tracks]
    if any(x is None for x in g):
        return 1,None
    return 1,unit(sum(g)/len(g))


def project(g,mode):
    if g is None:
        return None,0
    e,v=np.linalg.eigh(g)
    r=min(1 if mode=='Line' else 4,len(g)//6,int(sum(e>1.e-8)))
    if r==0 or e[-r]-e[-r-1]<=1.e-8:
        return None,0
    return v[:,-r:]@v[:,-r:].T,r


def search(p):
    n=len(p)
    assert p.shape==(n,n) and n>=10
    low=(n+3)//4
    ks=np.arange(low,n-low+1)
    size=np.sqrt(ks*(n-ks)/n)
    direction=p
    best=-np.inf
    last=None
    for step in range(1,13):
        order=np.argsort(-direction,axis=0,kind='stable')
        values=np.take_along_axis(direction,order,axis=0)
        sums=values.cumsum(axis=0)
        obj=(sums[ks-1]-(ks/n)[:,None]*sums[-1])/size[:,None]
        top=np.argmax(np.round(obj,10),axis=0)
        cut=ks[top]
        membership=np.empty_like(p,dtype=bool)
        np.put_along_axis(membership,order,np.arange(n)[:,None]<cut,axis=0)
        if last is not None and np.array_equal(membership,last):
            break
        last=membership
        q=(membership-cut/n)/size[top]
        direction=p@q
        score=np.sum(q*direction,axis=0)
        rounded=np.round(score,10)
        j=int(np.argmax(rounded))
        if rounded[j]>best:
            best=rounded[j]
            chosen=(np.where(membership[:,j],1,-1).tolist(),float(score[j]),step,j)
    return chosen


@lru_cache(maxsize=None)
def reference(n,r):
    engine=np.random.default_rng([26122768,25,n,r])
    scores=[]
    for _ in range(199):
        a=engine.standard_normal((n,r))
        v=np.linalg.qr(a-a.mean(axis=0),mode='reduced')[0]
        scores.append(search(v@v.T)[1])
    return np.asarray(scores)


def infer(pair,a,m,ready,g,n,refs):
    result=dict(base=pair[0],rows=pair,arm=a,mode=m,ready=ready,valid=int(g is not None),
                call=0,labels=[],rank=0,step=0,anchor=-1,score=-1.,reach=-1)
    if m=='Axis':
        x=np.zeros(n) if g is None else axis(g)
        call,labels=decide(x)
        result.update(call=call,labels=labels,axis=x.tolist())
    else:
        p,r=project(g,m)
        if p is not None:
            key=f'{n}-{r}'
            scores=reference(n,r)
            if key not in refs:
                refs[key]=scores.tolist()
            labels,score,step,j=search(p)
            reach=int(sum(np.round(scores,10)>=np.round(score,10)))
            result.update(call=int(reach<=9),labels=labels,rank=r,step=step,anchor=j,score=score,reach=reach)
    return result


def main(check):
    start=time.process_time()
    data=load()
    predictions=[]
    refs={}
    for pair in data['pairs'].tolist():
        views=[matrices(data,i) for i in pair]
        for a in ARMS:
            tracks=[v[a] for v in views]
            ready,g=combine(tracks)
            predictions.extend(infer(pair,a,m,ready,g,len(tracks[0][0]),refs) for m in MODES)
    assert len(predictions)==20160
    if check:
        assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
        saved=json.loads(PRED.read_text())
        previous=saved['rows']
        assert set(saved['references'])==set(refs)
        for k in refs:
            np.testing.assert_allclose(refs[k],saved['references'][k],rtol=0,atol=1e-9)
        assert len(predictions)==len(previous)
        for p,q in zip(predictions,previous):
            if p['mode']=='Axis':
                np.testing.assert_allclose(p.pop('axis'),q.pop('axis'),rtol=1e-7,atol=1e-9)
            assert abs(p.pop('score')-q.pop('score'))<1.e-8
            assert p==q
    else:
        with PRED.open('x') as f:
            json.dump(dict(rows=predictions,references=refs),f,separators=(',',':'),allow_nan=False)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PRED)),f,indent=2)
    print('PASS 20160 anonymous decisions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
