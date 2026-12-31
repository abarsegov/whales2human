"""Held-encounter ablation of the companion sound history in T-5371."""
from collections import Counter
from hashlib import sha1
from pathlib import Path
from types import ModuleType
import random
import sys

import numpy as np


def reader(filename):
    source = Path(filename).read_bytes().replace(b"\r\n",b"\n")
    digest = sha1(b"blob "+str(len(source)).encode()+b"\0"+source).hexdigest()
    assert digest == "82b1913eab634c2a6f7e65a5e95389bc7341367d"
    # Load only the pinned data and design routines. The independent
    # Newton implementation below needs neither the author's fit nor SciPy.
    code = source.decode().split("def fit(")[0]
    code = "\n".join(s for s in code.splitlines() if not s.startswith("from scipy."))
    p = ModuleType("pursuit")
    sys.modules["pursuit"] = p
    exec(compile(code,"pinned reader","exec"),p.__dict__)
    return p


def raw_sound(track,stop):
    start = stop-480000
    times = [r.start for r in track.marks["BUZZ"] if start<=r.start<stop]
    first = max([start]+[min(stop,r.end) for r in track.marks["BUZZ"] if r.start<stop])
    def occupied(left):
        return sum(max(0,min(r.end,stop)-max(r.start,left)) for r in track.marks["RC"])/1000
    return [sum(t>=stop-120000 for t in times),len(times),int(len(times)>0),
            (stop-max(times or [start]))/1000,occupied(start),occupied(first)]


def design(p,tracks,shift=0):
    rows,excluded = p.cases(tracks,shift)
    assert len({tuple(r["key"]) for r in rows})==len(rows)
    for r in rows:
        day,a,b,t = r["key"]
        end = r["a_end"]-shift
        assert 20000<=t-end-shift<80000
        src,rec = tracks[a],tracks[b]
        assert len(r["x"])==29
        assert r["x"][13:19] == raw_sound(src,end)
        assert r["x"][19:25] == raw_sound(rec,t)
        first = min((v.start for v in rec.marks["BUZZ"] if t<=v.start<t+120000),default=None)
        train, = [x for x in rec.marks["RC"] if x.start<t<=x.end]
        assert (train.start,train.end)==(r["rc_start"],r["rc_end"])
        hit = train.end<t+120000 and first is not None and abs(first-train.end)<=1000
        assert hit==r["y"]
        r["any"] = int(first is not None)
        r["old"] = raw_sound(src,end-480000)
        assert r["old"]==p.acoustic(src,end-480000)
        span = src.overlapping(end-960000,end)
        r["covered"] = bool(span) and all(x.baseline and not x.sonar for x in span)
    return rows,len(excluded)


def weights(rows):
    counts = Counter(tuple(r["key"][:3]) for r in rows)
    pairs = Counter(k[0] for k in counts)
    return np.array([1/(len(pairs)*pairs[d]*counts[d,a,b]) for d,a,b,t in
                     (r["key"] for r in rows)])


def standard(x,train,w):
    center = w@x[train]
    sd = np.sqrt(w@((x[train]-center)**2))
    keep = np.ptp(x[train],axis=0)>0
    z = np.zeros_like(x)
    z[:,keep] = (x[:,keep]-center[keep])/sd[keep]
    return z


def newton(x,y,train,w):
    assert len(set(y[train]))==2
    z = x[train]
    beta = np.zeros(z.shape[1])
    lam = .1*np.eye(len(beta))
    lam[0,0] = 0
    for _ in range(40):
        mu = 1/(1+np.exp(-z@beta))
        grad = z.T@(w*(mu-y[train]))+lam@beta
        if max(abs(grad))<1e-12:
            break
        hess = z.T@(z*(w*mu*(1-mu))[:,None])+lam
        beta -= np.linalg.solve(hess,grad)
    else:
        raise ArithmeticError("Newton convergence failed")
    return np.clip(1/(1+np.exp(-x[~train]@beta)),.01,.99)


def scores(p,rows,names=("M0","M1"),outcome="y"):
    d = np.array([r["key"][0] for r in rows])
    y = np.array([r[outcome] for r in rows])
    raw = np.array([r["x"] for r in rows],float)
    old = np.array([r["old"] for r in rows],float)
    cue = np.array([[r["cue"]] for r in rows],float)
    assert p.SQUARES==(1,2,3,6,7,8,25)
    groups = sorted(set(d))
    ll,br = [],[]
    for day in groups:
        train = d!=day
        learn = [r for r,ok in zip(rows,train) if ok]
        test = [r for r,ok in zip(rows,train) if not ok]
        w,wt = weights(learn),weights(test)
        assert np.array_equal(w,p.weights(learn)) and np.array_equal(wt,p.weights(test))
        z = standard(raw,train,w)
        sq = standard(z[:,p.SQUARES]**2,train,w)
        base = np.c_[np.ones(len(y)),z[:,:13],z[:,19:],sq]
        full = np.c_[base,z[:,13:19]]
        matrices = {"M0":base,"M1":full,"ascent":np.c_[full,standard(cue,train,w)],
                    "stale":np.c_[base,standard(old,train,w)]}
        q = np.column_stack([newton(matrices[n],y,train,w) for n in names])
        target = y[~train,None]
        ll.append(-wt@(target*np.log(q)+(1-target)*np.log1p(-q)))
        br.append(wt@((q-target)**2))
    return groups,np.array(ll),np.array(br)


def show(arr):
    return " ".join(f"{v:.9f}" for v in arr)


def gains(table):
    return table[:,0]-table[:,1]


def interval(deltas):
    r = random.Random(20261231)
    n = len(deltas)
    draws = [sum(deltas[r.randrange(n)] for j in range(n))/n for _ in range(10000)]
    return np.sort(draws)[[249,9749]]


def main(script):
    p = reader(script)
    tracks,_ = p.load()
    rows,ex = design(p,tracks)
    n = len(rows)
    n_train = len({(r["key"][2],r["rc_start"]) for r in rows})
    directions = len({tuple(r["key"][1:3]) for r in rows})
    print("decisions positive dates directions trains excluded",n,sum(r["y"] for r in rows),
          len(p.GROUPS),directions,n_train,ex)
    assert (n,sum(r["y"] for r in rows),len(p.GROUPS),directions,n_train,ex)==(
        484,230,6,13,435,11743)
    days,ll,br = scores(p,rows,("M0","M1","ascent"))
    assert len(days)==6
    assert [round(v,6) for v in ll.mean(axis=0)[1:]]==[.656983,.657641]
    assert [round(v,6) for v in br.mean(axis=0)[1:]]==[.232324,.232645]
    print("log M0 M1 ascent",show(ll.mean(axis=0)))
    print("Brier M0 M1 ascent",show(br.mean(axis=0)))
    delta = gains(ll)
    ci = interval(delta)
    print("log gain and interval Brier gain",show([delta.mean(),*ci,gains(br).mean()]))
    deleted = []
    for k,day in enumerate(days):
        keep = [r for r in rows if r["key"][0]!=day]
        gone = gains(scores(p,keep)[1]).mean()
        deleted.append(gone)
        print("date log pair gain Brier gain deleted",day,
              show([*ll[k,:2],delta[k],gains(br)[k],gone]))
    passed = (delta.mean()>=.005 and ci[0]>0 and sum(delta>0)>=5 and
              gains(br).mean()>0 and min(deleted)>0)
    print("primary",bool(passed))
    for key in ("covered","even","strict","minus","plus","any"):
        if key in ("covered","even","strict"):
            subset = [r for r in rows if r[key]]
        elif key in ("minus","plus"):
            subset = design(p,tracks,15000 if key=="plus" else -15000)[0]
        else:
            subset = rows
        names = ("M0","M1","stale") if key=="covered" else ("M0","M1")
        outcome = "any" if key=="any" else "y"
        groups,log,err = scores(p,subset,names,outcome)
        now = log.mean(axis=0)
        gap = gains(log)
        print(key,len(subset),sum(r[outcome] for r in subset),len(groups),"loss",show(now),
              "log gain lo hi Brier gain",show([gap.mean(),*interval(gap),gains(err).mean()]))
        if key!="any":
            passed = passed and len(groups)==6 and gap.mean()>0
        if key=="covered":
            print("stale minus M1",show([now[2]-now[1]]))
            passed = passed and now[2]>now[1]
    print("all gates",bool(passed))


if __name__=="__main__":
    main(*sys.argv[1:])
