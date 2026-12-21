"""How many selected #1068 first clicks have four prior clicks at the candidate restart?"""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import ceil,exp,floor
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

DELAY = F(16,1000)
BACK = F(32,1000)
LABELS = ("original","four","guard","complete","prefix-kept","prefix-all")


def modules(p1068,p737,p1056):
    for f,d in [
        (p1068/"remote_join.py","6c5b81f83ceed850d84beae24c7f69e0c42f35aba123949aa2367d97959f7276"),
        (p737/"may_wearer_join.py","410b94fa4df1ff2d9afd832079402e4ed6a2e4ef9bca0e7fb16c2d6b06c013ff"),
        (p1056/"remote_shortage.py","6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"),
        (p1056/"paired-opening.sha256","db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a")]:
        assert sha256(f.read_bytes()).hexdigest()==d,f
    sys.path[:0] = [str(p.resolve()) for p in (p1068,p737,p1056)]
    import remote_join as jr
    import may_wearer_join as mw
    import remote_shortage as rs
    return jr,mw,rs


def snippets(rs,c,y,hz):
    result,frames,times,offset = {},[],[],0
    if c["n"]<rs.MIN_CLICKS:
        return result
    # Each snippet is filtered on its own. There is no filter contribution
    # from the next click's snippet. Concatenation only batches the estimator.
    for k,t in enumerate(c["times"],1):
        a,b = ceil((t-BACK)*hz),floor((t+DELAY)*hz)
        i = round(float(t)*hz)
        if a<0 or b>len(y):
            break
        assert F(b,hz)<=t+DELAY and F(a,hz)>=t-BACK
        assert i-a>=round(.002*hz)+round(.0005*hz)
        assert b-i>round(.004*hz)+round(.008*hz)
        frames.append(rs.bandpass(y[a:b],hz))
        times.append((offset+i-a)/hz)
        assert round(times[-1]*hz)==offset+i-a
        offset += b-a
        if k>=rs.MIN_CLICKS:
            ipi,agreement,used = rs.coda_ipi(np.concatenate(frames),hz,times)
            result[k] = dict(ipi=ipi,reliable=(ipi is not None and agreement>=rs.MIN_AGREE))
    return result


def audio(rs,recs,data):
    out = {}
    for name,calls in recs.items():
        wave,hz = sf.read(data/"Remote"/(name+".WAV"),always_2d=True)
        y = wave.mean(axis=1)
        for c in calls:
            assert c["line"] not in out
            out[c["line"]] = snippets(rs,c,y,hz)
    return out


class Cohort:
    def __init__(self,mods,recs,prefix):
        jr,self.m,self.rs = mods
        self.recs,self.prefix = recs,prefix
        sheets = jr.listener_sheets(self.rs,recs,self.rs.PRIMARY)
        self.iv,_,self.ctx,_ = jr.cases(self.m,sheets)
        self.by_tag = {}
        self.compare = Counter()
        self.onsets = {}
        self.clocks = {k:self.m.lists_for(c) for k,c in self.ctx.items()}
        for name,calls in recs.items():
            self.onsets[name] = [c["times"][0] for c in calls]
            assert self.onsets[name]==sorted(self.onsets[name])
            for centre,_ in self.rs.listeners(calls):
                key = f"{name} {centre:.3f}"
                assert key not in self.by_tag
                origin = set()
                for c in calls:
                    i = c["line"]
                    original = self.cue(c,centre)
                    local = self.cue(prefix[i].get(c["n"]),centre)
                    self.compare[original,local] += 1
                    if original:
                        origin.add(i)
                assert origin=={r["line"] for r in self.m.other_rows(self.ctx[key]["sheet"])}
                self.by_tag[key] = name,centre,origin
        assert len(self.by_tag)==len(sheets)

    def cue(self,c,centre):
        return c is not None and self.rs.role(c,centre,self.rs.PRIMARY[2])=="cue"

    def flags(self,k,t):
        name,centre,original = self.by_tag[k]
        first = self.onsets[name]
        a,b = bisect_right(first,t-1),bisect_right(first,t)
        flags = [0]*len(LABELS)
        age = None
        for c in self.recs[name][a:b]:
            ts,i = c["times"],c["line"]
            assert t-1<ts[0]<=t
            n = bisect_left(ts,t-DELAY)
            assert n==sum(x+DELAY<t for x in ts)
            positive = int(self.cue(self.prefix[i].get(n),centre))
            flags[5] |= positive
            if i in original:
                assert len(ts)>=4
                flags[0] = 1
                flags[1] |= int(ts[3]<t)
                flags[2] |= int(ts[3]+DELAY<t)
                flags[3] |= int(ts[-1]+DELAY<t)
                flags[4] |= positive
                age = t-ts[0]
        assert flags[3]<=flags[2]<=flags[1]<=flags[0]
        assert flags[4]<=min(flags[2],flags[5])
        return flags,age

    def score(self,label,drop=None):
        v = [x for x in self.iv if x["tag"]!=drop]
        m = self.m
        models = [[] for _ in LABELS]
        per = defaultdict(Counter)
        early = Counter()
        tags = Counter()
        for i,R,e in m.risk_sets(v):
            counts = [Counter() for _ in LABELS]
            event = [None]*len(LABELS)
            for j in R:
                t = v[j]["E"]+e
                key = v[j]["stem"]
                x = m.covariates(t,*self.clocks[key])
                flags,age = self.flags(key,t)
                assert flags[0]==x[0]
                for l,z in enumerate(flags):
                    row = (z,*x[1:])
                    counts[l][row] += 1
                    if j==i:
                        event[l] = row
                        per[v[j]["date"]][l] += z
                        if age is not None and age<=F(1,5):
                            early[l] += z
                if j==i and flags[0]:
                    tags[key] += 1
            for D,cnt,xe in zip(models,counts,event,strict=True):
                D.append(dict(date=v[i]["date"],tag=v[i]["tag"],xs=list(cnt),
                              ms=list(cnt.values()),n=len(R),xe=xe))
        assert models[0]==m.make_design(v,self.ctx)
        if drop is None:
            total = sum(self.compare.values())
            changes = self.compare[True,False]+self.compare[False,True]
            print("snippet",label,total,dict(self.compare),changes,changes/total,flush=True)
        print("cohort",label,len(v),len(models[0]),len(set(z["tag"] for z in v)))
        if label=="all":
            assert (len(self.by_tag),len(v),len(models[0]),early[0])==(27,321,192,6)
            for date,row in sorted(per.items()):
                print("encounter",date,*[row[l] for l in range(len(LABELS))])
        print("early",label,*[early[l] for l in range(len(LABELS))])
        base = m.observed(models[0])
        for name,D in zip(LABELS,models,strict=True):
            O,E = m.observed(D),m.e_own(D)
            b = m.fit(D,m.FULL)
            gain = m.heldout(D)[0]
            if name=="original":
                if label=="all":
                    assert (O,round(E,6),round(exp(b[0]),6),round(gain,8))==(26,25.425056,1.114375,-.01003798)
                if label=="distinct":
                    assert (len(v),len(D),O,round(exp(b[0]),6))==(304,188,26,1.139283)
            kept = sum(u["xe"][0] and q["xe"][0] for u,q in zip(models[0],D,strict=True))
            print("fit",label,name,O,E,exp(b[0]),gain,"kept",kept,"new",O-kept,
                  "screen",kept*2>=base and E>=15,flush=True)
        return tags


def run(p1068,p737,p1056,data):
    mods = modules(p1068,p737,p1056)
    jr,mw,rs = mods
    recs = rs.load(data)
    assert len(recs)==33
    prefix = audio(rs,recs,data)
    all_rows = Cohort(mods,recs,prefix)
    tags = all_rows.score("all")
    (key,hits),(_,other) = tags.most_common(2)
    assert hits==11 and hits>other
    print("dominant",key,hits)
    all_rows.score("without",drop=key)
    distinct,gone = jr.distinct(recs)
    assert sum(gone.values())==78
    Cohort(mods,distinct,prefix).score("distinct")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
