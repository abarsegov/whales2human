"""Apply #1000's early-return forecast to decision times without requiring a return."""
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0,str(Path(__file__).resolve().parent))
import early_waits as ew


@dataclass
class Trial:
    pause: tuple
    t: int
    history: tuple
    cues: bool
    event: bool

    @property
    def key(self):
        return self.pause,self.t


def pack(out):
    index = {r.key:r for r in out}
    assert len(index)==len(out)
    return index


def enroll(m,rows,bad,sensor):
    # One tag in retag.csv, one workbook for May.
    by_rec = defaultdict(list)
    for r in rows:
        by_rec[r.rec].append(r)
    unsafe = [r for r in rows if r.line in bad]
    books = []
    for rec,seq in by_rec.items():
        seq.sort(key=lambda r:(r.start,r.line))
        cuts = [0]+[i for i in range(1,len(seq)) if seq[i].start-seq[i-1].start>30*m.S]+[len(seq)]
        books.extend(seq[i:j] for i,j in zip(cuts,cuts[1:]))
    B,S = m.BIN,m.S
    for block in books:
        own = [r for r in block if r.focal=="1.0"]
        safe = [r.start for r in own if r.line not in bad]
        other = [r for r in block if r.focal=="0.0" and r.line not in bad]
        starts = [r.start for r in other]
        for a,b in zip(own,own[1:]):
            pace = b.start-a.start
            if pace>30*S or a.end>=b.start or not a.complete or not b.complete:
                continue
            if a.line in bad or b.line in bad:
                continue
            rest = [r.start for r in own if r.start>b.start]
            foreign = [r.start for r in rows if r.rec!=b.rec and r.focal=="1.0" and r.start>=b.start]
            guard = (m.RELEASE.get(b.tag,10**12)-30)*S
            danger = [r.start for r in unsafe if r.end>=a.start]+foreign
            first_risk = min(danger,default=10**22)
            for t in range(b.start+B,b.start+pace,B):
                if t<b.end+S:
                    continue
                if t+B>b.start+pace-B or t+B>=guard or first_risk<t:
                    break
                if any(x<t for x in rest):
                    break
                result = m.forecast(a,b,t,other,starts,safe,sensor,{},None)
                if result is None:
                    break
                history,cues,_,_ = result
                # Check the two endpoints directly on integer timestamps.
                assert t>=b.end+S and t-b.start<=pace-2*B and (t-b.start)%B==0
                target = any(t<=x<t+B for x in rest)
                assert target == (min(rest,default=10**22)-t in range(B))
                assert bool(cues) == any(S//5<=t-x<=4*S//5 for x in starts)
                assert not any(r.start<t and r.end>=a.start for r in unsafe)
                yield Trial((b.rec,b.line),t,history,bool(cues),target),first_risk>t+B
                if target:
                    break


def build(m,may,root):
    original,terminal,_ = ew.inputs(m,may,root)
    data = {name:defaultdict(list) for name in ("old","add","all","safe")}
    for day,blocks in original.items():
        prior = [Trial((s.b.rec,s.b.line),s.t,s.history,bool(s.cues),s.event)
                 for s in m.flatten(blocks)]
        data["old"][day] = prior
        data["add"][day] = prior.copy()
    links = []
    calls,bad = m.inventory(m.read(root),links)
    bad = bad - m.counterparts(links).keys()
    may_calls,danger,_ = may.sheets(root)
    def add(day,rows,unsafe,sensor):
        for s,ok in enroll(m,rows,unsafe,sensor):
            data["all"][day].append(s)
            if ok:
                data["safe"][day].append(s)
    for day in m.DEV+m.LATER:
        add(day,[r for r in calls if r.tag==day],bad,m.motion(root,day))
    for rec,rows in may_calls.items():
        add(rec[2:5],rows,danger[rec],lambda t: ())
    for day in original:
        safe = pack(data["safe"][day])
        all_steps = pack(data["all"][day])
        assert safe.keys()<=all_steps.keys()
        for (rec,_,line),path in terminal[day]:
            match = sorted([v for v in safe.values() if v.pause==(rec,line)],key=lambda s:s.t)
            assert len(path)==len(match)
            for v,(h,c,_) in zip(match,path,strict=True):
                assert not v.event and h==v.history and c==v.cues
                data["add"][day].append(v)
        old = pack(data["old"][day])
        for typ in ("all","safe","add"):
            new = pack(data[typ][day])
            for key in old.keys() & new.keys():
                assert old[key]==new[key]
    return data


def fit(m,steps,size):
    par = m.train(steps,size)
    mu,sd,beta,boost = par
    z = np.array([s.history[:size] for s in steps])
    z = np.column_stack([np.ones(len(z)),(z-mu)/sd])
    y = np.array([s.event for s in steps],float)
    f = np.array([s.cues for s in steps],bool)
    assert np.max(abs(z.T@(expit(z@beta)-y)+5*np.r_[0,beta[1:]]))<1e-5
    score = (y[f]-expit(z[f]@beta+boost)).sum()-5*boost
    assert (boost==0 and score<=1e-8) or (boost>0 and abs(score)<1e-8)
    return par


def count(steps):
    return [len({s.pause for s in steps}),len(steps),sum(s.event for s in steps),
            len({s.pause for s in steps if s.cues}),sum(s.cues for s in steps),
            sum(s.cues and s.event for s in steps)]


def score(m,data):
    print("version date : pauses steps hits cued_pauses flagged cued_hits : added : lost : fixed refit on_old on_extra omit061b")
    cache = {}
    for panel,dates in ew.ORIGINAL.items():
        size = 10 if panel=="may" else 13
        for name in ("old","add","all","safe"):
            rows,totals = [],[]
            for d,n,expected in dates:
                old = pack(data["old"][d])
                steps = data[name][d]
                current = pack(steps)
                added = [s for k,s in current.items() if k not in old]
                lost = [s for k,s in old.items() if k not in current]
                counts = count(steps)+count(added)+count(lost)
                totals.append(counts)
                orig = np.array([s.key in old for s in steps])
                denom = counts[0]
                def calc(which,drop):
                    train = tuple(k for k in m.DEV if k!=d and k!=drop)
                    key = which,train,size
                    if key not in cache:
                        cache[key] = fit(m,[s for k in train for s in data[which][k]],size)
                    return ew.gain_rows(*cache[key],[s.history for s in steps],
                                        [s.cues for s in steps],[s.event for s in steps])/denom
                refit = calc(name,None)
                values = [calc("old",None).sum(), refit.sum(), refit[orig].sum(), refit[~orig].sum(),
                          np.nan if d=="061b" else calc(name,"061b").sum()]
                assert abs(values[1]-values[2]-values[3])<1e-10
                if name=="old":
                    assert denom==n and abs(values[1]-expected)<.0000051
                rows.append(values)
                print(name,d,*counts,*(f"{x:+.8f}" for x in values))
            means = np.nanmean(rows,axis=0)
            sums = np.sum(totals,axis=0)
            if name=="old":
                assert list(sums[:6])==ew.TOTAL[panel][:6]
            if name=="add":
                full = {"dev":.00423982,"later":.01200080,"may":.03024642}
                assert abs(means[0]-full[panel])<1e-8
            gains = np.array(rows)[:,1]
            delete = (gains.sum()-gains)/(len(gains)-1)
            print("TOTAL",name,panel,*sums,"cue_dates",sum(c[3]>0 for c in totals),
                  "fixed refit old extra omit061b min_del max_del",
                  *(f"{x:+.8f}" for x in [*means,delete.min(),delete.max()]),flush=True)


def run(folder,*paths):
    for name,digest in ew.PIN.items():
        if sha256((folder/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    sys.path.insert(0,str(folder.resolve()))
    import join_advance as m
    import join_may as may
    with redirect_stdout(StringIO()):
        data = build(m,may,ew.Inputs(*paths))
    score(m,data)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
