"""Attribute the common-case score reversal to frozen training roster changes."""
from collections import Counter
from itertools import permutations
import importlib.util
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

spec = importlib.util.spec_from_file_location("elapsed",Path(__file__).with_name("role_elapsed.py"))
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)
n = e.n


def group(seqs):
    info = {}
    for seq in seqs:
        for i in range(len(seq)-2):
            a,b,y = seq[i:i+3]
            info[(a.file,a.number,b.number)] = (
                max(a.t+a.length,b.t+b.length)>b.t+n.NS,y.t<=b.t+n.NS)
    def scored(mode):
        return {o:(d,x,y) for o,d,x,y in zip(*e.assemble(seqs,mode)) if np.isfinite(y)}
    one,two = scored(False),scored(True)
    common = set(one)&set(two)
    assert (len(one),len(two),len(common))==(334,741,323)
    for o in common:
        assert all(np.array_equal(a,b) for a,b in zip(one[o],two[o]))
    changed = set(two)-common
    long = {o for o in changed if info[o][0]}
    early = changed-long
    assert all(info[o]==(False,True) for o in early)
    assert all(info[o]==(True,False) for o in long)
    labels = {k:ix for ix,subset in enumerate([common,set(one)-common,long,early]) for k in subset}
    assert len(labels)==len(set(one)|set(two))==sum([323,11,len(long),len(early)])
    print("Common, onset only, unfinished, quick return",
          *[sum(v==j for v in labels.values()) for j in range(4)])
    all_records = {**one,**two}
    keys = sorted(labels)
    d,X,y = zip(*(all_records[k] for k in keys))
    return np.array(d),np.array(X),np.array(y),np.array([labels[k] for k in keys])


def fit(x,y,test,w):
    # Independent Newton calculation, with the same ridge on the intercept.
    pop = x.std(axis=0)
    pop[np.ptp(x,axis=0)==0] = 1
    def matrix(A):
        return np.column_stack([np.ones(len(A)),(A-x.mean(axis=0))/pop])
    X,Q = matrix(x),matrix(test)
    b = np.zeros(X.shape[1])
    def objective(beta):
        z = X@beta
        return w*np.sum(np.logaddexp(0,z)-z*y)+beta@beta/2
    for _ in range(100):
        p = expit(X@b)
        grad = w*(X.T@(p-y))+b
        if np.max(abs(grad))<1e-6:
            return expit(Q@b)
        h = w*X.T@(X*(p*(1-p))[:,None])+np.eye(len(b))
        step = np.linalg.solve(h,grad)
        rate = 1.
        while objective(b-step*rate)>objective(b)+1e-11:
            rate /= 2
            assert rate>1e-12
        b -= step*rate
    raise RuntimeError("Newton did not converge")


def cases(d,X,y,g,fixed):
    scores = {}
    for mask in range(8):
        training = (g==0)|((g==1)&(not (mask&1)))|((g==2)&bool(mask&2))|((g==3)&bool(mask&4))
        assert training.sum()==323+sum(int(sum(g==j)) for j,on in
                                      [(1,not (mask&1)),(2,mask&2),(3,mask&4)] if on)
        differences = []
        for day in sorted(set(d[g==0])):
            k = training & (d!=day)
            target = (g==0)&(d==day)
            assert not any(k&target)
            weight = ((d!=day)&(g<=1)).sum()/k.sum() if fixed else 1.
            loss = []
            for A in (X[:,:-2],X[:,:-1]):
                p = fit(A[k],y[k],A[target],weight)
                loss.append(np.mean((y[target]-p)**2))
            differences.append(loss[0]-loss[1])
        scores[mask] = np.mean(differences)
    print("Gains for masks 0..7. Bits: 1 drop onset only, 2 add unfinished, 4 add quick")
    print(e.format_vals(list(scores.values())))
    assert abs(scores[0]-.0032198)<1e-6
    if not fixed:
        assert abs(scores[7]+.0031469)<1e-6
    effects = Counter()
    for order in permutations((1,2,4)):
        k = 0
        for bit in order:
            effects[bit] += (scores[k+bit]-scores[k])/6
            k += bit
    assert abs(sum(effects.values())-(scores[7]-scores[0]))<1e-10
    print("Bit, gain change alone, change last, average contribution, sufficient, necessary")
    for bit in [1,2,4]:
        print(bit,e.format_vals([scores[bit]-scores[0],scores[7]-scores[7-bit],effects[bit]]),
              bool(scores[bit]<0),bool(scores[7]<0 and scores[7-bit]>0))


def run(csvpath,folder):
    files = n.m.read(csvpath,folder)
    data = group([seq for key,seq in files["S01"].items() if key[2:6] in n.PRIMARY])
    print("Original unit weights")
    cases(*data,False)
    print("Equal total training weight")
    cases(*data,True)
    print("Common features and labels, reference gains and summation verified")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
