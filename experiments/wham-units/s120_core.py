"""Paired aggregation for S120. No estimation or path selection."""
from pathlib import Path
from math import comb
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s119_core import f,exact,affine,normalize,g_mean,direction

TRIALS=1024
N=48
DEN=1<<N
PAIRS=['GS','GI']
THRESH=DEN//40


def sample(i):
    def stream(k):
        return np.random.default_rng([261231120,i,k]).random((N,30))
    m=stream(0)
    assert 0<m.min() and m.max()<1
    y=f(m)
    smooth=.5+.4*y[:,:-1]*y[:,1:]
    assert smooth.min()>0 and smooth.max()<1
    paths=[]
    for k,p in enumerate([.9,smooth,.5],1):
        q=np.full_like(m,.5)
        q[:,1:]=p
        paths.append(m*np.cumprod(np.where(stream(k)<q,-1.,1.),axis=1))
    swap=np.stack([np.where(stream(k)[:,0]<.5,-1,1) for k in [4,5]])
    assert all(np.array_equal(abs(z),m) for z in paths)
    return paths,swap


def scores(x):
    g,s,i=x
    e=exact(g)
    a=affine(np.vstack([g,s]))
    gi=np.log(g_mean(normalize(i)))
    return np.array([[e[:,0]-exact(s)[:,0],e[:,1]-exact(i)[:,1]],
                     [a[:N,0]-a[N:,0],a[:N,1]-gi]])


def weight(x):
    return (np.sign(x)*np.floor(16*np.tanh(abs(x)/2)+.5)).astype(np.int64)


def count(v,strict=False):
    a=np.asarray(v)
    assert a.ndim==1 and a.dtype.kind=='i' and len(a)<=48
    end=-int(a[a<0].sum())-int(strict)
    if end<0:
        return 0
    h=np.zeros(end+1,np.int64)
    h[0]=1
    for t in abs(a):
        if t==0:
            h*=2
        elif t<=end:
            h[t:]+=h[:-t]
    return int(h.sum())


def raw(x):
    w=int((x>1.e-9).sum())
    return sum(comb(len(x),j) for j in range(w,len(x)+1))


def limits(d):
    lo=np.floor(64*(d-1.e-8)).astype(np.int64)
    hi=np.ceil(64*(d+1.e-8)).astype(np.int64)
    upper_count=count(lo)
    lower_count=count(hi,True)
    assert 0<=lower_count<=upper_count<=1<<len(d)
    return upper_count,lower_count


def trial(d,swaps):
    row=[]
    for x in d:
        row.extend(raw(z) for z in x)
        row.extend(count(direction(z)) for z in x)
        row.extend(count(weight(z)) for z in x)
    row.extend(count(weight(z)) for z in d[1]*swaps)
    row.extend(limits(d[0,0]))
    return np.array(row,dtype=np.int64)


def consensus(x):
    assert x.shape[0]==N and x.ndim==3
    low=x.min((1,2))
    high=x.max((1,2))
    return np.where(low>0,low,np.where(high<0,high,0.))
