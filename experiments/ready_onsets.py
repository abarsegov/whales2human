"""Predict a labelled listener restart from bounded audio available by click four."""
from bisect import bisect_left
from collections import Counter,defaultdict
from fractions import Fraction as Q
from math import exp,log,log1p,sqrt
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import onset_availability as av

DOM = "CETI22-027 2.394"
B = (4,5,6)
SPECS = {"A":B+(0,), "F":B+(0,2), "R":B+(0,1), "F|R":B+(0,1,2), "later":B+(0,3)}


def history(ts,t,a,b):
    return log1p(bisect_left(ts,t-b)-bisect_left(ts,t-a))


def hit(E,t,s,r):
    return s>E and t-1<=r<t


def timing_checks():
    t = Q(10)
    step = Q(1,100000)
    assert hit(1,t,2,t-1)
    assert not hit(1,t,2,t-1-step)
    assert hit(1,t,2,t-step)
    assert not hit(1,t,2,t)
    assert not hit(2,t,2,t-step)
    assert history([0,1,2,3],3,2,0)==log1p(2)


class Clock:
    def __init__(self,mods,recs,prefix,ends):
        self.c = c = av.Cohort(mods,recs,prefix)
        self.m = c.m
        self.windows,self.roles = {},{}
        self.iv = []
        skipped = Counter()
        for key,(name,centre,_) in c.by_tag.items():
            rows = recs[name]
            w = self.windows[key] = []
            table = self.roles[key] = {}
            own = []
            for row in rows:
                line,times = row["line"],row["times"]
                role = c.rs.role(row,centre,c.rs.PRIMARY[2])
                table[line] = role
                if role=="own":
                    own.append((times[0],line,times[-1]))
                if len(times)<4:
                    continue
                p = prefix[line]
                first = p.get(4)
                reliable = bool(first and first["reliable"])
                far = c.cue(first,centre)
                later = next((times[k-1]+av.DELAY for k in sorted(p) if c.cue(p[k],centre)),None)
                r = times[3]+av.DELAY
                assert not far or (reliable and later==r)
                w.append((times[0],r,reliable,far,later,line))
            assert own==sorted(own)
            marked = [(r["first"],r["line"],r["last"]) for r in c.ctx[key]["sheet"]["rows"]
                      if r["focal"]==1]
            assert own==sorted(marked) and sorted(v[2] for v in own)==c.clocks[key][2]
            end = min(ends[name],max(r["times"][-1] for r in rows))
            for i,(_,line,E) in enumerate(own):
                nxt = own[i+1][0] if i+1<len(own) else None
                if nxt is not None and nxt<=E:
                    skipped["overlap"] += 1
                    continue
                cap = min(E+60,end)
                if cap<=E:
                    skipped["end"] += 1
                    continue
                event = nxt is not None and nxt<=cap
                L = (nxt if event else cap)-E
                self.iv.append(dict(tag=key,stem=key,date=c.rs.encounter(name),E=E,L=L,event=event))
        print("clock",len(c.by_tag),len(self.iv),dict(skipped),flush=True)

    def direct(self,key,E,t):
        # Determine available prefixes by enumerating only earlier click snippets.
        name,centre,_ = self.c.by_tag[key]
        flags = [0]*4
        a,b = self.c.onsets[name],self.c.clocks[key][2]
        for row in self.c.recs[name]:
            ts = row["times"]
            if not E<ts[0]<t:
                continue
            p = self.c.prefix[row["line"]]
            times = [s for s in ts if s<t-av.DELAY]
            if len(times)<4:
                continue
            if t-times[3]<=1+av.DELAY:
                flags[0] = 1
                if p.get(4,{}).get("reliable",False):
                    flags[1] = 1
                    if abs(p[4]["ipi"]-centre)>=self.c.rs.SEP:
                        flags[2] = 1
            for j in range(4,len(times)+1):
                if p.get(j,{}).get("reliable",False) and abs(p[j]["ipi"]-centre)>=self.c.rs.SEP:
                    flags[3] |= int(t-times[j-1]<=1+av.DELAY)
                    break
        return tuple(flags)+(log1p(sum(t-60<=s<t for s in b)),
                             log1p(sum(t-60<=s<t-2 for s in a)),log1p(sum(t-2<=s<t for s in a)))

    def row(self,key,E,t):
        name = self.c.by_tag[key][0]
        flags = [0]*4
        for s,r,good,far,later,line in self.windows[key]:
            if s>=t:
                break
            if hit(E,t,s,r):
                flags[0] = 1
                flags[1] |= int(good)
                flags[2] |= int(far)
            if later is not None and hit(E,t,s,later):
                flags[3] = 1
        assert flags[2]<=flags[1]<=flags[0] and flags[2]<=flags[3]
        on = self.c.onsets[name]
        return tuple(flags)+(history(self.c.clocks[key][2],t,60,0),
                             history(on,t,60,2),history(on,t,2,0))

    def design(self,label,v,verify=False):
        D = []
        reached = Counter()
        unique = set()
        for row in v:
            key = row["tag"]
            E = row["E"]
            for s,r,good,far,later,line in self.windows[key]:
                if E<s and r<E+row["L"]:
                    role = self.roles[key][line]
                    reached[role,good,far] += 1
                    unique.add((key,line))
                    assert role!="own"
        print("follow",label,len(v),float(sum(q["L"] for q in v)),len(unique),dict(reached))
        for i,R,e in self.m.risk_sets(v):
            cnt = Counter()
            xe = None
            for j in R:
                k,E = v[j]["tag"],v[j]["E"]
                t = E+e
                x = self.row(k,E,t)
                if verify:
                    assert x==self.direct(k,E,t)
                cnt[x] += 1
                if j==i:
                    xe = x
            assert xe is not None
            D.append(dict(date=v[i]["date"],tag=v[i]["tag"],xs=list(cnt),
                          ms=list(cnt.values()),n=len(R),xe=xe))
        return D

def logscore(d,spec,b):
    score = lambda x: sum(bi*x[j] for j,bi in zip(spec,b,strict=True))
    return score(d["xe"])-log(sum(m*exp(score(x)) for m,x in zip(d["ms"],d["xs"],strict=True)))


def fit(m,D,spec):
    reduced = spec[:-1]
    dates = sorted({d["date"] for d in D})
    b = m.fit(D,spec)[-1]
    gain,per = m.heldout(D,spec,reduced)
    deletions = []
    for date in dates:
        train = [d for d in D if d["date"]!=date]
        test = [d for d in D if d["date"]==date]
        full,null = m.fit(train,spec),m.fit(train,reduced)
        deletions.append(full[-1])
        scores = [logscore(d,spec,full)-logscore(d,reduced,null) for d in test]
        assert per[date][0]==len(scores) and abs(sum(scores)/len(scores)-per[date][1])<1e-10
    assert abs(gain-sum(n*g for n,g in per.values())/len(D))<1e-10
    se = sqrt((len(dates)-1)*np.var(deletions))
    return exp(b),exp(b-1.96*se),exp(b+1.96*se),gain,per,min(map(exp,deletions)),max(map(exp,deletions))


def summarize(label,m,D,allfits=True):
    print("events",label,len(D),len({d["date"] for d in D}),len({d["tag"] for d in D}))
    for k in range(4):
        O = sum(d["xe"][k] for d in D)
        E = sum(sum(n*x[k] for n,x in zip(d["ms"],d["xs"],strict=True))/d["n"] for d in D)
        print("exposure",label,k,O,E)
        if k==2:
            expected = E
    support = []
    for j in (0,1):
        dates = Counter(d["date"] for d in D if any(x[j] and not x[2] for x in d["xs"])
                        and any(x[2] for x in d["xs"]))
        support.append(sum(dates.values())>=10 and len(dates)>=3)
        print("contrast",label,j,sum(dates.values()),len(dates),dict(dates))
    for key,spec in SPECS.items():
        if not allfits and key!="F":
            continue
        hr,lo,hi,gain,per,small,big = fit(m,D,spec)
        print("fit",label,key,hr,lo,hi,gain,small,big,flush=True)
        if key=="F":
            print("gains",label,[(d,n,round(v,7)) for d,(n,v) in sorted(per.items())])
            directional = hr<1 and gain>0
            passes = directional and len(D)>=100 and expected>=15 and support[0] and hi<1
    return directional,passes,support[1]


def run(p1068,p737,p1056,data):
    timing_checks()
    mods = av.modules(p1068,p737,p1056)
    jr,m,rs = mods
    recs = rs.load(data)
    assert len(recs)==33
    ends = {}
    for name in recs:
        info = sf.info(data/"Remote"/(name+".WAV"))
        ends[name] = Q(info.frames,info.samplerate)
    prefix = av.audio(rs,recs,data)
    a = Clock(mods,recs,prefix,ends)
    assert (len(a.c.by_tag),len(a.c.iv),sum(d["event"] for d in a.c.iv))==(27,321,192)
    assert DOM in a.c.by_tag
    D = a.design("primary",a.iv,True)
    _,main,distinguish = summarize("primary",m,D)
    original = a.design("original",a.c.iv)
    assert len(original)==192
    summarize("original",m,original)
    drop = [d for d in D if d["tag"]!=DOM]
    assert len(drop)<len(D)
    without = summarize("without",m,drop,False)[0]
    groups = rs.merged({rs.encounter(name) for name in recs})
    merged = summarize("group",m,[dict(d,date=groups[d["date"]]) for d in D],False)[0]
    distinct,gone = jr.distinct(recs)
    assert sum(gone.values())==78
    b = Clock(mods,distinct,prefix,ends)
    unique = summarize("distinct",m,b.design("distinct",b.iv),False)[0]
    print("decision",main,without,merged,unique,"passes",main and without and merged and unique,
          "can contrast reliability",distinguish,flush=True)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
