"""Earlier-only pressure calibration with support, displacement and transport checks."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import coarse as c
import order as o
import marks as m
from scale import B,C


def anchors(b,depths):
    ticks = np.array(sorted(depths),dtype=np.int64)
    means = np.array([np.mean(depths[t]) for t in ticks])
    j = ticks.searchsorted(b.time)
    left,right = np.maximum(j-1,0),np.minimum(j,len(ticks)-1)
    k = np.where(abs(ticks[left]-b.time)<=abs(ticks[right]-b.time),left,right)
    dt = ticks[k]-b.time
    rows = np.flatnonzero((abs(dt)<=c.U)&np.isfinite(b.first))
    return rows,means[k[rows]],b.first[rows],dt[rows]


def fit(u,z):
    slope,base = np.linalg.lstsq(np.column_stack([u,np.ones(len(u))]),z,rcond=None)[0]
    manual = ((u-u.mean())@(z-z.mean()))/((u-u.mean())@(u-u.mean()))
    assert abs(manual-slope)<1e-9 and abs(z.mean()-manual*u.mean()-base)<1e-8
    return float(slope),float(base)


def error(pred,target):
    a = abs(target-pred)
    return np.array([np.median(a),np.quantile(a,.9),max(a),np.mean(a<=3)])


def predict(v,u):
    return u*v[0]+v[1]


def validate(label,b,anchors,mask,models,limits,need):
    idx,u,z,dt = (r[mask] for r in anchors)
    print(label,"n need",len(u),need)
    if len(u)==0:
        return False
    print("depth span",c.fmt([min(u),max(u)]),"extrapolated",int(sum((u<limits[0])|(u>limits[1]))),
          "abs mismatch s median max",c.fmt([np.median(abs(dt))/c.U,max(abs(dt))/c.U]))
    stats = {name:error(predict(v,u),z) for name,v in models.items()}
    for name,r in stats.items():
        print(name,c.fmt(r))
    valid = (idx>0)&(idx<len(b.time)-1)
    ii = np.flatnonzero(valid)
    valid[ii] &= np.isfinite(b.first[idx[ii]-1])&np.isfinite(b.first[idx[ii]+1])
    if not valid.any():
        return False
    adjusted = predict(models["affine"],u[valid])
    disp = [float(np.median(abs(adjusted-b.first[idx[valid]+s]))) for s in (-1,0,1)]
    good = (len(u)>=need and disp[1]<min(disp[0],disp[2]) and stats["affine"][3]>=.9 and
            stats["affine"][0]<=.5*min(stats["raw"][0],stats["bias"][0]) and
            all(v[0]<=1 and v[1]<=3 for k,v in stats.items() if k=="affine" or k.startswith("omit")))
    print("displaced n and median errors",int(sum(valid)),c.fmt(disp),"passes",bool(good))
    return bool(good)


def ranges(b,values,start,stop,models):
    times = np.array(sorted(values))
    j = b.time.searchsorted(times,side="right")-1
    chosen = (j>=start)&(j<stop)
    keep = chosen&(j<len(b.time)-1)
    ii = np.flatnonzero(keep)
    ix = j[ii]
    keep[ii] &= (np.isfinite(b.lo[ix])&np.isfinite(b.hi[ix])&(b.lo[ix]<=b.hi[ix])
                 &(b.time[ix+1]-b.time[ix]==c.MIN))
    pairs = [(j[k],v) for k in np.flatnonzero(keep) for v in values[times[k]]]
    print("ranges",start,"all times complete times depth rows",sum(chosen),sum(keep),len(pairs))
    if not pairs:
        return False
    i = np.array([a for a,u in pairs])
    d = np.array([u for a,u in pairs])
    for name in ("raw","bias","origin","affine"):
        z = predict(models[name],d)
        mismatch = np.maximum(0,np.maximum(b.lo[i]-z,z-b.hi[i]))
        print("range",name,"outside 0 1 3 m max m",
              *(int(sum(mismatch>e)) for e in (0,1,3)),c.fmt(np.max(mismatch)))
    return bool(np.max(mismatch)<=3)


def focus(b,values,models):
    inside = [(int(t),v) for t,v in sorted(values.items()) if b.time[301]<=t<b.time[310]]
    assert len(inside)==1454
    for name in ("raw","affine"):
        updated = [(t,[predict(models[name],a) for a in v]) for t,v in inside]
        rows = {i:[row for row in updated if b.time[i]<=row[0]<b.time[i+1]] for i in range(301,310)}
        checks = np.array([m.compatibility(b,i,rows[i]) for i in rows])
        for tol in (1,3):
            short,long = checks[:,1]<=tol+1e-8,checks[:,2]<=tol+1e-8
            print("orders",name,tol,"neither short long both",
                  *(int(sum(g)) for g in (~(short|long),short&~long,long&~short,short&long)))
        for i in (301,304,307):
            pts = m.intervals(v for j in range(i,i+3) for t,v in rows[j])
            rise,fall = m.turns(pts)
            bound = max(0,min(rise,fall)-6)
            grid = c.path(b.first[i:i+4])
            print("period",name,i,"grid bound m",c.fmt([grid,bound]),
                  "middle half test" if i==304 else "context",bool(bound>=grid/2) if i==304 else "-")


def main(archive,listing):
    assert __debug__
    with redirect_stdout(io.StringIO()):
        tags = c.read(archive,listing)
    b = tags[C]
    o.endings(archive,tags)
    values,missing = m.obtain(archive,listing,tags,{B,C})
    assert not missing
    data = anchors(b,values[C])
    idx,u,z,dt = data
    baseline = error(u,z)
    print("metrics absolute median p90 maximum m, share within 3 m")
    print("199c all",len(u),c.fmt(baseline))
    assert len(u)==229 and abs(baseline[0]-10.616)<.001
    train = (idx<291)&(b.time[idx]+dt<b.time[291])
    x,y = u[train],z[train]
    assert len(x)>=50 and np.ptp(x)>=100
    models = {"raw":(1.,0.),"bias":(1.,np.median(y-x)),"origin":((x@y)/(x@x),0.),
              "affine":fit(x,y)}
    assert models["affine"][0]>0
    print("training",len(x),"min max m",c.fmt([min(x),max(x)]))
    for k,leave in enumerate(np.array_split(np.arange(len(x)),3)):
        models["omit"+str(k+1)] = fit(np.delete(x,leave),np.delete(y,leave))
    for name,(a,d) in models.items():
        print("calibration",name,f"{a:.10f} {d:.10f}")
    limits = min(x),max(x)
    a = validate("focus",b,data,(idx>=301)&(idx<310),models,limits,5)
    d = validate("later",b,data,idx>=320,models,limits,25)
    other = anchors(tags[B],values[B])
    print("wrong tag 199b n",len(other[0]))
    for k in ("raw","affine"):
        print("wrong tag",k,c.fmt(error(predict(models[k],other[1]),other[2])))
    f = ranges(b,values[C],301,310,models)
    l = ranges(b,values[C],320,len(b.time),models)
    focus(b,values[C],models)
    print("tick focus later, range focus later, all",a,d,f,l,a and d and f and l)


if __name__=="__main__":
    main(*sys.argv[1:])
