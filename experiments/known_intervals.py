"""Which part of the #737 unlike-or-unknown association is directly comparable?"""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from math import exp,sqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import join_selection as js

# Column 0 is all. Columns 1,2 are published split, 3 measured unlike,
# 4 unknown, 5 strictly near, 6 inclusive unlike, 7 inclusive unlike with >=4 clicks.
BACKGROUND = (8,9,10,11)


def clocks(entries):
    out = [[] for _ in range(8)]
    for t,near,far,missing,tie,n in entries:
        assert int(near)+far+missing==1
        for v,enabled in zip(out,[True,near,not near,far,missing,near and not tie,
                                   far or tie,(far or tie) and n>=4],strict=True):
            if enabled:
                v.append(t)
    return list(map(sorted,out))


def design(iv,rs,by_key,cov,window,key):
    out = []
    for i,R,e in rs:
        c = Counter()
        for j in R:
            k = iv[j][key]
            t = iv[j]["E"]+e
            z = tuple(int(bisect_right(a,t)>bisect_right(a,t-window)) for a in by_key[k])
            base = cov(k,t)
            assert z[0]==base[0] and z[2]==max(z[3],z[4]) and z[0]==max(z[1],z[2])
            x = z+base[1:]
            c[x] += 1
            if j==i:
                event = x
        out.append((iv[i]["date"],c,event))
    return out


def check(D,cols,native):
    for (d,c,x),(dn,cn,xn) in zip(D,native,strict=True):
        sub = Counter()
        for row,count in c.items():
            sub[tuple(row[k] for k in cols)] += count
        assert d==dn and sub==cn and tuple(x[k] for k in cols)==xn


def original(w,data):
    rows = w.load(data,w.manifest())
    dates = w.tag_dates(rows)
    flags = w.flag_duplicates(rows,dates)
    iv,_,ctx,_ = w.build(rows,dates,flags)
    risks = w.risk_sets(iv)
    assert (len(iv),len(risks))==(1002,959)
    lists,indices,n = {},{},Counter()
    for k,context in ctx.items():
        g = context["group"]
        ref = w.wearer_ipi_ref(g,flags)
        def like(r):
            return None if ref is None or r["ipi"] is None else abs(ref-r["ipi"])<=w.IPI_BAND
        entries = []
        for r in g:
            if r["focal"]!=0:
                continue
            a = like(r)
            tie = a is not None and abs(ref-r["ipi"])==w.IPI_BAND
            n["like" if a else "unlike" if a is False else "unknown"] += 1
            n["no reference"] += int(ref is None)
            n["no row pulse"] += int(r["ipi"] is None)
            n["both missing"] += int(ref is None and r["ipi"] is None)
            n["ties"] += int(tie)
            entries.append((r["start"],a is True,a is False,a is None,tie,r["n"]))
        indices[k] = clocks(entries)
        lists[k] = w.tag_lists(g,flags,like=like)
    print("counts S19A",dict(n),flush=True)
    D = design(iv,risks,indices,lambda k,t:w.covariates(t,lists[k]),w.ONW,"tag")
    check(D,(1,2)+BACKGROUND,w.design(iv,risks,lists,split=True))
    check(D,(0,)+BACKGROUND,w.design(iv,risks,lists))
    return D


def may(p737,p1056,p1059,data):
    m,iv,ctx,base,calls,groups = js.prepare(p737,p1056,p1059,data)
    lists,indices = {},{}
    for k,c in ctx.items():
        lists[k] = m.lists_for(c)
        events = []
        for r in m.other_rows(c["sheet"]):
            ident = k,r["line"]
            events.append((r["first"],ident in groups["near"],ident in groups["F"],
                           ident not in groups["R"],False,calls[ident]["n"]))
        indices[k] = clocks(events)
    D = design(iv,m.risk_sets(iv),indices,lambda k,t:m.covariates(t,*lists[k]),m.ONW,"stem")
    check(D,(0,)+BACKGROUND,[(r["date"],Counter(dict(zip(r["xs"],r["ms"],strict=True))),
                              r["xe"]) for r in base])
    return D


class Model:
    def __init__(self,w,D,cols):
        self.w,self.D,self.cols = w,D,cols
        self.dates = np.asarray([d for d,c,x in D])
        self.start = np.cumsum([0]+[len(c) for d,c,x in D[:-1]])
        self.index = np.repeat(np.arange(len(D)),[len(c) for d,c,x in D])
        self.mult = np.asarray([v for d,c,x in D for v in c.values()])
        self.X = np.array([row for d,c,x in D for row in c],dtype=float)[:,list(cols)].copy()
        self.Y = np.array([x for d,c,x in D],dtype=float)[:,list(cols)].copy()

    def evaluate(self,b):
        v = self.X@b
        a = np.maximum.reduceat(v,self.start)
        u = self.mult*np.exp(v-a[self.index])
        total = np.add.reduceat(u,self.start)
        lp = self.Y@b-a-np.log(total)
        return lp,u/total[self.index]

    def fit(self,hold=None,verify=False):
        train = np.ones(len(self.D),dtype=bool) if hold is None else self.dates!=hold
        p = len(self.cols)
        penalty = self.w.LAM*np.eye(p)
        b = np.zeros(p)
        for _ in range(50):
            lp,prob = self.evaluate(b)
            prob = prob*train[self.index]
            mu = np.add.reduceat(self.X*prob[:,None],self.start,axis=0)
            score = self.Y[train].sum(axis=0)-mu.sum(axis=0)-penalty@b
            if max(abs(score))<2e-8:
                break
            H = penalty+(self.X.T*prob)@self.X-mu.T@mu
            step = np.linalg.solve(H,score)
            def objective(b):
                return sum(self.evaluate(b)[0][train])-.5*(b@penalty@b)
            cur = objective(b)
            for h in range(30):
                if objective(b+step)>=cur-1e-10:
                    break
                step *= .5
            b += step
        else:
            raise RuntimeError("coefficient fit")
        if verify:
            native = self.w.fit([row for row,ok in zip(self.D,train) if ok],self.cols)
            err = max(abs(b-native))
            ll = np.array([value for day,value in self.w.logp(self.D,self.cols,native)])
            assert err<1e-6 and max(abs(ll-lp))<1e-5
            print("check",self.cols,hold,err,max(abs(ll-lp)),flush=True)
        return b,lp


def summarize(w,D,name):
    dates = sorted({d for d,c,x in D})
    print("sample",name,len(D),len(dates))
    pattern = Counter(tuple(x[j] for j in (1,3,4)) for d,c,x in D)
    print("pattern",name,sorted(pattern.items()))
    for j in range(8):
        print("class",name,j,w.observed(D,j),w.e_own(D,j))
    specs = [("all",(0,),0),("pooled",(1,2),2),("separate",(1,3,4),3),("single",(3,),3)]
    if name=="S19A":
        specs += [("boundary",(5,6,4),6),("inclusive",(6,),6),("four",(7,),7)]
    saved = {}
    for label,head,target in specs:
        full = head+BACKGROUND
        reduced = tuple(j for j in full if j!=target)
        for spec in (full,reduced):
            if spec not in saved:
                solver = Model(w,D,spec)
                saved[spec] = {day:solver.fit(day,day is None or
                    (label=="separate" and day==dates[0])) for day in [None,*dates]}
        fits = saved[full]
        b = fits[None][0]
        pos = full.index(target)
        est = b[pos]
        if name=="S19A" and label=="pooled":
            # #737 prints four decimals. 2.134990... displays as 2.1350
            # and only matches the prose 2.14 after a second rounding.
            assert f"{exp(b[0]):.4f}"=="2.7410" and f"{exp(b[1]):.4f}"=="2.1350"
            assert (w.observed(D,1),w.observed(D,2))==(108,160)
            assert (round(w.e_own(D,1),2),round(w.e_own(D,2),2))==(48.25,90.57)
        if name=="S04" and label in ("all","single"):
            assert round(exp(est),3)==(2.102 if label=="all" else 1.078)
        omit = np.array([fits[d][0][pos] for d in dates])
        gain = {}
        for d in dates:
            take = np.array([a==d for a,c,x in D])
            gain[d] = (fits[d][1]-saved[reduced][d][1])[take].mean()
        mean_gain = sum(gain[d] for d,c,x in D)/len(D)
        lo = hi = None
        if len(dates)>2:
            se = sqrt((len(dates)-1)*np.var(omit))
            lo,hi = exp(est-1.96*se),exp(est+1.96*se)
        passed = len(D)>=100 and w.e_own(D,target)>=15 and lo is not None and lo>1 and \
                 est>0 and min(omit)>0 and mean_gain>0
        print("model",name,label,*(exp(a) for a in b[:len(head)]),"interval",lo,hi,
              "gain",mean_gain,"dates",sum(x>0 for x in gain.values()),
              "range",exp(min(omit)),exp(max(omit)),bool(passed),flush=True)
        print("by-date",name,label,[(d,round(exp(x),6),round(float(gain[d]),7)) for d,x in zip(dates,omit)])


def run(p737,p1056,p1059,earlier,later):
    for f,code in [("wearer_join.py","072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804"),
                   ("wearer-join.sha256","7b07bddcec0cfb7e74529e5b94ae4e814f022725503e0b8a3ee8a38aa284a4c4")]:
        assert sha256((p737/f).read_bytes()).hexdigest()==code
    sys.path.insert(0,str(p737.resolve()))
    import wearer_join as w
    summarize(w,original(w,earlier),"S19A")
    summarize(w,may(p737,p1056,p1059,later),"S04")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
