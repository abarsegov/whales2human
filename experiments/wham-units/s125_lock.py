"""S125. Two disjoint calibration halves. Predictions depend on training signs only."""
from pathlib import Path
import io,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,output,digest,index,encode
from s124_score import sources as previous

PRIOR='c7cb765d813d736361be4242f65587b02b7e9de9d6815396a58c1994d0d4da7e'
CODE=['s125-plan.md','s125_lock.py','s125_score.py','s125_examples.py']
RULES='KHLTRUD'
SIZES=dict(K=1,H=4,L=4,T=4,R=4,U=4,D=3)
ARR=['s125-call.npy','s125-bin.npy','s125-prob.npy']


def pins():
    assert digest('s124-ledger.json')==PRIOR
    base=read('s124-ledger.json')
    for n,h in {**base['code'],**base['outputs']}.items():
        assert digest(n)==h,n
    assert previous()==dict(prior=base['prior'],code=base['code'])
    assert read('s124-gates.json')['archive_rejected']
    return dict(prior=PRIOR,code={n:digest(n) for n in CODE})


def boundaries(v):
    assert len(v)>0 and v.ndim==1
    return np.sort(v)[(np.arange(1,4)*len(v)+3)//4-1]


def vote(x):
    return (np.min(x,axis=0)>0).astype(int)-(np.max(x,axis=0)<0).astype(int)


def grouped(x,ids):
    # S99 index order is draw, law, placement, rendering.
    return x[ids[:,:4]].transpose(2,0,1,3,4).astype(np.int64)


def features():
    ids=index(99)
    assert np.array_equal(ids.ravel(),np.ravel(read('s99-truth.json')['index']))
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        assert p['keep99'][ids[:,:4]].all() and not p['keep99'][ids[:,4]].any()
        assert (p['counts99'][ids[:,:4]]==30).all()
    def extract(x):
        return grouped(x,ids)
    x=np.load(ROOT/'s122-ranks.npy',allow_pickle=False)
    old=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    h=np.concatenate([extract(x[j])*scale for j,scale in [(1,11521),(2,23041),(3,23041)]])
    u=extract(old[3,0])
    m=np.min(abs(h),axis=0)
    assert m.shape==(24,4,2,30) and np.max(abs(h))<23041*11521
    return dict(vote=vote(h),four=vote(u),H=m,L=extract(x[0]).sum(0),T=extract(old[4,0]).sum(0),
                R=np.roll(m,15,axis=-1),U=np.min(abs(u),axis=0))


def labels():
    data=read('s99-truth.json')['settings']
    v=np.array([[r['delays'] for r in d] for d in data])
    assert v.shape==(24,2,4,30) and np.isfinite(v).all() and np.all(v!=0)
    return np.sign(v.transpose(0,2,1,3)).astype(int)


def halves(split):
    assert split in [0,1]
    i=np.arange(12)
    return i+split*12,i+(1-split)*12


def orient(x,y):
    return 1 if np.sum(x*y)>=0 else -1


def fit(z,truth,split):
    train,test=halves(split)
    def subset(x):
        return x[train,3][keep]
    keep=z['vote'][train,3]!=0
    assert keep.any()
    actual=subset(truth)
    h=orient(subset(z['vote']),actual)
    u=orient(subset(z['four']),actual)
    signed=h*z['vote']
    error=(subset(signed)!=actual).astype(int)
    table=dict(train=train.tolist(),test=test.tolist(),h=h,u=u,answered=len(error),errors=int(error.sum()),
               rules={})
    cells=[]
    forecasts=[]
    for a in RULES:
        cuts=[]
        if a=='K':
            group=np.zeros_like(signed)
        elif a=='D':
            group=1-signed*u*z['four']
        else:
            cuts=boundaries(subset(z[a])).tolist()
            group=np.searchsorted(cuts,z[a],side='left')
        ix=subset(group)
        n=np.bincount(ix,minlength=SIZES[a])
        k=np.bincount(ix,weights=error,minlength=SIZES[a]).astype(int)
        rate=(k+.5)/(n+1)
        assert k.sum()==error.sum() and n.sum()==len(error) and len(n)==SIZES[a]
        table['rules'][a]=dict(cuts=cuts,n=n.tolist(),wrong=k.tolist(),p=rate.tolist())
        cells.append(np.where(signed[test]!=0,group[test],-1))
        forecasts.append(np.where(signed[test]!=0,rate[group[test]],-1.))
    return table,signed[test],np.stack(cells,axis=1),np.stack(forecasts,axis=1)


def array(x):
    f=io.BytesIO()
    np.save(f,x,allow_pickle=False)
    return f.getvalue()


def main(check):
    tic=time.process_time()
    log=pins()
    z=features()
    y=labels()
    first=fit(z,y,0)
    last=fit(z,y,1)
    log['splits']=[first[0],last[0]]
    for i,name in enumerate(ARR,1):
        output(name,array(np.concatenate([last[i],first[i]])),check)
    log['files']={n:digest(n) for n in ARR}
    output('s125-lock.json',encode(log),check)
    print('PASS S125 locked predictions',digest('s125-lock.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
