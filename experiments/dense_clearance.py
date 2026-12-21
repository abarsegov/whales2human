"""What motion could fit between all remaining samples? Same CLI as crossing_clicks.py."""
import runpy
import sys
from pathlib import Path

import numpy as np
import pymupdf
import pypdf

src = runpy.run_path(str(Path(__file__).with_name("crossing_clicks.py")))
m = src["m"]


def possible(t,r,e,v):
    # Every positive deficit removes an open interval around an anchor.
    radius = r/v-e
    keep = radius>0
    starts,ends = t[keep]-radius[keep],t[keep]+radius[keep]
    seq = starts.argsort()
    ends = np.maximum.accumulate(ends[seq])
    assert starts[seq[0]]<0 and ends[-1]>60
    return np.any(starts[seq[1:]]>=ends[:-1])


def alternate(t,r,e,v):
    # Scan gaps by *sample time*, not by start of the excluded region.
    lower = np.maximum.accumulate(np.maximum(t,t-e+r/v))
    upper = np.minimum.accumulate(np.minimum(t,t+e-r/v)[::-1])[::-1]
    return np.any(lower[:-1]<=upper[1:])


def critical(t,r,e):
    low,high = 0.,1.
    while not possible(t,r,e,high):
        high *= 2
        assert high<1e12
    for _ in range(45):
        mid = (high+low)/2
        if possible(t,r,e,mid):
            high = mid
        else:
            low = mid
    assert not alternate(t,r,e,low*(1-1e-7))
    assert alternate(t,r,e,high*(1+1e-7))
    return high


def subset(curve,t):
    x,y = curve
    a,b = x.searchsorted(t,"right"),x.searchsorted(t+60,"left")
    return x[a:b]-t,y[a:b]


def evaluate(parts,z0,z1,edge,d,c,beneficial):
    at = np.concatenate([a for a,z in parts])
    depth = np.concatenate([z for a,z in parts])
    forced = np.any((depth>=edge+d)&(at>=c)&(at<=60-c))
    if forced or not beneficial:
        return forced,0. if forced else np.inf
    order = np.argsort(at)
    t = np.r_[0.,at[order],60.]
    r = np.maximum(0.,edge-np.r_[z0,depth[order]+d,z1])
    e = np.r_[0.,np.full(len(order),c),0.]
    return False,critical(t,r,e)


def setup(p300,data,df,tags):
    curves = src["sources"](tags,p300,data)
    reader = m["readers"](p300,data/"plots.pdf")
    with (data/"plots.pdf").open("rb") as f:
        doc = pypdf.PdfReader(f)
        for name in src["NAMES"]:
            no, = reader["PANELS"][name]
            x,y = reader["raw"](doc,no,True)
            day = tags[name].time[0]//86400
            curves[name]["altblack"] = (x+day*86400,y)
    items = {}
    for idx,row in df.iterrows():
        if row.y:
            continue
        b,a = tags[row.b],tags[row.a]
        i, = np.flatnonzero(b.row==row.row)
        j, = np.flatnonzero(a.row==row.cue)
        sign = np.sign(b.depth[i]-a.depth[j+1])
        edge = max(sign*b.depth[i-5:i+1])+10
        z0,z1 = sign*b.depth[i:i+2]
        assert max(z0,z1)<edge
        t = b.time[i]
        streams = {}
        for name,curve in curves[row.b].items():
            at,depth = subset(curve,t)
            assert np.all((at>0)&(at<60))
            streams[name] = (at,sign*depth)
        items[idx] = (streams,z0,z1,edge)
    assert len(items)==289
    print("negatives",len(items),"sampled",
          {k:sum(bool(len(p[0][k][0])) for p in items.values()) for k in streams})
    return items


def bounds(df,items,stage,d,c):
    required = np.zeros(len(df))
    forced = df.y.to_numpy(bool).copy()
    for idx,(series,z0,z1,edge) in items.items():
        choices = []
        for a,b in [("black","combined"),("altblack","check")]:
            parts = [series[a]]
            if stage!="black":
                parts.append(series[b])
            if stage in ("fit","raw"):
                parts.append(series[stage])
            choices.append(evaluate(parts,z0,z1,edge,d,c,df.updated.iat[idx]>df.history.iat[idx]))
        forced[idx] = all(f for f,v in choices)
        required[idx] = min(v for f,v in choices)
    # If only one decoder forces the point, it is optional at zero.
    helpful = (~forced)&(df.updated>df.history).to_numpy()
    def bound(v):
        y = forced | (helpful & (required<=v))
        return m["fixed"](df,y)[0]
    steps = np.unique(required[helpful])
    lo,hi = 0,len(steps)
    while lo<hi:
        mid = (lo+hi)//2
        if bound(steps[mid])>0:
            hi = mid
        else:
            lo = mid+1
    assert lo<len(steps)
    cap = float(steps[lo])
    earlier = np.nextafter(cap,-np.inf)
    decisive = helpful&(required==cap)
    assert bound(earlier)<=0<bound(cap)
    print("limits",d,c,stage,"forced",forced.sum(),"critical m/s",round(cap,9),
          "before after",round(float(bound(earlier)),9),round(float(bound(cap)),9),
          "recipient rows",df.loc[decisive,"row"].tolist(),
          "reference bounds",np.round([bound(x) for x in (1,2,3,5)],9),flush=True)
    return cap,bound


def run(p906,p300,data):
    tags,full = m["original"](p906,data)
    df = full[full.pair=="19-8"].reset_index(drop=True)
    items = setup(p300,data,df,tags)
    for d,c in [(0,0),(5,3)]:
        model = {name:bounds(df,items,name,d,c) for name in ("black","overlay","fit","raw")}
        for v in [1,2,3,5]+[cap for cap,fn in model.values()]:
            base,overlay,fit,raw = [fn(v) for cap,fn in model.values()]
            assert base+1e-12>=overlay and overlay+1e-12>=max(fit,raw)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(*map(Path,sys.argv[1:]))
