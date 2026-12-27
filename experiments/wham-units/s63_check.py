"""S63. Check U-centering by regression, and margins by a separate projection."""
import numpy as np
from s63_gram_check import components


def orthogonal(g,labels):
    pieces=[]
    for side in (-1,1):
        ii=np.flatnonzero(np.array(labels)==side)
        n=len(ii)
        if n<4:
            return
        i,j=np.triu_indices(n,1)
        x=np.eye(n)[i]+np.eye(n)[j]
        w=g[ii[i],ii[j]]
        beta=np.linalg.lstsq(x,w,rcond=None)[0]
        pieces.append(w-x@beta)
    return np.concatenate(pieces)


def cos_check(g,h,labels):
    l=orthogonal(g,labels)
    r=orthogonal(h,labels)
    if l is None or r is None or 2*min(l@l,r@r)<=1e-20:
        return None
    return float((l@r)/np.sqrt((l@l)*(r@r)))


def paired(rows,grams):
    ready=all(p['call'] for p in rows) and all(len(p['times'])==len(rows[0]['times']) for p in rows)
    if ready:
        ready=all(max(col)-min(col)<=1120*88200 for col in zip(*(p['times'] for p in rows)))
    cos=[]
    if ready:
        for i in (0,3,1,2):
            cos.append(cos_check(grams[i],grams[3-i],rows[i]['labels']))
    veto=len(cos)==4 and all(t is not None and t>=.25 for t in cos)
    for p in rows:
        assert len(p['cos'])==len(cos)
        for x,y in zip(cos,p['cos']):
            if x is None or y is None:
                assert x==y
            else:
                assert abs(x-y)<1e-8
        assert (p['ready'],p['veto'],p['kept'])==(ready,veto,p['call'] and not veto)


def candidate(d,pair,x,y):
    engine=np.random.Generator(np.random.PCG64([26122763,d,30+pair]))
    groups=[np.flatnonzero(x<0),np.flatnonzero(x>0)]
    m=np.eye(30)
    for k in groups:
        m[np.ix_(k,k)]-=1/len(k)
    target=np.column_stack((m@x,m@y))
    target/=np.linalg.norm(target,axis=0)
    shuffled=np.tile(target,(200,1,1))
    for t in range(1,200):
        for k in groups:
            shuffled[t,k]=target[engine.permutation(k)]
    return m,shuffled


def margins(g,axis,side,x,y,m,z):
    c=m@g@m
    f=np.linalg.norm(c)
    b=m@np.outer(axis,axis)@m
    ans=np.zeros((200,3))
    if f>1e-10:
        for i,k in enumerate((c,b,c-b)):
            norms=np.einsum('aik,ij,ajk->ak',z,k,z,optimize=True)
            ans[:,i]=(norms[:,side]-norms[:,1-side])/f
    alt=components(g,axis,*((y,x) if side else (x,y)))
    assert np.max(abs(ans[0]-alt))<1e-8
    assert np.max(abs(ans[:,0]-ans[:,1]-ans[:,2]))<1e-8
    return ans
