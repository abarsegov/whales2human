"""Availability of follow-up at #1050's original fifth-click landmarks."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_callers import PINS,tag,gaps

MS = 1_000_000
S = 1000*MS


@dataclass
class Call:
    i: int
    code: str
    rec: str
    start: int
    gaps: tuple

    @property
    def prefix(self):
        return tuple(accumulate(self.gaps[:4],initial=self.start))


def tick(x):
    z = F(x)*S
    return z.numerator if z.denominator==1 else z


def table(tr,source):
    out = {}
    for i,r in source:
        g = tuple(map(tick,gaps(r))) if int(r["nClicks"])<=41 else ()
        t = tick(r["TsTo"])
        code = tag(r)[2:]
        if code in tr.DEV and t+sum(g)>=(tr.DEV[code]-30)*S:
            continue
        out[i] = Call(i,code,r["REC"],t,g)
    return out


def nextmark(records,a,at,rec=None):
    later = [r for r in records.values() if r.code==a.code and (rec is None or r.rec==rec)
             and at<r.start<=at+3*S]
    return min(later,key=lambda r:(r.start,r.i),default=None)


def sec(r,d):
    return "-" if r is None else f"{r.i}@{(r.start-d)/S:.7f}"


def same_view(issued,src,dst):
    counts = Counter()
    for v in issued:
        a = src[v.a.line]
        d = a.prefix[4]
        assert d==v.a.times[4]
        y = nextmark(src,a,d,a.rec)
        assert (y.i if y else None)==(v.target.line if v.target else None)
        x,w = nextmark(src,a,d),nextmark(dst,a,d)
        if not y:
            counts["unmarked"] += 1
            for name,r in [("S01",x),("S19A",w)]:
                if r:
                    counts[name+("_early" if r.start-d<300*MS else "_later")] += 1
            if x and w and min(x.start,w.start)-d>=300*MS and abs(x.start-w.start)<=2*MS:
                counts["both"] += 1
            if x or w:
                print("new",a.i,a.code,sec(x,d),sec(w,d))
        else:
            for name,r in [("S01",x),("S19A",w)]:
                if not r or r.start!=y.start:
                    print("changed",a.i,a.code,name,sec(y,d),sec(r,d))
                    counts[name+"_different"] += 1
    print("same tag",dict(counts))
    assert counts["unmarked"]==69


def clock(src,home,other,tol):
    def keep(code):
        return [r for r in src.values() if r.code==code and len(r.gaps)>=4 and min(r.gaps[:4])>0]
    x,y = keep(home),keep(other)
    if not x or not y:
        return {}
    u,v = (np.array([q.gaps[:4] for q in L],np.int64) for L in [x,y])
    close = (abs(u[:,None,:]-v[None,:,:]).max(axis=2)<=tol*MS)
    unique = close & (close.sum(axis=1)[:,None]==1) & (close.sum(axis=0)[None,:]==1)
    ix,iy = np.where(unique)
    link = [(x[i],y[j],y[j].start-x[i].start) for i,j in zip(ix,iy)]
    ok = {}
    for a,b,dt in link:
        other_pairs = [(r,q,t) for r,q,t in link if r.i!=a.i]
        freq = Counter(round(F(t,S)) for _,_,t in other_pairs).most_common(2)
        if not freq or freq[0][1]<5 or len(freq)==2 and freq[0][1]==freq[1][1]:
            continue
        near = [t for r,q,t in other_pairs
                if abs(r.start-a.start)<=120*S and round(F(t,S))==freq[0][0]]
        if len(near)<5:
            continue
        ref = median(near)
        worst = max(abs(j-i-ref) for i,j in zip(a.prefix,b.prefix))
        if worst<=10*MS:
            assert all(abs(i-j)<=tol*MS for i,j in zip(a.gaps[:4],b.gaps[:4]))
            ok[a.i] = b,len(near),worst
    return ok


def pairs(issued,src,tol):
    tags = {r.code for r in src.values()}
    links = defaultdict(list)
    for home in sorted({v.tag for v in issued}):
        for other in sorted(tags):
            if other!=home and other[:3]==home[:3]:
                for i,entry in clock(src,home,other,tol).items():
                    links[i].append(entry)
    summary,events = defaultdict(Counter),defaultdict(set)
    for v in issued:
        a,y = src[v.a.line],src[v.target.line] if v.target else None
        d = a.prefix[4]
        groups = ["marked" if y else "unmarked"]
        if v.outcome in ("B","C"):
            groups.append("BC")
        for b,n,err in links[a.i]:
            q = b.prefix[4]
            z,w = nextmark(src,b,q,b.rec),nextmark(src,b,q)
            detail = "none"
            if z and y:
                delta = abs((z.start-q)-(y.start-d))
                if len(y.gaps)==len(z.gaps)>=2 and delta<=20*MS and max(
                    abs(i-j) for i,j in zip(y.gaps,z.gaps))<=tol*MS:
                    detail = "agree"
                else:
                    detail = "different"
            if not y:
                if z:
                    delay = z.start-q
                    detail = ("interior" if 320*MS<=delay<=2980*MS else
                              "early" if delay<300*MS else "edge")
                    if detail=="interior":
                        assert all(300*MS<=delay+k*MS<=3*S for k in (-10,0,10))
                        events["extra"].add(a.i)
                # Repeat the empty-window search at both promised origin offsets.
                for ms in (-10,10):
                    shifted = q+ms*MS
                    alt = nextmark(src,b,shifted,b.rec)
                    anyrec = nextmark(src,b,shifted)
                    if (alt or anyrec) and not (z or w):
                        print("boundary",tol,a.i,b.i,ms,sec(alt,shifted),sec(anyrec,shifted))
                print("empty",tol,a.code,a.i,b.code,b.i,n,round(err/MS,5),sec(z,q),sec(w,q),detail)
            else:
                print("observed",tol,a.i,b.i,sec(y,d),sec(z,q),sec(w,q),detail,v.outcome)
            for group in groups:
                events[group].add(a.i)
                summary[group][detail] += 1
                if w:
                    summary[group]["across"] += 1
                if (z.i if z else None)!=(w.i if w else None):
                    summary[group]["boundary"] += 1
    for group in ("unmarked","marked","BC"):
        print("scope",tol,group,len(events[group]),dict(summary[group]))
    print("interior",tol,sorted(events["extra"]))


def run(folder,s01,s19):
    name = "trio_replies.py"
    if sha256((folder/name).read_bytes()).hexdigest()!=PINS[name]:
        raise ValueError(folder)
    sys.path.insert(0,str(folder.resolve()))
    import trio_replies as tr
    x = tr.read(s01,tr.S01)
    y = tr.read(s19,tr.S19A)
    issued,cases,_ = tr.collect(x,tr.DEV,"dev")
    assert (len(issued),len(cases))==(186,52)
    a,b = table(tr,x),table(tr,y)
    same_view(issued,a,b)
    for tol in [2,5]:
        pairs(issued,a,tol)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
