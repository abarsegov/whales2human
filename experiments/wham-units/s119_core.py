"""S119 invariant temporal scores. Rows are individual series in event order."""
import numpy as np
from scipy.special import roots_jacobi,roots_legendre
from scipy.integrate import quad
from functools import lru_cache

N=30
BATCH=128
EPS=1.e-9
J=quad(lambda x:x*np.tanh(40*x),0,1,epsabs=1e-14,epsrel=1e-13)[0]
A,B=np.linalg.solve([[np.log(np.cosh(40.))/40,.5],[J,1/3]],[1.,.5])
assert -1.<B<0<A<1.1 and .8*max(A,-B)**2<1.


def f(x):
    return A*np.tanh(40*x)+B*x


def block(b):
    def u(k):
        return np.random.default_rng([261231119,b,k]).random((BATCH,N))
    m=u(0)
    assert 0<m.min() and m.max()<1
    h=f(m)
    p=.5+.4*h[:,:-1]*h[:,1:]
    assert 0<p.min() and p.max()<1
    out=[]
    for k,v in enumerate((.9,p,.5,p,.5),1):
        q=np.full_like(m,.5)
        q[:,1:]=v
        out.append(m*np.cumprod(np.where(u(k)<q,-1.,1.),axis=1))
    return np.stack(out,axis=1)


def kernel(h):
    return np.prod(1-.8*h[...,:-1]*h[...,1:],axis=-1)


def exact(x):
    g=np.log(kernel(np.sign(x)))
    return np.stack([g-np.log(kernel(f(x))),g],axis=-1)


def normalize(x):
    a=x.min(1,keepdims=True)
    b=x.max(1,keepdims=True)
    assert np.isfinite(x).all() and (b>a).all()
    return (2*x-(b+a))/(b-a)


def g_mean(z):
    n=z.shape[1]
    cut=np.sort(z,axis=1)
    tail=.5*(1.+abs(cut))**(1-n)
    a,b=tail[:,:-1],tail[:,1:]
    gaps=np.where(cut[:,1:]<=0,b-a,np.where(cut[:,:-1]>=0,a-b,1-a-b))
    mass=np.column_stack((tail[:,0],gaps,tail[:,-1]))
    assert mass.min()>=-1e-14 and np.max(abs(mass.sum(1)-1))<1.e-12
    # Repeated order statistics give intervals of exactly zero mass.
    neg=z[:,None,:]<=cut[:,:,None]
    k=np.count_nonzero(neg[:,:,:-1]!=neg[:,:,1:],axis=-1)
    k=np.column_stack([np.zeros(len(z),int),k])
    return np.sum(mass*1.8**k*.2**(n-1-k),axis=1)


@lru_cache(None)
def points(n,level):
    r,a=roots_jacobi(level,1,n-2)
    y,b=roots_legendre(2*level)
    r=(r+1)/2
    weights=np.outer(a/a.sum(),b/b.sum()).ravel()
    return np.repeat(r,2*level),np.outer(1-r,y).ravel(),weights


def affine(x,level=16):
    assert x.ndim==2 and x.shape[1]==N
    z=normalize(x)
    g=np.log(g_mean(z))
    r,t,w=points(N,level)
    s=np.empty(len(x))
    for i in range(0,len(z),32):
        sub=z[i:i+32]
        pos=sub[:,None,:]*r[None,:,None]+t[None,:,None]
        s[i:i+32]=kernel(f(pos))@w
    assert np.isfinite(g).all() and (s>0).all()
    return np.column_stack((g-np.log(s),g))


def direction(x):
    return (x>EPS).astype(int)-(x<-EPS).astype(int)
