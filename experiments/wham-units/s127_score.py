"""S127 order comparison after sealing all held observation-based scores."""
from pathlib import Path
from math import comb
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,output,tab,encode
from s119_core import f
from s127_lock import pins,physical,classes,basis,forward,FILES,METHODS

ALL=METHODS+'QE'


def integer(d):
    return (np.sign(d)*np.floor(abs(d)*1e8+.5)).astype(np.int64)


def swaps(v):
    assert v.ndim==1 and len(v)<=24 and v.dtype.kind=='i'
    assert sum(abs(int(x)) for x in v)<2**61
    def signed(x):
        a=np.zeros(1,dtype=np.int64)
        for b in x:
            a=np.r_[a+b,a-b]
        return a
    a,b=np.split(v,[len(v)//2])
    left=signed(a)
    right=np.sort(signed(b))
    return int((len(right)-np.searchsorted(right,v.sum()-left,side='left')).sum())


def locality(codes,x):
    rows=[]
    for name,z in [('J',codes[1]),('U',codes[3]%3)]:
        v=z[:,3].astype(int)-1
        truth=np.sign(x[:,3])
        for parity in range(2):
            for shift in [-1,1]:
                i=np.array([j for j in range(parity,30,2) if 0<=j+shift<30])
                val=v[...,i]*truth[...,i+shift]
                n=int(np.count_nonzero(val))
                yes=int((val>0).sum())
                k=max(yes,n-yes)
                num=min(1<<n,2*sum(comb(n,r) for r in range(k,n+1)))
                rows.append(dict(channel=name,anchor=parity,step=shift,total=val.size,used=n,
                                 same=yes,opposite=n-yes,p=num/(1<<n),reject=int(800*num<=1<<n)))
    return rows


def reference(x):
    exact=np.stack([np.sign(x),np.ones_like(x),f(x),f(x)**2],axis=-1)
    bins=basis()[1][classes(x)]
    return forward(np.stack([bins,exact]))


def differences(scores):
    # Methods, draws, laws G C S I, rendering, log ratio G/I or S/I.
    a=scores.sum(-2)
    r=a[...,0]-a[...,1]
    return np.stack([r[:,:,0]-r[:,:,2],a[:,:,0,0]-a[:,:,3,0]],axis=1)


def assessment(d):
    v=integer(d)
    count=swaps(v)
    n=len(v)
    assert n in [12,24]
    return dict(n=n,total=d.sum(),wins=int((d>0).sum()),losses=int((d<0).sum()),
                rounded_sum=int(v.sum()),tail=count,p=count/(1<<n),
                loss=np.logaddexp(0.,-d).mean(),passed=int(v.sum()>0 and 40*count<=1<<n))


def summarize(dif,checks):
    rows=[]
    draws=[]
    outcomes={}
    for name,(gs,gi) in zip(ALL,dif):
        one=assessment(gs)
        g0=float(gs[12:].sum())
        g1=float(gs[:12].sum())
        one['passed']=int(one['passed'] and g0>0 and g1>0)
        r0=assessment(gi[12:])
        r1=assessment(gi[:12])
        for tag,q in zip(['GS','GI0','GI1'],[one,r0,r1]):
            rows.append(dict(method=name,test=tag,gs0=g0 if tag=='GS' else None,
                             gs1=g1 if tag=='GS' else None,**q))
        outcomes[name]=[bool(q['passed']) for q in [one,r0,r1]]
        for i,(a,b) in enumerate(zip(gs,gi)):
            draws.append(dict(method=name,draw=i,split=int(i<12),gs=a,gi=b,
                              gs_integer=int(integer(a)),gi_integer=int(integer(b))))
    local=not any(r['reject'] for r in checks)
    positives=all(outcomes['E']) and all(outcomes['U'][1:])
    negatives=not any(outcomes[m][0] or all(outcomes[m][1:]) for m in 'RT')
    gate=dict(methods=outcomes,local=local,positives=positives,negatives=negatives,
              primary=all(outcomes['J']) and local and positives and negatives,unit_claim=False)
    return rows,draws,gate


def main(check):
    tic=time.process_time()
    known=read('s127-lock.json')
    assert pins()=={k:known[k] for k in ['prior','code']}
    assert known['files']=={k:digest(k) for k in FILES}
    data=np.load(ROOT/FILES[2],allow_pickle=False)
    x=physical()
    checks=locality(np.load(ROOT/FILES[0],allow_pickle=False),x)
    scores=np.concatenate([data,reference(x)])
    assert scores.shape==(8,24,4,2,2) and np.isfinite(scores).all()
    rows,draws,gate=summarize(differences(scores),checks)
    files={'s127-local.csv':tab(checks),'s127-tests.csv':tab(rows),'s127-draws.csv':tab(draws),
           's127-gates.json':encode(gate)}
    for k,v in files.items():
        output(k,v,check)
    out=dict(lock=digest('s127-lock.json'),outputs={k:digest(k) for k in files})
    output('s127-ledger.json',encode(out),check)
    print('PASS S127 evaluation',digest('s127-ledger.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
