"""Retain #737 listener labels and test #1056-style selection of cue onsets."""
from bisect import bisect_right
from collections import Counter,defaultdict
from hashlib import sha256
from math import comb,exp,log,prod
from pathlib import Path
from random import Random
from statistics import median
import sys

import numpy as np


def prepare(p737,p1056,p1059,data):
    for path,want in [
        (p737/"may_wearer_join.py","410b94fa4df1ff2d9afd832079402e4ed6a2e4ef9bca0e7fb16c2d6b06c013ff"),
        (p737/"inputs.sha256","1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b"),
        (p1056/"remote_shortage.py","6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"),
        (p1059/"may-audio.sha256","79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86")]:
        assert sha256(path.read_bytes()).hexdigest()==want,path
    sys.path[:0] = [str(p737.resolve()),str(p1056.resolve())]
    import may_wearer_join as mw
    import remote_shortage as rs
    sheets = mw.load_s04(data)
    prep,acc = mw.prepare(sheets)
    iv,_,ctx = mw.build(prep)
    assert (len(prep),acc["sheets_no_roles"],len(iv),len(mw.risk_sets(iv)))==(27,8,258,248)
    D = mw.make_design(iv,ctx)
    b = mw.fit(D,mw.FULL)[0]
    g = mw.heldout(D)[0]
    print("reference",len(iv),len(D),mw.observed(D),mw.e_own(D),exp(b),g,flush=True)
    assert (mw.observed(D),round(mw.e_own(D),8),round(exp(b),2),round(g,8))==(53,28.14111010,2.10,.02745914)
    digests = {name:d for d,name in map(str.split,(p1059/"may-audio.sha256").read_text().splitlines())}
    calls,wear,clips = {},defaultdict(list),{}
    for s in prep:
        if not s["roles"]:
            continue
        stem,tag = s["stem"],s["tag"]
        clips[stem] = tag
        name = "S04/"+stem+".flac"
        assert rs.sha256(data/name)==digests[name]
        y,rate = rs.prep(data/name)
        for r in s["rows"]:
            seconds = list(map(float,r["times"]))
            assert len(seconds)>=2
            c = rs.coda(y,rate,seconds)
            if r["focal"]==1:
                if c["reliable"]:
                    wear[tag].append((stem,c["ipi"]))
            else:
                calls[stem,r["line"]] = c
    signature = {}
    for stem,tag in clips.items():
        other = [i for file,i in wear[tag] if file!=stem]
        signature[stem] = median(other) if len(other)>=10 else None
    assert len(clips)==19
    reliable = {i for i,c in calls.items() if c["reliable"]}
    far = {i for i,c in calls.items() if signature[i[0]] is not None
           and rs.role(c,signature[i[0]],rs.PRIMARY[2])=="cue"}
    near = {i for i in reliable if signature[i[0]] is not None and i not in far}
    assert len(calls)==241 and len(reliable)==170 and far<=reliable
    groups = {"all":set(calls),"four":{i for i,c in calls.items() if c["n"]>=4},
              "R":reliable,"F":far,"near":near}
    print("coverage",{k:len(v) for k,v in groups.items()},"missing signatures",
          sorted(k for k,v in signature.items() if v is None),flush=True)
    return mw,iv,ctx,D,calls,groups


class Join:
    def __init__(self,inputs):
        self.m,self.iv,self.ctx,self.original,self.calls,self.groups = inputs
        self.L = {k:self.m.lists_for(c) for k,c in self.ctx.items()}
        self.keys = sorted(self.calls)
        self.rows = defaultdict(list)
        for stem,c in self.ctx.items():
            for r in self.m.other_rows(c["sheet"]):
                self.rows[stem].append((r["first"],(stem,r["line"])))
        assert sorted(i for t in self.rows.values() for z,i in t)==self.keys
        # Store the exact set of possible cue rows at each point in each risk set.
        # Keep every risk-set row, independently of the pinned compression.
        self.X,self.event,self.start,self.mult = [],[],[],[]
        self.iy = {a:i for i,a in enumerate(self.keys)}
        self.hit,self.col = [],[]
        for i,R,e in self.m.risk_sets(self.iv):
            self.start.append(len(self.X))
            for j in R:
                v = self.iv[j]
                t,stem = v["E"]+e,v["stem"]
                x = self.m.covariates(t,*self.L[stem])
                eligible = tuple(a for f,a in self.rows[stem] if t-1<f<=t)
                assert x[0]==bool(eligible)
                pos = len(self.X)
                self.X.append(x)
                self.mult.append(1)
                for a in eligible:
                    self.hit.append(pos)
                    self.col.append(self.iy[a])
                if i==j:
                    self.event.append(pos)
        self.start = np.array(self.start)
        self.X = np.array(self.X,dtype=float)
        self.event = np.array(self.event)
        self.mult = np.array(self.mult)
        self.owner = np.repeat(np.arange(len(self.start)),np.diff(np.r_[self.start,len(self.X)]))
        assert len(self.event)==len(self.original)

    def design(self,keep,whole=False):
        on = {k:sorted(t for t,a in rows if a in keep) for k,rows in self.rows.items()}
        if whole:
            L = {k:(on.get(k,[]),sorted(r["last"] for r in self.m.other_rows(c["sheet"])
                   if (k,r["line"]) in keep and not r["unknown"]),self.L[k][2])
                 for k,c in self.ctx.items()}
            return self.m.design(self.iv,self.m.risk_sets(self.iv),L)
        D = []
        for i,R,e in self.m.risk_sets(self.iv):
            cnt = Counter()
            for j in R:
                v = self.iv[j]
                t,k = v["E"]+e,v["stem"]
                f = on[k]
                z = int(bisect_right(f,t)>bisect_right(f,t-1))
                x = (z,*self.m.covariates(t,*self.L[k])[1:])
                cnt[x] += 1
                if i==j:
                    xe = x
            D.append(dict(tag=self.iv[i]["tag"],date=self.iv[i]["date"],xe=xe,
                          xs=list(cnt),ms=list(cnt.values()),n=len(R)))
        return D

    def rapid(self,keep):
        X = self.X.copy()
        chosen = np.array([int(i in keep) for i in self.keys])
        hits = np.bincount(self.hit,weights=chosen[self.col],minlength=len(X))
        X[:,0] = hits>0
        y = X[self.event].sum(axis=0)
        z = np.add.reduceat(self.mult*X[:,0],self.start)
        den = np.add.reduceat(self.mult,self.start)
        b = np.zeros(X.shape[1])
        ridge = self.m.LAM*np.eye(len(b))
        for iteration in range(50):
            v = X@b
            w = self.mult*np.exp(v-np.maximum.reduceat(v,self.start)[self.owner])
            p = w/np.add.reduceat(w,self.start)[self.owner]
            mu = np.add.reduceat(X*p[:,None],self.start,axis=0)
            H = ridge+(X.T*p)@X-mu.T@mu
            score = y-mu.sum(axis=0)-ridge@b
            if max(abs(score))<2e-9:
                return b,y[0],sum(z/den)
            b += np.linalg.solve(H,score)
        raise RuntimeError("no convergence")

    def compare(self,D,b,quick):
        v,O,E = quick
        assert max(abs(v-b))<1e-7 and O==self.m.observed(D)
        assert abs(E-self.m.e_own(D))<1e-9

    def fits(self):
        m = self.m
        full = {}
        for label in [*self.groups,"F-history"]:
            keep = self.groups[label.split("-")[0]]
            D = self.design(keep,label=="F-history")
            if label=="all":
                assert D==self.original
            b = m.fit(D,m.FULL)
            if label!="F-history":
                self.compare(D,b,self.rapid(keep))
            O,E = m.observed(D),m.e_own(D)
            gain,dates = m.heldout(D)
            interval = tuple(map(exp,m.profile_ci(D,b)))
            print("fit",label,O,E,exp(b[0]),interval,gain,dates,"support",len(D)>=100 and E>=15,flush=True)
            full[label] = b[0]
            for col in ["date","tag"]:
                for k in sorted({x[col] for x in D}):
                    sub = [x for x in D if (x[col]==k)==(col=="date")]
                    assert len(sub)>0
                    print("slice",label,col,k,len(sub),m.observed(sub),m.e_own(sub),
                          exp(m.fit(sub,m.FULL)[0]))
        for k in ["four","R","F","near","F-history"]:
            print("attenuation",k,(full["all"]-full[k])/(full["all"]-log(1.114375)),flush=True)
        return self.rapid(self.groups["F"])[0][0]

    def placements(self,match_n,observed):
        strata = defaultdict(list)
        for a in sorted(self.groups["R"]):
            strata[a[0],self.calls[a]["n"] if match_n else 0].append(a)
        bins = [(v,len(set(v)&self.groups["F"])) for k,v in sorted(strata.items())]
        space = prod(comb(len(v),n) for v,n in bins)
        movable = sum(len(v) for v,n in bins if 0<n<len(v))
        rng = Random(10682026)
        fits = []
        for j in range(999):
            keep = {a for v,n in bins for a in rng.sample(v,n)}
            assert len(keep)==len(self.groups["F"])
            quick = self.rapid(keep)
            if j in (0,499,998):
                D = self.design(keep)
                self.compare(D,self.m.fit(D,self.m.FULL),quick)
            fits.append(quick[0][0])
        low = sum(x<=observed+1e-10 for x in fits)
        print("control",match_n,space,movable,np.exp(np.percentile(fits,[2.5,50,97.5])),
              low,(1+low)/1000,space>=20,flush=True)


def run(*paths):
    j = Join(prepare(*paths))
    observed = j.fits()
    j.placements(False,observed)
    j.placements(True,observed)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
