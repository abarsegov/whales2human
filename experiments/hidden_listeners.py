"""Exact sensitivity of #1056's distinct-row deficit to hidden ordered splits."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations,product
from math import exp,prod
from pathlib import Path
import sys

PINS = {
    "remote_shortage.py":"6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3",
    "paired-opening.sha256":"db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
}


def load(source,p465,data):
    for name,digest in PINS.items():
        assert sha256((source/name).read_bytes()).hexdigest()==digest,name
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage as api
    oc = api.load_t465(p465.resolve())
    recs = api.load(data)
    distinct = {}
    for name,codas in recs.items():
        kept = {}
        for c in sorted(codas,key=lambda c:c["row"]):
            kept.setdefault(tuple(c["times"]),c)
        distinct[name] = sorted(kept.values(),key=lambda c:(c["times"][0],c["row"]))
    assert sum(len(recs[n])-len(distinct[n]) for n in recs)==78
    rows,dates,unknown,found = api.timelines(oc,distinct)
    assert len(dates)==len(found)==24
    calls = {c["line"]:c for group in distinct.values() for c in group}
    assert len(calls)==sum(map(len,distinct.values()))
    member = [r["line"] for r in rows if r["focal"]==1]
    assert len(member)==len(set(member))
    assert all(calls[i]["reliable"] for i in member)
    return Study(api,oc,rows,dates,unknown,{i:calls[i]["ipi"] for i in member})


def deficit(D):
    return sum((Fraction(sum(x[0] for x in X),len(X))-X[pos][0]
                for _,X,pos in D),Fraction())


def overlaps(rows):
    return sum(max(a["start"],b["start"])<min(a["last"],b["last"])
               for a,b in combinations(rows,2))


class Study:
    def __init__(self,api,oc,rows,dates,unknown,ipi):
        self.api,self.oc,self.dates,self.unknown,self.ipi = api,oc,dates,unknown,ipi
        self.tags = sorted(dates)
        self.rows = {k:[r for r in rows if r["tag"]==k] for k in self.tags}
        self.own = {k:sorted((r for r in group if r["focal"]==1),
                            key=lambda r:(ipi[r["line"]],r["line"]))
                    for k,group in self.rows.items()}
        self.parent = {k:0 for k in self.tags}

    def gap(self,k,n):
        g = self.own[k]
        return self.ipi[g[n]["line"]]-self.ipi[g[n-1]["line"]]

    def cuts(self,k,limit):
        return [n for n in range(limit,len(self.own[k])-limit+1) if self.gap(k,n)>0]

    def pair_count(self,k,n):
        g = self.own[k]
        return overlaps(g[:n])+overlaps(g[n:])

    def design(self,choice,mode,details=False):
        dates,starts,rows = {},{},[]
        for tag,n in sorted(choice.items()):
            g = self.own[tag]
            parts = [g] if not n else [g[:n],g[n:]]
            assigned = []
            for j,part in enumerate(parts):
                code = tag+"#"+str(j)
                assert code not in dates and part
                dates[code] = self.dates[tag]
                u = list(self.unknown[tag])
                lines = {r["line"] for r in part}
                for r in self.rows[tag]:
                    if r["focal"]==0 or r["line"] in lines:
                        rows.append(dict(r,tag=code))
                        if r["focal"]==1:
                            assigned.append(r["line"])
                    elif mode=="cue":
                        rows.append(dict(r,tag=code,focal=0))
                    elif mode=="censor":
                        u.append(r["start"])
                    else:
                        assert mode=="outside"
                starts[code] = sorted(u)
            assert sorted(assigned)==sorted(r["line"] for r in g)
        iv,_,ctx,_ = self.api.silences(self.oc,rows,dates,starts)
        others,own = self.api.clocks(self.oc,ctx)
        risk = self.oc.risk_sets(iv)
        assert all(iv[i]["tag"]==iv[h]["tag"] for i,R,t in risk for h in R)
        D = self.oc.design(iv,risk,others,own)
        assert abs(float(deficit(D))-(self.oc.e_own(D)-self.oc.observed(D)))<1e-10
        return (D,iv,ctx,own) if details else D

    def report(self,choice,mode,label,points=None):
        D = self.design(choice,mode)
        score,events = deficit(D),len(D)
        if points is not None:
            assert score==sum(points[k][i][0] for k,i in choice.items())
            assert events==sum(points[k][i][1] for k,i in choice.items())
        h = exp(self.oc.fit(D,self.oc.FULL)[0])
        observed = self.oc.observed(D)
        expected = self.oc.e_own(D)
        pairs = sum(self.pair_count(k,n) for k,n in choice.items())
        print("summary",label,mode,events,observed,expected,float(score),h,pairs,flush=True)
        print("choices",label,mode,{k:n for k,n in choice.items() if n})
        return events,observed,expected,h

    def bounds(self,limit):
        options = {k:[0]+self.cuts(k,limit) for k in self.tags}
        ready = sorted((k for k in self.tags if len(options[k])>1),key=lambda k:len(options[k]))
        biggest = dict(self.parent)
        for k in ready:
            biggest[k] = max(options[k][1:],key=lambda n:(self.gap(k,n),-abs(2*n-len(self.own[k])),-n))
        possible = [k for k in ready if self.pair_count(k,0) and
                    min(self.pair_count(k,z) for z in options[k])==0]
        print("family",limit,len(ready),prod(map(len,options.values())),
              "overlaps",sum(self.pair_count(k,0)>0 for k in self.tags),
              "splittable with overlaps",sum(self.pair_count(k,0)>0 for k in ready),
              "resolvable",len(possible),possible)
        for mode in ["outside","cue","censor"]:
            points = {}
            for k in self.tags:
                points[k] = {}
                for n in options[k]:
                    D = self.design({k:n},mode)
                    points[k][n] = (deficit(D),len(D))
            # Rebuild the entire product on two small parents, ignoring all others.
            sample = ready[:2]
            assert len(sample)==2
            values = []
            for pair in product(*(options[k] for k in sample)):
                trial = dict(zip(sample,pair,strict=True))
                D = self.design(trial,mode)
                assert deficit(D)==sum(points[k][z][0] for k,z in trial.items())
                values.append(deficit(D))
            for f in [min,max]:
                assert f(values)==sum(f(q[0] for q in points[k].values()) for k in sample)
            print("event bounds",limit,mode,*[sum(f(q[1] for q in opts.values())
                  for opts in points.values()) for f in [min,max]])
            for label,f in [("min",min),("max",max),("gap",None)]:
                choice = biggest if f is None else {
                    k:f(opts,key=lambda n:opts[n][0]) for k,opts in points.items()}
                self.report(choice,mode,label+str(limit),points)
                if label=="min":
                    for k in ready:
                        n = choice[k]
                        print("parent",limit,mode,k,n,points[k][0][1],float(points[k][0][0]),
                              points[k][n][1],float(points[k][n][0]))


def run(*paths):
    study = load(*paths)
    n,O,E,h = study.report(study.parent,"outside","base")
    assert (n,O,round(E,5),round(h,6))==(188,20,32.36333,.447693)
    for limit in (8,4):
        study.bounds(limit)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
