"""Independent map audit from the archived S96 discovery vectors. No S97 labels."""
import sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s96_verify import sha,hashes,doc,solve,matrix,length
from s97_common import models,load


def prepare(arr):
    mu=arr.sum(1)/arr.shape[1]
    f=np.sqrt(np.sum((arr-mu[:,None])**2,(1,2)))
    v=sum(length(x) for x in arr)
    m=v.sum(0)/len(v)
    scale=np.sqrt(((v-m)**2).sum())
    def transform(data):
        z=sum((a-b)/c for a,b,c in zip(data,mu,f))
        return (z-m)/scale
    return transform


def check(x,q,side=None):
    transform=prepare(x)
    z=transform(x)
    if side is None:
        direction=np.linalg.svd(z,full_matrices=False)[2][0]
        pattern=[-1.,1.,1.,-1.] if x.shape[-1]==4 else [1.]
        if sum(a*b for a,b in zip(direction,pattern))<0:
            direction=-direction
        v=sorted(z@direction)
        j=max(range(1,30),key=lambda i:v[i]-v[i-1])
        assert min(30-j,j)>=6
        span=v[-1]-v[0]
        assert (v[j]-v[j-1])>=.4*span
        assert abs(q[1]-(v[j]-v[j-1])/span/2)<1e-10
        mid=(v[j]+v[j-1])/2
        def score(t):
            return (transform(t)@direction-mid)/span
        gradient=direction/span
    else:
        left,right=[z[side==flag].sum(0)/sum(side==flag) for flag in [False,True]]
        scale=sum((left-right)**2)
        assert q[1]==0
        def score(t):
            vals=transform(t)
            return (((vals-left)**2).sum(1)-((vals-right)**2).sum(1))/scale
        gradient=2*(right-left)/scale
    f=np.sqrt(((x-x.mean(1,keepdims=True))**2).sum((1,2)))
    ref=sum(length(a) for a in x)
    norm=np.sqrt(np.sum((ref-ref.mean(0))**2))
    coef=np.concatenate([gradient/(b*norm) for b in f])
    assert np.allclose(q[2:],coef,rtol=1.e-9,atol=1.e-9)
    data=np.concatenate((x,x[:,::-1]*.95,np.zeros_like(x[:,:1])),axis=1)
    observed=np.concatenate(list(data),axis=1)@q[2:]+q[0]
    err=float(np.max(abs(score(data)-observed)))
    assert err<1e-7
    return score(x)>0,err


def main():
    start=time.process_time()
    hashes()
    rec=load('s97-fit.json')
    assert sha('s96-ledger.json')==rec['source_ledger']=='64017948be56da538bc4662ab3fe390d9d0ffaf13aff4dda62c934cb12f1cd06'
    assert all(rec[n]==sha('s96-'+n+ext) for n,ext in zip(['events','truth','blind'],['.npz','.json','.json']))
    m=models()
    old=doc('truth')
    idx=np.asarray(old['index'])
    assert np.array_equal(idx.ravel(),np.random.default_rng([26123196,24,91]).permutation(384))
    saved=doc('blind')
    errors=[]
    with np.load(ROOT/'s96-events.npz',allow_pickle=False) as bank:
        for d,c in np.ndindex(24,2):
            def pair(j,a):
                return np.stack([bank[str(i)+'_'+a] for i in idx[d,c,:,j]])
            x=[pair(j,'U') for j in (0,1)]
            y=[np.asarray(old['settings'][d][j]['delays'][c])[None,:,None] for j in (0,1)]
            result=solve([matrix(pair(j,'ac'),x[j],0) for j in (0,1)])
            assert result==saved[72*d+18*c+12]
            assert solve([length(z[0]) for z in y])['call']==result['call']==m['active'][d,c]
            if not result['call']:
                assert not np.any(m['U'][d,c]) and not np.any(m['L'][d,c])
                continue
            for j in (0,1):
                bits,err=check(x[j],m['U'][d,c,j])
                errors.extend([err,check(y[j],m['L'][d,c,j])[1]])
                if c:
                    continue
                for a in 'HDJKTX':
                    lbl=bits
                    if a=='X':
                        lbl=bits[np.random.default_rng([26123197,d,7000+j]).permutation(30)]
                    errors.append(check(pair(j,'H' if a=='X' else a),m[a][d,j],lbl)[1])
    assert len(errors)==420 and m['active'].sum(0).tolist()==[24,9]
    print('PASS S97 training 48 decisions, 420 maps, max score error',max(errors),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
