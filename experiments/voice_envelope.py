"""Bounding #1027's tight co-onset mean on a fixed retained roster."""
from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import comb,factorial
from pathlib import Path
import runpy
import sys

import numpy as np

GRID = 32
H = GRID//2
Q = 10**9
HALF = F(1,2)
SINGLE = {"sw106a","sw114b","sw119b","sw061b","sw078a","sw085a","sw090b"}


@lru_cache(None)
def masses(m):
    # For m independent tight increments, in grid units,
    # R = m*H + sum of m Uniform(0, 3*H) variables.
    width = 3*H
    length = m*width
    den = width**m*factorial(m)
    coef = [(-1)**j*comb(m,j) for j in range(m//2+1)]
    def low(x):
        return sum(coef[j]*(x-width*j)**m for j in range(x//width+1))
    prefix = [low(i) for i in range(length//2+1)]
    assert 2*prefix[-1]==den
    cdf = prefix+[den-x for x in prefix[-2::-1]]
    bins = [b-a for a,b in zip(cdf,cdf[1:])]
    assert sum(bins)==den and min(bins)>=0 and bins==bins[::-1]
    upper = [(p*Q+den-1)//den for p in bins]
    assert Q<=sum(upper)<Q+length
    return np.array([0]*(m*H)+upper,dtype=np.int64)


def envelopes(direct,wrap,kmax):
    # All d and S-d values are already floored to grid units.
    size = 2*GRID*(kmax-1)
    pairs = len(direct)
    assert kmax>=2 and len(wrap)==pairs
    assert 2*pairs*(Q+size)*comb(kmax,2)<np.iinfo(np.int64).max
    def windows(gaps,index,left,right):
        vals = np.sort(np.array(gaps,dtype=np.int64))
        return vals.searchsorted(index+right,side="right")-vals.searchsorted(index-left)
    direct_hits = windows(direct,np.arange(size),H,H)
    # Pad bin j. Wrap hits for R bin i are bounded at index i-j.
    wraps = windows(wrap,np.arange(-H,size),H+1,H)
    agg = np.zeros(size+H,dtype=np.int64)
    running = np.zeros_like(agg)
    answers = {}
    for m in range(1,kmax):
        mass = masses(m)
        l = len(mass)
        assert l==2*GRID*m
        # For j >= l+H, i-j<-H and the wrap hit count vanishes.
        by_pad = np.correlate(wraps[:l+H],mass,mode="full")[:l+H][::-1]
        running += int(direct_hits[:l]@mass)
        running[:l+H] += by_pad
        # Adding the prefix gives coefficient k-m on the m-increment mass.
        agg += running
        k = m+1
        answers[k] = F(int(agg.max()),Q*k*(k-1))
    return answers


def test():
    assert np.all(masses(1)[H:]==(Q+3*H-1)//(3*H))
    for i in range(3*H):
        n = (2*i+1)*Q
        d = 2*(3*H)**2
        assert masses(2)[2*H+i]==(n+d-1)//d
    for m in range(1,6):
        # Enumerate sub-bin endpoints and interior values across both edges.
        for ix in [m*H,2*m*GRID-1]:
            for di in range(ix-H-3,ix+H+4):
                for j in [0,1,4,9]:
                    for r in [4*ix,4*ix+1,4*ix+3]:
                        for d in [4*di,4*di+1,4*di+3]:
                            if abs(r-d)<4*H:
                                assert ix-H<=di<=ix+H
                            for p in [4*j,4*j+1,4*j+3]:
                                if abs(r-d-p)<4*H:
                                    assert ix-j-H-1<=di<=ix-j+H
    direct,wrap = [0,9,17,86,720,917],[1024,1015,1007,938,304,107]
    for k,val in envelopes(direct,wrap,4).items():
        best = max(sum((k-m)*int(prob)*(
            sum(abs(di-i)<=H for di in direct)+
            sum(-H-1<=di-i+j<=H for di in wrap))
            for m in range(1,k) for i,prob in enumerate(masses(m)))
            for j in range(2*GRID*(k-1)+H+1))
        assert val==F(best,Q*k*(k-1))


def inputs(folder,path):
    f = folder/"voice_dependence.py"
    if sha256(f.read_bytes()).hexdigest()!="c8c27f83b188bd145512b396d40b9e7be1e9f048e4d9ac82b1b603b8ae5c55e2":
        raise ValueError(f)
    api = runpy.run_path(str(f))
    original,_,_ = api["load"](path,True)
    assert len(original)==47 and api["SHIFTS"]["tight"]==(.5,2.)
    data = defaultdict(list)
    with path.open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            rec,role = row["REC"],row["Whale"]
            if rec in original and role in original[rec][1]:
                data[rec].append((F(row["TsTo"]),F(row["Duration"]),role))
    for rec,(_,streams) in original.items():
        check = [(a,b,name) for name,rows in streams.items() for a,b,_ in rows]
        assert sorted(check)==sorted((float(t),float(d),r) for t,d,r in data[rec])
    print("source",len(data),"dates",len({v[0] for v in original.values()}),
          "marks",sum(map(len,data.values())),"largest",max(map(len,data.values())),flush=True)
    for name,bounds in api["SHIFTS"].items():
        _,real,mean = api["family"](original,bounds,99,1100)
        print(name,"observed",real[0],"MC",mean[0],"ratio",real[0]/mean[0],flush=True)
        assert real[0]==453
        if name=="tight":
            assert round(real[0]/mean[0],2)==2.39
        else:
            assert round(mean[0],1)==229.3
    return api,original,data

def evaluate(rows,actual):
    rows = sorted(rows)
    size = len(rows)
    k0 = len(set(r for _,_,r in rows))
    kmax = size//5
    S = rows[-1][0]-rows[0][0]
    assert kmax>=k0>=2 and S>=30
    direct,wrap = [],[]
    c = Counter()
    c["records"],c["marks"],c["actual"] = 1,size,actual
    for (s,d,a),(t,e,b) in combinations(rows,2):
        gap = t-s
        overlap = s+d>t and t+e>t
        dt = float(t)
        ds = float(s)
        both = ds-.5<dt<ds+.5 and dt-.5<ds<dt+.5
        c["same overlaps"] += int(overlap and a==b)
        c["near"] += int(gap<HALF)
        c["exact observed"] += int(gap<HALF and a!=b)
        c["forced exact"] += int(gap<HALF and overlap)
        c["forced"] += int(gap<HALF and overlap and both)
        c["boundary"] += int(gap==HALF)
        direct.append(int(gap*GRID))
        wrap.append(int((S-gap)*GRID))
    k = kmax
    while k>=2 and 2*(k-1)+HALF>=S:
        k -= 1
    if k<kmax:
        print("span stop",size,kmax,float(S),"through",k)
        c["stop"] = 1
    bounds = envelopes(direct,wrap,k)
    if k0<=k:
        c["fixed"] = bounds[k0]
    else:
        c["fixed"] = F(len(direct))
        c["fixed stop"] = 1
    # In case of a span stop use a trivial all-pairs bound for that record.
    c["any"] = max(bounds.values()) if k==kmax else F(len(direct))
    return c


def report(title,items):
    total = Counter()
    for v in items:
        total.update(v)
    print(title,"rec",total["records"],"marks",total["marks"],"real",total["actual"],
          "near",total["near"],"forced",total["forced"],"within-role overlaps",
          total["same overlaps"],"upper fixed any",*(round(float(total[k]),6) for k in ["fixed","any"]),
          "margin",round(float(total["forced"]-total["any"]),6))
    return total


def run(folder,path):
    test()
    api,original,data = inputs(folder,path)
    out,dates = {},defaultdict(list)
    for key,(date,streams) in sorted(original.items()):
        row = evaluate(data[key],api["features"](streams)[0])
        if row["stop"] or row["same overlaps"] or row["actual"]!=row["exact observed"]:
            print("exception",key,row["stop"],row["same overlaps"],row["actual"],row["exact observed"])
        out[key] = row
        dates[date].append(row)
    allrows = report("all",out.values())
    print("count at boundary",allrows["boundary"],"exact observed",allrows["exact observed"],
          "forced decimal",allrows["forced exact"],"stop",allrows["stop"],"fixed stop",allrows["fixed stop"])
    for date in sorted(dates):
        report(date,dates[date])
    for date in sorted(dates):
        report("omit "+date,(v for key,v in out.items() if original[key][0]!=date))
    report("one tag",(v for key,v in out.items() if key.split("_")[0][:-3] in SINGLE))
    if not allrows["stop"]:
        print("strict guarantee",allrows["forced"]>allrows["any"])
    else:
        print("unrestricted calculation stopped on at least one exchange")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
