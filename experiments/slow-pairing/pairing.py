"""Exact timing and assignment diagnostics for the quarter-step forecast."""
from bisect import bisect_left
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as Q
from hashlib import sha1
from itertools import permutations,product
from math import lcm,prod
from pathlib import Path
from types import ModuleType
import io
import subprocess
import sys

import numpy as np


def blob(key):
    b = subprocess.check_output(["git","cat-file","blob",key])
    assert sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==key
    return b.decode()


def load(path):
    reader = blob("104911eb256d5ca165a8c11d74cd7ec66de1dd76")
    module = ModuleType("score")
    module.__file__ = "score.py"
    exec(compile(reader.split("def clicks(")[0],"score.py","exec"),module.__dict__)
    sys.modules["score"] = module
    model = blob("1107271134856953778e89f0d2095e6cdb0a8699")
    p = ModuleType("model")
    p.__file__ = "model.py"
    keep = sys.path.copy()
    try:
        exec(compile(model,"model.py","exec"),p.__dict__)
    finally:
        sys.path[:] = keep
    with redirect_stdout(io.StringIO()):
        audio,depths = p.read(path)
        rows = p.sample(audio,depths)
        errors,lead = p.predict(rows)
    assert len(rows)==9691
    groups = defaultdict(lambda:defaultdict(list))
    by_group = defaultdict(list)
    for i,(key,features,target,labels) in enumerate(rows):
        g,a,b,t = key
        sc = audio[a][2]
        assert sum(t-62000<=start<t-2000 for start in sc)==labels[0]
        if labels[0]>=2:
            by_group[g].append(i)
        if not labels[0]:
            continue
        ad,az,_ = depths[a]
        bd,bz,_ = depths[b]
        j = int(np.searchsorted(ad,t))-1
        k = int(np.searchsorted(bd,t))
        assert ad[j]<t and (j+1==len(ad) or ad[j+1]>=t)
        assert bd[k]==t and 59900<=bd[k+1]-t<=60100
        assert (features[5],features[1],target)==(az[j]-az[j-1],bz[k]-bz[k-1],bz[k+1]-bz[k])
    panel = {}
    check = []
    for g,ix in sorted(by_group.items()):
        ns = sum(k[0]==g and lab[0]==1 for k,_,_,lab in rows)
        nl = sum(lead[i] is not None for i in ix)
        if ns==0 or nl==0:
            continue
        check.append(np.mean([errors[i] for i in ix],axis=0))
        for i in ix:
            (_,a,b,t),f,y,_ = rows[i]
            groups[g][a,b].append((t,float(f[5]),float(f[1]),float(y)))
        panel[g] = {k:[s[1:] for s in sorted(v)] for k,v in sorted(groups[g].items())}
        print("group repeats singles leads sizes",g,len(ix),ns,nl,*(len(z) for z in panel[g].values()))
    err = np.mean(check,axis=0)
    nr = sum(len(z) for d in panel.values() for z in d.values())
    print("rows groups repeats persistence neighbors",len(rows),len(panel),nr,
          f"{err[2]:.8f}",f"{err[0]:.8f}")
    assert (len(panel),nr,round(err[2],2),round(err[0],2))==(4,114,15.72,17.22)
    return panel


def fixed(panel):
    # All binary64 depth changes are exact integers in one common unit.
    den = max(x.as_integer_ratio()[1] for d in panel.values() for z in d.values()
              for row in z for x in row)
    def integer(x):
        n,k = x.as_integer_ratio()
        assert den%k==0
        return n*(den//k)
    data = {g:{pair:[tuple(map(integer,row)) for row in v] for pair,v in d.items()}
            for g,d in panel.items()}
    return den,data


def extrema(residual,a):
    x,y = sorted(residual),sorted(a)
    cost = [[abs(r-t) for t in y] for r in x]
    n = len(x)
    best = sum(cost[i][i] for i in range(n))
    worst = sum(cost[i][n-1-i] for i in range(n))
    for i in range(n-1):
        for j in range(n-1):
            assert cost[i][j]+cost[i+1][j+1]<=cost[i+1][j]+cost[i][j+1]
    if n<=8:
        vals = [sum(abs(r-t) for r,t in zip(x,p)) for p in permutations(y)]
        assert (min(vals),max(vals))==(best,worst)
    return best,worst


def direction(rows):
    a,b,y = map(list,zip(*rows))
    n = len(a)
    prior = sum(4*abs(t-u) for u,t in zip(b,y))
    residual = [4*t-3*u for u,t in zip(b,y)]
    best,worst = extrema(residual,a)
    cyclic = [prior-sum(abs(r-a[(i+k)%n]) for i,r in enumerate(residual)) for k in range(n)]
    assert prior-worst<=min(cyclic)<=max(cyclic)<=prior-best
    return cyclic,prior-best,prior-worst


def tail(sequence):
    pools = [[],[]]
    mass = [1,1]
    for z in sorted(sequence,key=len,reverse=True):
        k = int(mass[0]>mass[1])
        pools[k].append(z)
        mass[k] *= len(z)
    threshold = sum(x[0] for x in sequence)
    low,high = (sorted(map(sum,product(*part))) for part in pools)
    assert len(low)*len(high)==prod(len(z) for z in sequence)
    count = sum(len(high)-bisect_left(high,threshold-v) for v in low)
    assert count>=1
    return count,len(low)*len(high)


def score(den,data):
    sizes = {g:sum(map(len,d.values())) for g,d in data.items()}
    common = lcm(*sizes.values())
    unit = 4*den*common*len(sizes)
    sequence = []
    best,worst = 0,0
    for g,d in data.items():
        factor = common//sizes[g]
        for rows in d.values():
            gains,high,low = direction(rows)
            sequence.append([v*factor for v in gains])
            best += high*factor
            worst += low*factor
    observed = sum(z[0] for z in sequence)
    forward = sum(z[1%len(z)] for z in sequence)
    avg = sum(Q(sum(z),len(z)) for z in sequence)
    hi = sum(map(max,sequence))
    lo = sum(map(min,sequence))
    count,total = tail(sequence)
    print("directions nonsingleton variable GE total",len(sequence),sum(len(z)>1 for z in sequence),
          sum(len(set(z))>1 for z in sequence),count,total)
    print("aligned one_forward mean excess min max worst_any best_any",
          *(f"{float(v/unit):.9f}" for v in (observed,forward,avg,observed-avg,lo,hi,worst,best)))
    print("any_permutation_reaches_1m",best>=unit)
    return observed/unit,(observed-avg)/unit,count*20<=total


def main(path):
    panel = load(path)
    den,data = fixed(panel)
    print("binary scale",den)
    effect,excess,extreme = score(den,data)
    direct = np.mean([np.mean([abs(y-b)-abs(y-.75*b-.25*a)
                               for rows in d.values() for a,b,y in rows]) for d in panel.values()])
    assert abs(direct-effect)<1e-10
    deleted = []
    for g in data:
        print("omit",g)
        deleted.append(score(den,{k:v for k,v in data.items() if k!=g})[1])
    print("timing_rule",bool(effect>=1 and excess>=1 and extreme and min(deleted)>0))


if __name__=="__main__":
    main(*sys.argv[1:])
