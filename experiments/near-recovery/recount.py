"""Recount natural cells and both recovery tables. Replicate the near-panel summary."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from math import comb
import numpy as np

from sources import IDS,blob,table


def cells(cases):
    bins = defaultdict(set)
    edge = []
    for c in cases:
        k = int(c["encounter"]),c["recorder"],c["recording"],Decimal(c["later"])
        t = Decimal(c["lag"])
        assert 0 <= t < 10
        bins[k].add(int(t))
        if t in (1,2,3):
            edge.append((k,t))
    visits = sorted({k[0] for k in bins})
    totals = np.zeros((len(visits),2),int)
    for k,v in bins.items():
        totals[visits.index(k[0])] += (int(0 in v),len({1,2}&v))
    return len(bins),totals,edge


def binom(q, j=8, n=20):
    p = q/(q+2)
    return sum(comb(n,k)*(p**k)*(1-p)**(n-k) for k in range(j,n+1))


def panel(data):
    groups = defaultdict(lambda: [0,0,0,0])
    for z in data:
        part = int(Decimal(z["lag"])>=1)
        count = groups[int(z["encounter"])]
        count[part] += 1
        count[2+part] += int(z["told_apart"])
    return np.array([groups[k] for k in sorted(groups)],int)


def ratio(v):
    a,b,e,l = (int(i) for i in v)
    return Fraction(e*b,l*a)


def draws(data,visits):
    x = panel(data)
    rng = np.random.default_rng(20261230)

    def block():
        rr = []
        while len(rr)<2000:
            counts = np.bincount(rng.integers(0,len(x),len(x)),minlength=len(x))
            a,b,e,l = counts@x
            if min(a,b,e,l)>0:
                rr.append((e/a)/(l/b))
        return np.array(rr)
    block()
    r = block()
    ix = rng.integers(0,len(visits),size=(2000,len(visits)))
    j,w = visits[ix].sum(axis=1).T
    valid = j+w>0
    dist = (2*j/np.maximum(w,1e-9)/r)[valid]
    return r,np.percentile(dist,[2.5,97.5])


def check(show=False):
    for name in IDS:
        blob(name)
    cases = table("cases.csv")
    n,v,edge = cells(cases)
    j,w = map(int,v.sum(0))
    if show:
        print("paired records, later rows, encounters, J W, contributing, boundary hits",
              len(cases),n,len(v),j,w,sum(v.sum(1)>0),len(edge))
        print("by encounter"," ".join(f"{a}/{b}" for a,b in v))
    assert (n,len(v),j,w,sum(v.sum(1)>0)) == (81,17,8,12,11)
    if edge:
        raise ValueError("Check boundary readings")
    reference = Fraction(2*j,w)
    panels = {}
    for file,expected in (("plants.csv.gz",(7500,20,.68,1.97)),
                          ("plants-near.csv.gz",(5000,12,.42,3.19))):
        x = table(file)
        totals = panel(x)
        counts = totals.sum(0)
        r = ratio(counts)
        strict = [z for z in x if Decimal(z["lag"]) < 3]
        other = ratio(panel(strict).sum(0))
        if show:
            print(file,"rows groups denominators hits",len(x),len(totals),*counts)
            print("r ratio",f"{float(r):.9f}",f"{float(reference/r):.9f}")
            print("excluded at 3, r ratio",len(x)-len(strict),
                  f"{float(other):.9f}",f"{float(reference/other):.9f}")
        assert (len(x),len(totals),round(float(r),2),round(float(reference/r),2)) == expected
        panels[file] = x
    rr,interval = draws(panels["plants-near.csv.gz"],v)
    tail = binom(rr).mean()
    if show:
        print("near 95 percent interval and averaged tail",
              *(f"{u:.9f}" for u in (*interval,tail)))
        print("uncorrected ratio and tail",f"{float(reference):.9f}",f"{binom(1.):.9f}")
    assert (round(interval[0],2),round(interval[1],2),round(tail,3)) == (1.35,6.75,.016)
    return cases,panels,j,w,rr,interval


if __name__ == "__main__":
    check(True)
