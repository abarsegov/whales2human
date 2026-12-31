"""Sensitivity of T-1469's pace forecast to receiver deadlines."""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import importlib.util
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("deadline",Path(__file__).with_name("deadline.py"))
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


def streams():
    tracks = defaultdict(list)
    for r in d.table("clicks"):
        key = d.segment(r),int(r["tid"])
        ref = d.ticks(r["t_rel_s"])
        latest = max(ref+d.ticks(r["tau_"+k+"_ms"],2) for k in "ABCD" if r["tau_"+k+"_ms"])
        tracks[key].append((ref,latest))
    assert sum(map(len,tracks.values()))==10674
    return {k:sorted(v) for k,v in tracks.items()}


def measure(z,lo):
    # Count contributions window by window, using the original reference
    # sequence. Deleting a late click and bridging its neighbors is forbidden.
    ts = np.array([k for k,_ in z])/2000
    delta = np.diff(ts)
    start = lo/2000
    mask = ((ts[1:]>=start)&(ts[1:]<start+10)&(ts[:-1]>=start-2)
            &(delta>=.25)&(delta<=2))
    ix = set(map(int,np.flatnonzero(mask)))
    direct = {i for i,((a,_),(b,_)) in enumerate(zip(z,z[1:]))
              if lo<=b<lo+20000 and a>=lo-4000 and 500<=b-a<=4000}
    assert len(ix)>=3
    latest = max(max(z[i][1],z[i+1][1]) for i in ix|direct)
    return float(np.log(np.median(delta[mask]))),latest,len(ix^direct)


def panel():
    obs = d.cases()
    tracks = streams()
    records = []
    changed = 0
    peak = 0.
    for r in d.table("rows"):
        if r["causal_verified"]!="1":
            continue
        group,cut = d.segment(r),d.ticks(r["t0_rel"])
        a,b = int(r["tid_a"]),int(r["tid_b"])
        date,late,dist,options = obs[group,cut,a,b]
        z = [measure(tracks[group,i],cut+s*2000) for i,s in
             ((a,-20),(a,-10),(b,-20),(b,-10),(b,4))]
        changed += sum(item[2] for item in z)
        a1,a2,b1,b2,b3 = [q[0] for q in z]
        da = min(.5,max(-.5,a2-a1))
        expected = [a1,a2,b1,b2,b3,b2-b1,a2-a1,da,b3-b2]
        keys = ("a1","a2","b1","b2","b3","db_prev","da_raw","da","y")
        mismatch = max(abs(x-float(r[k])) for k,x in zip(keys,expected))
        peak = max(peak,mismatch)
        assert mismatch<1e-7
        pace = max(w[1] for w in z[:4])-cut
        loc = d.wait(options[0],True)
        exact = loc==0
        records.append((date,[float(r[k]) for k in ("b2","db_prev","da","y")],
                        [True,exact,pace<0,exact and pace<0,
                         exact and pace<0 and late<0,
                         loc is not None and loc<=4000 and pace<4000]))
    print("max_feature_error",f"{peak:.3g}","tick disagreements",changed)
    dates,values,subsets = map(np.asarray,zip(*records))
    assert len(dates)==140 and sum(subsets[:,1])==122
    return dates,values,subsets.T


def weights(dates):
    ns = Counter(dates)
    return np.array([min(ns[k],10)/ns[k] for k in dates])


def fit(dates,values):
    groups = sorted(set(dates))
    assert len(groups)>=2
    preds = np.zeros((len(dates),2))
    slopes = {}
    y = values[:,3]
    for day in groups:
        test = dates==day
        train = ~test
        w = weights(dates[train])
        w /= w.mean()
        for j,n in enumerate((2,3)):
            raw = values[:,:n]
            mean = np.average(raw[train],weights=w,axis=0)
            sd = np.maximum(np.sqrt(np.average((raw[train]-mean)**2,weights=w,axis=0)),1e-8)
            x = np.column_stack([np.ones(len(dates)),(raw-mean)/sd])
            ridge = np.diag([0.]+[20.]*n)
            theta = np.linalg.solve(x[train].T@(w[:,None]*x[train])+ridge,
                                    x[train].T@(w*y[train]))
            # Independent augmented design with the slope penalty as rows.
            roots = np.sqrt(w)
            aug = np.r_[x[train]*roots[:,None],np.sqrt(ridge)[1:]]
            target = np.r_[y[train]*roots,np.zeros(n)]
            other = np.linalg.lstsq(aug,target,rcond=None)[0]
            assert np.max(abs(x[test]@theta-x[test]@other))<1e-10
            preds[test,j] = x[test]@theta
            if n==3:
                slopes[day] = theta[-1]/sd[-1]
    assert np.isfinite(preds).all()
    return np.column_stack([(y[:,None]-preds)**2,y**2]),slopes


def avg(days,loss):
    v = np.average(loss,axis=0,weights=weights(days))
    return np.r_[v,v[0]-v[1]]


def fmt(values):
    return " ".join(f"{v:.9f}" for v in values)


def interval(days,loss):
    info = []
    for k in sorted(set(days)):
        sel = days==k
        info.append((min(10,int(sel.sum())),avg(days[sel],loss[sel])[-1]))
    values = sorted(sum(w*g for w,g in v)/sum(w for w,g in v)
                    for v in product(info,repeat=len(info)))
    return [values[int(q*len(values))] for q in (.025,.975)]


def main():
    all_dates,all_values,subsets = panel()
    parent,slopes = fit(all_dates,all_values)
    base = avg(all_dates,parent)
    print("original M0 M1 persistence gain",fmt(base))
    assert np.max(abs(base[:2]-[.065394786,.064887982]))<1e-8
    assert len(slopes)==4 and max(slopes.values())<0
    names = ("all","medians","pace","both","all_fit_arrived","plus_2s")
    print("columns M0 M1 persistence gain interval_lo interval_hi")
    for name,keep in zip(names,subsets):
        dates = all_dates[keep]
        values = all_values[keep]
        groups = sorted(set(dates))
        print("panel",name,len(dates),len(groups))
        if len(groups)<3:
            print("insufficient support for deletion refits")
            continue
        loss,slopes = fit(dates,values)
        scores = [avg(dates,table) for table in (parent[keep],loss)]
        intervals = [interval(dates,table) for table in (parent[keep],loss)]
        for tag,res,ci in zip(("fixed","refit"),scores,intervals):
            print(tag,fmt([*res,*ci]))
        removal = []
        for day in groups:
            sub = dates!=day
            trial,_ = fit(dates[sub],values[sub])
            gain = avg(dates[sub],trial)[-1]
            removal.append(gain)
            print("date",day,int((~sub).sum()),"fixed refit slope omitted",
                  fmt([avg(dates[~sub],table[~sub])[-1] for table in (parent[keep],loss)]
                      +[slopes[day],gain]))
        print("omit min max positive slopes",fmt([min(removal),max(removal)]),
              sum(v>0 for v in slopes.values()))
        if name=="both":
            clear = (len(groups)==4 and min(x[-1] for x in scores)>=.0005 and
                     min(x[0] for x in intervals)>0 and min(removal)>0 and scores[1][1]<scores[1][2])
            print("robust saving",bool(clear),"all slopes positive",bool(min(slopes.values())>0))


if __name__=="__main__":
    main()
