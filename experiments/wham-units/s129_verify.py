"""S129. Fixed quadrature and direct expansion by edge subsets."""
from pathlib import Path
from itertools import product
import json,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
TOL=1e-9


def graph(moments):
    # Each vertex is indexed by the left edge plus twice the right edge.
    n=0
    worst=0.
    for length in range(1,7):
        words=np.array(list(product(range(4),repeat=length)),dtype=int)
        n+=len(words)
        sign=np.where(words<2,-1,1)
        expected=np.prod(np.where(sign[:,:-1]==sign[:,1:],.2,1.8),axis=1)
        density=np.zeros(len(words))
        for edges in product((0,1),repeat=length-1):
            key=np.array((0,)+edges)+2*np.array(edges+(0,))
            term=np.prod(moments[words,key],axis=1)
            density+=(-4/5)**sum(edges)*term
        worst=max(worst,np.max(abs(density-expected)))
    return n,worst


def verify():
    saved=json.loads((ROOT/'s129-values.json').read_bytes())
    q,w=np.polynomial.legendre.leggauss(192)
    r=4/5
    width=2.**-12
    b=min(125,250,1000,3000,5000,2000,4000)/5000
    def kernel(z):
        return np.exp(-z*z/(1-z*z))
    base=kernel(q)
    integral=w@base
    mass=w@(base**2)
    z=(q+1)*.5
    ramp=z*(kernel(np.outer(z,z))@w)/integral
    first=width*z
    fw=w*(width/2)
    deficit=1-ramp
    U=fw@deficit
    V=fw@(first*deficit)
    L=fw@(deficit**2)
    edges=[0,width]+[j/12 for j in range(1,12,2)]+[1.]
    intervals=np.array(list(zip(edges,edges[1:])))
    length=intervals[:,1]-intervals[:,0]
    assert length.shape==(8,) and np.all(length>0)
    t=intervals[:,0,None]+length[:,None]*z
    weights=(length[:,None]*w/2).ravel()
    s=np.ones_like(t)
    s[0]=ramp
    def vector(row):
        out=np.zeros_like(t)
        out[row]=base
        return out.ravel()
    x=t.ravel()
    common=np.stack([vector(2),vector(3)],axis=1)
    dc=np.stack([vector(4),vector(5),vector(6)],axis=1)
    eq=np.vstack([weights,weights*x])
    c=np.linalg.solve(eq@common,[U,V])
    corr=common@c
    # Find the orthogonal combination by fixing the first coefficient.
    other=np.linalg.solve(eq@dc[:,1:],-eq@dc[:,0])
    shape=dc@np.r_[1.,other]
    baseline=s.ravel()+corr
    amp=np.sqrt((weights@(baseline**2)-1)/(weights@(shape**2)))
    dev=amp*shape
    g=baseline+dev
    h=baseline-dev
    assert integral>.7 and mass>.5 and max(np.max(abs(g)),np.max(abs(h)))<1.07
    assert min(np.min(g),np.min(h))>0
    local=np.stack([np.ones_like(x),h,g,h*g],axis=1)
    near=weights@local
    flip=np.array([1,-1,-1,1])
    far=np.ones(4)
    moments=np.stack([flip,flip*near,near,far])
    n,err=graph(moments)
    # Integrate over the full measurement interval, including the constant part.
    v=b+(1-b)*z
    wf=np.r_[b*weights,(1-b)*w/2]
    pos=np.r_[b*x,v]
    u=np.r_[g,np.ones_like(v)]
    y=np.r_[h,np.ones_like(v)]
    cross=wf@(u*y)
    xg=wf@(pos*u)
    xh=wf@(pos*y)
    sg=wf@u
    sh=wf@y
    signs=-r*sg*sh
    lag=r*r*sg*cross*sh
    delay=-r*xg*xh/(wf@(pos**2))
    rev=r*r*sg*sg*(wf@(u*u))-r*r
    gap=.9-(.5+.4*(w@ramp/2)*sh)
    witness=abs(1-r*(1+amp)-(1-r*(1-amp)))
    low=1-4*107**2/50000
    ref=dict(I=integral,J=mass,U=U,V=V,L=L,c1=c[0],c2=c[1],A=amp,g=near[2],h=near[1],
             gh=near[3],xg=xg,xh=xh,sign_lag1=signs,sign_lag2=lag,delay_lag1=delay,
             density_floor=low,reversible_excess=rev,switch_gap=gap,direction_gap=witness,words=n)
    assert set(saved)==set(ref)|{'max_word_error','max_identity_error'}
    assert saved['words']==n==5460 and low>0 and min(rev,gap,witness)>TOL
    tests=np.r_[eq@corr-[U,V],eq@dev,weights@(dev**2-corr**2)-L,
                near-1,other-[-2,1],xg-.5,xh-.5,lag-.64,signs+.8,delay+.6,
                wf.sum()-1,weights.sum()-1,amp*2-witness/r]
    discrepancy=max(abs(saved[k]-v) for k,v in ref.items())
    assert max(err,discrepancy,np.max(abs(tests)),saved['max_word_error'],saved['max_identity_error'])<=TOL
    print('PASS S129 independent, words',n,'error',float(err),'agreement',float(discrepancy))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)>1:
        raise ValueError('Enable assertions')
    started=time.process_time()
    with threadpool_limits(1):
        verify()
    print('CPU',round(time.process_time()-started,3))
