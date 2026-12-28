"""MND-02. Extremize a ratio over complete original/revised blocks."""
from collections import defaultdict
from itertools import product
from math import fsum
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from repair_support import ROOT, day, groups, pairs, read, sums


def extreme(data, maximize):
    """One row per key, two choices per row, [signed, absolute, count]."""
    s,w,k = np.moveaxis(data,-1,0)
    assert np.all(w>=abs(s)-1e-10)
    assert np.min(w,axis=1).sum()>0
    select = np.argmax if maximize else np.argmin
    i = np.arange(len(s))
    lo,hi = -1.,1.
    for _ in range(60):
        mid = (lo+hi)/2
        v = s-mid*w
        j = select(v,axis=1)
        if v[i,j].sum()>0:
            lo = mid
        else:
            hi = mid
    value = fsum(s[i,j])/fsum(w[i,j])
    assert abs(value-(lo+hi)/2)<1e-10
    v = s-value*w
    assert abs(fsum(v[i,j]))<1e-10
    assert np.all((v[i,j]-v[i,1-j])*(1 if maximize else -1)>=-1e-10)
    assert abs(fsum(v[i,select(v,axis=1)]))<1e-10
    return value,int(k[i,j].sum())


def test():
    rng = np.random.default_rng(425902)
    for _ in range(100):
        n = int(rng.integers(1,9))
        z = rng.integers(-15,16,size=(n,2,3)).astype(float)
        z[0,0,0],z[0,1,0] = 1.,-1.
        if n>1:
            z[1,1] = 0.
        data = np.stack((z.sum(axis=2),abs(z).sum(axis=2),(z!=0).sum(axis=2)),axis=2)
        ratios = []
        for mask in product((0,1),repeat=n):
            x,y,_ = data[np.arange(n),list(mask)].sum(axis=0)
            ratios.append(x/y)
        for maximize in (False,True):
            expected = (max if maximize else min)(ratios)
            assert abs(extreme(data,maximize)[0]-expected)<1e-10
    print("100 exhaustive synthetic mixture comparisons passed")


def main():
    test()
    frames = []
    for f in ("tracks-2024.csv.gz","tracks-2024-mended.csv.gz"):
        records = read(ROOT/f)
        weights = defaultdict(list)
        for key,_,_,term in pairs(records):
            weights[key].append(term)
        frames.append({k:(*sums(weights[k]),len(weights[k])) for k in records})
    keys = sorted(set(frames[0])|set(frames[1]))
    data = np.array([[m.get(k,(0.,0.,0)) for m in frames] for k in keys])
    assert list(data[:,:,2].sum(axis=0))==[430,448]
    sites = [day(k)[0] for k in keys]
    union = groups({day(k) for k,z in zip(keys,data,strict=True) if z[:,2].sum()})
    print("Recording keys",len(keys),"minimum absolute mass",f"{data[:,:,1].min(axis=1).sum():.6f}")
    for maximize in (False,True):
        score,count = extreme(data,maximize)
        print("Maximum" if maximize else "Minimum",f"{score:+.9f}",count,"pairs")
    for site in sorted(set(sites)):
        sub = data[np.array(sites)!=site]
        print("Omit",site,*[f"{extreme(sub,m)[0]:+.8f}" for m in (False,True)])
    bounds = []
    for g in sorted(set(union.values())):
        sub = data[[union.get(day(k))!=g for k in keys]]
        bounds.append((extreme(sub,False)[0],extreme(sub,True)[0],g))
    print("Omit one union run",len(bounds),"positive lower limits",sum(lo>0 for lo,hi,g in bounds))
    for i in range(2):
        label = "Upper" if i else "Lower"
        mn,mx = (fn(bounds,key=lambda b:b[i]) for fn in (min,max))
        print(label,"range",f"{mn[i]:+.8f}",*mn[2],"to",f"{mx[i]:+.8f}",*mx[2])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    main()
