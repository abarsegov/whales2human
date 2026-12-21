"""Attribute the #1059 estimate change to disjoint updates of the set of eligible cue ends."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations,permutations,product
import math
from pathlib import Path
import random
import sys

import numpy as np
import xlrd


def prepare(p1059,p738,p465,p1056,data):
    if sha256((p1059/"audio_caller_check.py").read_bytes()).hexdigest()!="451fd90dc8ec41cfdc36510b7339792cbe0c804518fab23ad851b66d0742c880":
        raise ValueError("unexpected #1059 scorer")
    sys.path.insert(0,str(p1059.resolve()))
    import audio_caller_check as aa
    aa.m = aa.pinned(p738.resolve(),"own_cycle_2018",aa.T738)
    for name in ["inputs.sha256","sensor-shape.sha256"]:
        assert (p738/name).read_bytes()==(p1059/name).read_bytes()
    aa.oc = aa.m.load_t465(p465.resolve())
    aa.rs = aa.pinned(p1056.resolve(),"remote_shortage",aa.T1056)
    sample,clip_of,iv,ctx,oth,own = aa.cohort(data)
    audio = aa.audio(data/"S04",sample,clip_of)
    ws = {r["line"]:r["ipi"] for r in sample}
    near,old = aa.gate(ctx,clip_of,audio,ws)
    refs = {}
    for tag,clip in aa.m.CLIPS:
        book = data/"S04"/f"{tag}_Coda_{clip}.xls"
        sheet = xlrd.open_workbook(str(book)).sheet_by_index(0)
        marks = [i for i in range(1,sheet.nrows) if sum(x!="" for x in sheet.row_values(i)[4:])>=2]
        group = [r["line"] for r in sample if clip_of[r["line"]]==(tag,clip)]
        for line,i in zip(group,marks,strict=True):
            refs[line] = (tag,clip,i+1)
    for label,mask,expected in [
        ("audio",near,(23,22.479974,.936875,.635473,1.381229)),
        ("sheet",old,(20,27.502119,.644397,.510207,.813880))]:
        result = aa.show(label,iv,clip_of,aa.cue_model(ctx,oth,own,mask))
        assert tuple(map(float,result))==expected
    return aa,clip_of,iv,ctx,oth,own,audio,set.union(*near.values()),set.union(*old.values()),refs


class Cohort:
    def __init__(self,pins):
        aa,self.clip,self.iv,self.ctx,self.oth,self.own,self.audio,self.a,self.w,self.refs = pins
        self.aa = aa
        self.oc = aa.oc
        self.rows = {r["line"]:r for c in self.ctx.values() for r in c["group"]
                     if r["focal"]==0 and r["complete"]}
        self.other = set(self.rows)
        self.unreliable = {i for i in self.other if self.audio[i] is None}
        self.groups = {"A":self.a-self.w,"R":self.w-self.a-self.unreliable,
                       "U":(self.w-self.a)&self.unreliable}
        assert (len(self.other),len(self.unreliable),len(self.a),len(self.w),len(self.a&self.w))==(241,71,125,99,82)
        assert not self.a&self.unreliable
        print("sets",{k:len(v) for k,v in self.groups.items()})

    def build(self,dropped):
        mask = {tag:{i for i in dropped if self.rows[i]["tag"]==tag} for tag in self.ctx}
        return self.aa.cue_model(self.ctx,self.oth,self.own,mask)

    def estimate(self,dropped,iv=None,direct=False):
        if iv is None:
            iv = self.iv
        D = self.build(dropped)(iv)
        if direct:
            per = defaultdict(list)
            for i in self.other-dropped:
                per[self.rows[i]["tag"]].append(self.rows[i]["end"])
            for (i,risk,t),(_,X,j) in zip(self.oc.risk_sets(iv),D,strict=True):
                assert risk[j]==i
                for k,x in zip(risk,X,strict=True):
                    now = iv[k]["E"]+t
                    assert x[0]==any(0<=now-e<self.oc.CUE for e in per[iv[k]["tag"]])
        var = any(len({x[0] for x in X})>1 for _,X,_ in D)
        beta = self.oc.fit(D,self.aa.WHICH)[0] if var else None
        return len(D),self.oc.observed(D),self.oc.e_own(D),beta

    def corners(self):
        scores = {}
        for n in range(4):
            for keys in combinations("ARU",n):
                mask = self.w.copy()
                for key in keys:
                    mask ^= self.groups[key]
                n_ev,O,E,b = self.estimate(mask,direct=True)
                assert n_ev==234 and b is not None
                scores[frozenset(keys)] = np.array([O,E,b])
                print("corner","".join(keys) or "W",len(mask),O,E,b,math.exp(b),flush=True)
        pieces = defaultdict(list)
        for order in permutations("ARU"):
            at = frozenset()
            for key in order:
                new = at|{key}
                pieces[key].append(scores[new]-scores[at])
                at = new
        parts = {key:np.mean(v,axis=0) for key,v in pieces.items()}
        diff = scores[frozenset("ARU")]-scores[frozenset()]
        assert abs(sum(x[0] for x in parts.values())-diff[0])<1e-12
        assert np.max(abs(sum(parts.values())-diff))<1e-9
        for k,row in parts.items():
            print("share",k,*row,row[2]/diff[2])

    def influence(self):
        hrs = []
        for i in sorted(self.a^self.w):
            _,O,E,b = self.estimate(self.a^{i})
            h = math.exp(b)
            hrs.append(h)
            print("single",next(k for k,v in self.groups.items() if i in v),*self.refs[i],O,E,h)
        print("influence",len(hrs),min(hrs),max(hrs),sum(h<.90 for h in hrs))
        for name,fn in [("clip",lambda r:self.clip[r["line"]]),("tag",lambda r:r["tag"]),
                        ("date",lambda r:r["date"])]:
            for key in sorted(set(map(fn,self.iv))):
                v = [r for r in self.iv if fn(r)!=key]
                def point(mask):
                    n,O,E,b = self.estimate(mask,v)
                    state = ("no cue variation" if b is None else
                             "no exposed starts" if O==0 else "all exposed" if O==n else "mixed")
                    return (n,O,round(E,5),math.exp(b) if b is not None else None,state)
                print("leave",name,key,point(self.w),point(self.a),flush=True)

    def control(self,size):
        bins = defaultdict(list)
        for i in sorted(self.other-self.w-self.unreliable):
            key = (*self.clip[i],self.rows[i]["n"] if size else 0)
            bins[key].append(i)
        strata = []
        for k,v in sorted(bins.items()):
            n = len(self.a.intersection(v))
            strata.append((v,n))
        fixed = self.a&self.w
        assert sum(n for v,n in strata)==len(self.groups["A"])
        space = math.prod(math.comb(len(v),n) for v,n in strata)
        flexible = sum(len(v) for v,n in strata if 0<n<len(v))
        _,_,_,observed = self.estimate(self.a)
        rng = random.Random(10592026)
        if space<=999:
            schedules = product(*(combinations(v,n) for v,n in strata))
            adjust = 0
        else:
            schedules = ([rng.sample(v,n) for v,n in strata] for _ in range(999))
            adjust = 1
        fits = []
        for j,chosen in enumerate(schedules):
            drop = fixed.union(*chosen)
            assert len(drop)==len(self.a)
            _,_,_,b = self.estimate(drop,direct=j in (0,498,998))
            assert b is not None
            fits.append(b)
        assert len(fits)==min(space,999)
        p = (sum(b>=observed for b in fits)+adjust)/(len(fits)+adjust)
        quantiles = np.percentile(fits,[2.5,50,97.5])
        print("control",size,space,flexible,len(fits),quantiles,np.exp(quantiles),
              p,space>=20,flush=True)


def run(*paths):
    c = Cohort(prepare(*paths))
    c.corners()
    c.influence()
    c.control(False)
    c.control(True)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
