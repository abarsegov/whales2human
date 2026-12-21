"""Boundary sensitivity of #1002. Only the Python standard library is needed."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations,product
from math import log, lcm, sqrt
from pathlib import Path
import random
import runpy
from statistics import mean,stdev
import sys

PIN = "f0472e5376d2252b05f99d93033406940678a043c16cb5cc14e828b5f99f1f80"


def pieces(t,T,U,lower=0,upper=None):
    """Shift mass in integer ticks, split at each wrap, repeated images counted."""
    if upper is None:
        upper = T
    assert T>0
    out = []
    for a,b in [(t-10*U,t-2*U),(t+2*U,t+10*U)]:
        for n in range(a//T,b//T+1):
            l = max(a-n*T,0,lower)
            r = min(b-n*T,T,upper)
            if l<r:
                out.append((l,r))
    return out


def twice_area(x,y,w):
    # Rectangle (a,b) x (c,d). Integrate x-y <= h by inclusion-exclusion.
    total = 0
    for (a,b),(c,d) in product(x,y):
        def triangular(h):
            return (max(0,h-a+d)**2-max(0,h-b+d)**2
                    -max(0,h-a+c)**2+max(0,h-b+c)**2)
        area = triangular(w)-triangular(-w)
        assert 0<=area<=2*(b-a)*(d-c)
        total += area
    return total


def tests():
    u = 10
    for T in [43,170,200,715]:
        for t in [0,T//2,T]:
            a = pieces(t,T,u)
            assert sum(r-l for l,r in a)==16*u
            assert pieces(0,T,u)==pieces(T,T,u)
            assert twice_area(a,a,T)==2*(16*u)**2
            assert twice_area(a,a,0)==0
    assert twice_area([(0,10)],[(0,10)],5)==150
    assert twice_area([(0,10)],[(10,20)],5)==25
    assert twice_area([(0,5)],[(15,25)],5)==0
    rng = random.Random(1002)
    for T,t,s,l,r in [(21,0,21,0,21),(22,5,18,.5,22),(6,3,5,0,5.5)]:
        a,b = (pieces(q*u,T*u,u,int(l*u),int(r*u)) for q in (t,s))
        p = twice_area(a,b,5)/(2*(16*u)**2)
        def draw(start):
            return (start+rng.uniform(2,10)*rng.choice((-1,1)))%T
        n = 50000
        hit = 0
        for _ in range(n):
            x,y = draw(t),draw(s)
            hit += l<=x<=r and l<=y<=r and abs(x-y)<=.5
        assert abs(hit/n-p)<6*sqrt(p*(1-p)/n)+2/n
    print("area, wrap and simulation checks passed")


def analyse_half(streams,first,last,half):
    # Recover decimal times on a shared integer grid for exact areas.
    ticks = {t:Fraction(str(t)) for t in [first,last]+sum(streams.values(),[])}
    U = lcm(2,*(v.denominator for v in ticks.values()))
    z = {k:int(U*v) for k,v in ticks.items()}
    t0 = min(z[t] for seq in streams.values() for t in seq)
    T = max(z[t] for seq in streams.values() for t in seq)-t0
    win = U//2
    low = z[first]+win-t0 if half==0 else 0
    high = z[last]-win-t0 if half==1 else T
    marks = {}
    for seq in streams.values():
        for onset in seq:
            t = z[onset]-t0
            full = pieces(t,T,U)
            assert sum(b-a for a,b in full)==16*U
            keep = (t>low if half==0 else t<high)
            marks[onset] = (t,keep,full,pieces(t,T,U,low,high))
    total,interior,original,retained,location = [0]*5
    for k1,k2 in combinations(sorted(streams),2):
        for x,y in product(streams[k1],streams[k2]):
            tx,kx,fx,gx = marks[x]
            ty,ky,fy,gy = marks[y]
            close = abs(tx-ty)<=win
            assert close==(x-.5<=y<=x+.5)
            total += close
            full = twice_area(fx,fy,win)
            original += full
            if kx and ky:
                interior += close
                retained += full
            location += twice_area(gx,gy,win)
    den = 2*(16*U)**2
    assert 0<=retained<=original and 0<=location<=original
    return [(total,original/den),(interior,retained/den),(interior,location/den)]


def per_date(rows):
    dates = defaultdict(list)
    for day,a,b in rows:
        d = log((b[0]+.5)/(b[1]+.5))-log((a[0]+.5)/(a[1]+.5))
        dates[day].append(d)
    return dict(sorted(dates.items()))


def report(key,rows):
    dates = per_date(rows)
    assert len(dates)==7
    daymeans = [mean(v) for v in dates.values()]
    contrast = mean(sum(dates.values(),[]))
    null = [abs(sum(d*s for d,s in zip(daymeans,v))) for v in product((-1,1),repeat=7)]
    prob = sum(abs(sum(daymeans))<=z+1e-12 for z in null)/len(null)
    drop = [mean([d for day,v in dates.items() if day!=cut for d in v])
            for cut in ["2015-03-31","2015-03-02"]]
    counts = [(sum(row[k][0] for row in rows),round(sum(row[k][1] for row in rows),6))
              for k in (1,2)]
    print(key,"observed expected",counts,"D, equal, date flip, drop 31, drop 2",
          *(round(v,7) for v in [contrast,mean(daymeans),prob,*drop]))
    print("dates",*map(lambda x:round(x,6),daymeans))
    return contrast


def run(pinned,source):
    code = pinned/"sync_buildup.py"
    assert sha256(code.read_bytes()).hexdigest()==PIN
    api = runpy.run_path(str(code))
    sample = api["load"](source,True)
    reference,excluded,pool = api["score"](sample,.5)
    assert len(reference)==39 and [pool[s][0] for s in ("early","late")]==[232,180]
    p = api["sign_flip"]([r["d"] for r in reference])
    contrast = mean(r["d"] for r in reference)
    print("original",len(sample),len(reference),excluded,"mean",contrast,"flip",p)
    assert round(contrast,3)==-.195 and p==295/10001
    data = []
    for r in reference:
        date,codas = sample[r["key"]]
        values = [analyse_half(api["keep_active"](part),codas[0][1],codas[-1][1],k)
                  for k,part in enumerate(api["split"](codas))]
        assert all(block[0][0]==r[s][0] for s,block in zip(("early","late"),values))
        data.append((date,*values))
    for index,label in enumerate(("early","late"),1):
        null = pool[label][1]
        expected = sum(r[index][0][1] for r in data)
        se = stdev(null)/sqrt(len(null))
        print(label,"seeded null mean and MC SE",mean(null),se,"integrated",expected)
        assert abs(mean(null)-expected)<6*se
        effect = [r[index][0][0]-r[index][1][0] for r in data]
        print(label,"observed edge pairs, affected exchanges",sum(effect),sum(i>0 for i in effect))
        for k in [1,2]:
            diff = [r[index][0][1]-r[index][k][1] for r in data]
            print("null edge",k,"pairs and affected exchanges",sum(diff),sum(i>0 for i in diff))
    def variant(name,x,y):
        return report(name,[(date,a[x],b[y]) for date,a,b in data])
    base = variant("all",0,0)
    assert base<0
    checks = []
    for k,label in [(1,"mark"),(2,"location")]:
        first = variant(label+" first",k,0)
        last = variant(label+" last",0,k)
        both = variant(label+" both",k,k)
        print(label,"fraction removed",1-first/base,1-last/base,1-both/base)
        checks.append(first>=base/2 and last<base/2 and both>=base/2)
    print("boundary concentration passes",all(checks))


if __name__=="__main__":
    tests()
    run(*map(Path,sys.argv[1:]))
