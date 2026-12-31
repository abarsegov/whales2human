"""Algebraic and numerical checks of the T-5383 timing rival."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import log1p,expm1
from pathlib import Path
import csv
import io
import sys

import numpy as np


def check(seq):
    a,b,c,d = seq
    assert all(y-x>F(15,1000) for x,y in zip(seq,seq[1:])) and d-a<=29
    least = 1.
    for bit in (0,1):
        # Test the two labellings, without reading a role or a future outcome.
        aa,bb = (b,a) if bit else (a,b)
        s,i,j,g = d-a,d-aa,c-bb,d-c
        assert s-i==(b-a)*bit
        assert g+j-i==(2*bit-1)*(b-a)
        assert 2*s-i-j-g==b-a
        for origin in (0,a):
            x1,x2,x3,x4 = [float(t-origin) for t in seq]
            u,v = (x2,x1) if bit else (x1,x2)
            logs = list(map(log1p,(x4-x1,x4-u,x3-v,x4-x3,1.,x4+1-x3)))
            span,ia,ib,last,age_a,age_b = map(expm1,logs)
            margin = logs[0]-logs[1]
            assert (margin>.00025)==bool(bit)
            assert (margin>.0005 if bit else margin==0)
            assert (ib+last-ia>0)==bool(bit)
            assert (age_b+ib-age_a-ia>0)==bool(bit)
            assert abs((2*span-ia-ib-last)-float(b-a))<1e-8
            for err in (-.0002,.0002):
                assert (margin+err>.00025)==bool(bit)
            if bit:
                least = min(least,margin)
    return least


def grid():
    ms = [16,17,20,50,100,250,500,1000,3456,7000,14492,24000,28000,28968]
    seen = 0
    least = 1.
    for a,b,c in product(ms,repeat=3):
        if a+b+c>29000:
            continue
        seen += 1
        least = min(least,check([F(v,1000) for v in (0,a,a+b,a+b+c)]))
    print("valid timing triples, smallest BABA margin",seen,f"{least:.9f}")
    # The 0.5 ms gap below and the 101 second history break separate assumptions.
    assert log1p(28)-log1p(27.9995)<.00025
    assert log1p(101)-log1p(101-.016)<.00025
    print("both outside-scope threshold failures reproduced")


def timing(path):
    b = Path(path).read_bytes()
    assert sha256(b).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    tags = {"119a","078a","090a","091a","133a"}
    starts = defaultdict(list)
    for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
        k = r["Tag"][-4:]
        if k in tags:
            t = F(r["TsTo"])
            assert t>=0
            starts[k].append(t)
    assert set(starts)==tags
    least = 1.
    counts = []
    for stream in starts.values():
        t = sorted(stream)
        n = 0
        for i in range(len(t)-3):
            seq = t[i:i+4]
            if seq[-1]-seq[0]>29 or min(y-x for x,y in zip(seq,seq[1:]))<=F(15,1000):
                continue
            least = min(least,check(seq))
            n += 1
        counts.append(n)
    assert min(counts)>0
    print("tags, quartets, artificial orders, smallest BABA margin",
          len(starts),sum(counts),2*sum(counts),f"{least:.9f}")


def features(gaps,bit):
    x,y,g = gaps
    s = x+y+g
    i,j = (y+g,x+y) if bit else (s,y)
    phase = min(4,1/i),min(4,(1+g)/j)
    return [log1p(z) for z in (1,1+g,i,j)]+list(phase)+[
        log1p(g),log1p(s),log1p(4),log1p(1+s),log1p(110),phase[0]**2,phase[1]**2]


def scale(x,tr,w):
    mu = w@x[tr]
    sd = np.sqrt(w@((x[tr]-mu)**2))
    active = np.ptp(x[tr],axis=0)>0
    z = np.zeros_like(x)
    z[:,active] = (x[:,active]-mu[active])/sd[active]
    return z


def fit(x,tr,w,y):
    z = np.c_[np.ones(len(x)),scale(x,tr,w)]
    u = z[tr]
    reg = .1*np.eye(u.shape[1])
    reg[0,0] = 0
    b = np.zeros(u.shape[1])
    for _ in range(50):
        q = 1/(1+np.exp(-u@b))
        grad = u.T@(w*(q-y[tr]))+reg@b
        if max(abs(grad))<1e-11:
            break
        b -= np.linalg.solve(u.T@(u*(w*q*(1-q))[:,None])+reg,grad)
    else:
        raise ArithmeticError("solver")
    return z,1/(1+np.exp(-z[~tr]@b))


def synthetic():
    # With both intervals and phases constant in training those columns
    # can disappear. In the held pair only those discarded inputs differ.
    example = np.array([features((1.75,.25,1.),0),features((.15,.1,2.9),1),
                        features((1.75,.25,1.),0),features((1.75,.25,1.),1)])
    tr = np.array([True,True,False,False])
    z = scale(example,tr,np.array([.5,.5]))
    assert not np.array_equal(example[2],example[3])
    assert np.array_equal(z[2],z[3])
    print("lost-column exception verified")
    samples = [(d,j,j%2,(.2+j*.21,.3+.05*d+.032*j,.6+.07*((j+d)%5)))
               for d in range(4) for j in range(10)]
    x = np.array([features(g,b) for d,j,b,g in samples])
    day = np.array([d for d,j,b,g in samples])
    bits = np.array([b for d,j,b,g in samples])
    # Entirely artificial binary targets. No field outcome labels.
    y = np.array([int((j+2*d)%5<=1 or (b and j%3==1)) for d,j,b,g in samples])
    recoded = (x[:,7]-x[:,2]>.00025).astype(int)
    assert np.array_equal(bits,recoded)
    for d in sorted(set(day)):
        train = day!=d
        w = np.full(train.sum(),1/train.sum())
        design,q = fit(np.c_[x,bits],train,w,y)
        alt,r = fit(np.c_[x,recoded],train,w,y)
        assert np.array_equal(design,alt)
        assert np.array_equal(q,r)
    print("four synthetic folds identical standardized designs and probabilities")


if __name__=="__main__":
    grid()
    synthetic()
    timing(sys.argv[1])
