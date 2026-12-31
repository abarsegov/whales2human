"""S120 independent simulation and exact integer verification."""
from pathlib import Path
from math import comb
import sys,time
import numpy as np
from scipy.special import expit,betainc
from scipy.optimize import brentq
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s119_verify as ref
import s112_verify as old

M=1024
B=2**48
MASK=2**49-1


def integer_tail(v,strict=False):
    # Polynomial in base 2^49. Even all 2^48 assignments cannot cause a carry.
    a=[int(z) for z in v]
    end=sum(-z for z in a if z<0)-int(strict)
    if end<0:
        return 0
    retain=(1<<(49*(end+1)))-1
    number=1
    for z in a:
        number=(number+(number<<(49*abs(z))))&retain
    # At x=1 modulo 2^49-1, the polynomial gives the exact count.
    return number%MASK


def orient(x):
    return np.select([x < -1.e-9,x > 1.e-9],[-1,1],default=0)


def weighted(d):
    h=32*(expit(abs(d))-.5)
    return np.where(d<0,-1,1)*np.floor(h+.5).astype(np.int64)


def direct_sign(v):
    wins=int((v>0).sum())
    n=int((v!=0).sum())
    return sum(comb(n,j) for j in range(wins,n+1))<<(48-n)


def truth(i):
    def u(k):
        raw=np.random.PCG64((261231120,i,k)).random_raw(1440)
        return ((raw>>11)*2.**-53).reshape(48,30)
    m=u(0)
    prob=.5+.4*ref.fun(m[:,1:])*ref.fun(m[:,:-1])
    paths=[]
    for j,r in enumerate([.9,prob,.5],1):
        v=u(j)
        s=np.zeros_like(v)
        s[:,0]=np.where(v[:,0]<.5,-1.,1.)
        flip=v[:,1:]<r
        for k in range(29):
            s[:,k+1]=np.where(flip[:,k],-s[:,k],s[:,k])
        paths.append(m*s)
    for z in paths:
        assert np.array_equal(abs(z),m)
    # Conditional coin likelihoods from adjacent signs, common magnitudes cancel.
    ratios=[]
    for x in paths:
        switch=x[:,1:]*x[:,:-1]<0
        g=np.log(np.where(switch,.9,.1))
        h=np.log(np.where(switch,prob,1-prob))
        ratios.append(np.stack([(g-h).sum(1),(g-np.log(.5)).sum(1)]))
    ideal=np.stack([ratios[0][0]-ratios[1][0],ratios[0][1]-ratios[2][1]])
    swaps=np.where(np.stack([u(4)[:,0],u(5)[:,0]])>=.5,1,-1)
    return paths,ideal,swaps


def recount(d,swaps):
    c=[]
    for v in d:
        for z in v:
            w=int((z>1.e-9).sum())
            c.append(sum(comb(48,j) for j in range(w,49)))
        c.extend(direct_sign(orient(z)) for z in v)
        c.extend(integer_tail(weighted(z)) for z in v)
    for z,sign in zip(d[1],swaps):
        c.append(integer_tail(weighted(z)*sign))
    x=d[0,0]
    c.append(integer_tail(np.floor(64*x-6.4e-7)))
    c.append(integer_tail(np.ceil(64*x+6.4e-7),True))
    return c


def verify_trials(diffs,values):
    assert diffs.shape==(1024,2,2,48) and np.isfinite(diffs).all()
    assert values.shape==(1024,16) and values.dtype==np.int64
    for i,z in enumerate(diffs):
        paths,e,swaps=truth(i)
        ref.check(e,z[0])
        d=z.copy()
        d[0]=e
        if i<4:
            a,b,c=map(lambda t:ref.alternative(t,16),paths)
            d[1]=np.stack([a[:,0]-b[:,0],a[:,1]-c[:,1]])
            ref.check(d[1],z[1])
        assert np.array_equal(recount(d,swaps),values[i]),i
        assert 0<=values[i,15]<=values[i,14]<=B


def bounds(ct):
    def beta_inv(a,b,prob):
        return brentq(lambda x:betainc(a,b,x)-prob,0,1,xtol=1e-15)
    l=beta_inv(ct,M-ct+1,.00025) if ct else 0.
    h=beta_inv(ct+1,M-ct,.99975) if ct<M else 1.
    return l,h


def summary(values):
    out=iter(old.get('s120-power.csv'))
    ok=values*40<=B
    def rate(a,t,p,x):
        k=int(np.count_nonzero(x))
        l,h=bounds(k)
        old.verify(next(out),axis=a,method=t,pair=p,success=k,trials=M,low=l,rate=k/M,high=h)
        return bool(l>=.80)
    for j,(a,t) in enumerate([(a,t) for a in 'EA' for t in 'WFQ']):
        u,v=ok[:,j*2:j*2+2].T
        rate(a,t,'GS',u)
        rate(a,t,'GI',v)
        enough=rate(a,t,'joint',u&v)
    rate('E','definite','GS',ok[:,14])
    rate('E','possible','GS',ok[:,15])
    assert next(out,None) is None
    gain,loss=np.bincount(1+ok[:,8].astype(int)-ok[:,10].astype(int),minlength=3)[[0,2]].tolist()
    p=sum(comb(gain+loss,k) for k in range(gain,gain+loss+1))/2**(gain+loss)
    status=old.read('s120-gates.json')
    null=status.pop('null')
    assert set(null)=={'GS','GI'}
    controls=True
    for j,pair in enumerate(('GS','GI')):
        k=int(ok[:,12+j].sum())
        prob=betainc(k,1025-k,1/40) if k else 1.
        assert null[pair]['rejections']==k and abs(prob-null[pair]['p'])<1e-8
        controls=controls and bool(prob>.005)
    assert abs(status.pop('p')-p)<1.e-8
    assert status==dict(controls=controls,adequate=enough,gains=gain,losses=loss,
                        improvement=controls and p<=.025,unit_claim=False,release=False)


def archival():
    rows=iter(old.get('s120-pilot.csv'))
    raw=np.load(P/'s119-archive.npy',allow_pickle=False)
    assert raw.shape==(7,48,4,2,2,2)
    def combine(d):
        ans=np.zeros(48)
        for i,v in enumerate(d.reshape(48,-1)):
            if all(k>0 for k in v) or all(k<0 for k in v):
                ans[i]=min(v,key=abs)
        return ans
    for name,x in zip('HBDUTYM',raw):
        for j,c in enumerate([2,3]):
            delta=x[:,0,:,:,j]-x[:,c,:,:,j]
            d=combine(delta)
            f=orient(d)
            w=weighted(d)
            nf=direct_sign(f)
            nq=integer_tail(w)
            old.verify(next(rows),arm=name,pair=['GS','GI'][j],
                       positive=int(np.count_nonzero(f==1)),negative=int(np.count_nonzero(f==-1)),
                       zero=int(np.count_nonzero(f==0)),weighted_pairs=int(np.count_nonzero(w)),
                       qplus=int(sum(w[w>=0])),qminus=int(sum(-w[w<=0])),
                       f_count=nf,q_count=nq,f_p=nf/B,q_p=nq/B,
                       rule16=integer_tail(weighted(combine(delta[:,:,0]))),
                       rule32=integer_tail(weighted(combine(delta[:,:,1]))))
    assert next(rows,None) is None


def main():
    start=time.process_time()
    current=old.read('s120-ledger.json')
    prior=old.read('s119-ledger.json')
    assert current['prior']==old.sha('s119-ledger.json') and prior['lock']==old.sha('s119-lock.json')
    assert len(current['code'])==4 and len(current['outputs'])==5
    for n,h in {**current['code'],**current['outputs'],**old.read('s119-lock.json')['code']}.items():
        assert old.sha(n)==h,n
    for n in ['s119-gates.json','s119-archive.npy']:
        assert old.sha(n)==prior['outputs'][n]
    g=old.read('s119-gates.json')
    assert not g['checks'] and not g['followup'] and not g['simulation']['adequate']
    assert not g['pilot']['controls'] and not g['pilot']['stable']
    d=np.load(P/'s120-diffs.npy',allow_pickle=False)
    counts=np.load(P/'s120-counts.npy',allow_pickle=False)
    verify_trials(d,counts)
    summary(counts)
    archival()
    elapsed=time.process_time()-start
    assert old.MAXERR<=1e-8 and ref.ERR<=1e-8 and elapsed<950
    print('PASS S120 independent',counts.size,'counts, all physical scores, first four affine trials, powers and archive.',
          'Scores',ref.ERR,'tables',old.MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
