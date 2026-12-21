"""Date concentration and extrapolation. Run with the same arguments as before_pause.py."""
from collections import Counter
from pathlib import Path
import runpy
import sys

import numpy as np

bp = runpy.run_path(str(Path(__file__).with_name("before_pause.py")))


def fit_dates(X,Y,days,w,roles,known,fit,idx,ok,windows):
    records = []
    for day in sorted(set(days[ok])):
        test = ok&(days==day)
        train = ok&(days!=day)&known
        assert not set(idx[test])&set(idx[train])
        assert np.isclose(w[test&roles].sum(),w[test&~roles].sum())
        def loss(A,x):
            p = fit(A[train],Y[train],w[train],x)
            return np.sum(np.square(p-Y[test]),axis=1)
        base = loss(X,X[test])
        def monitor(m):
            A = np.column_stack([X,m])
            clipped = np.clip(m[test],m[train].min(axis=0),m[train].max(axis=0))
            outside = (clipped!=m[test]).any(axis=1)
            # Predict both versions from a single fit.
            held = np.vstack([A[test],np.column_stack([X[test],clipped])])
            raw,guard = np.split(fit(A[train],Y[train],w[train],held),2)
            np.testing.assert_allclose(raw[~outside],guard[~outside],rtol=0,atol=1e-12)
            def gain(p):
                return base-np.sum(np.square(p-Y[test]),axis=1)
            return [gain(raw),gain(guard),outside]
        values = np.column_stack([base,*monitor(windows[0]),*monitor(windows[1])])
        records.append((day,int(roles[test].sum()),np.average(values,axis=0,weights=w[test])))
    return records


def summary(label,records):
    w = np.array([n for d,n,v in records])
    z = np.stack([v for d,n,v in records])
    gain = np.average(z,axis=0,weights=w)
    print(label,w.sum(),"pooled",gain.round(7))
    print("equal",z.mean(axis=0).round(7),"benefits",(z[:,[1,2,4,5]]>0).sum(axis=0))
    return gain


def run(earlier,p929,p738,p465,early,may,*sensor_folders):
    for name,h in bp["CODE"].items():
        bp["verify"](earlier/name,h)
    api = runpy.run_path(str(earlier/"forward_forecast.py"))
    _,oc,ivs,tags,ctx = api["fp"]["load"](p929,p738,p465,early,may,return_ctx=True)
    table,idx,anchors,post,eligible,_ = bp["roster"](api,oc,ivs,tags,ctx)
    X,Y,days,src,w,roles,known,use = table
    files = bp["sensor_inputs"](sensor_folders)
    z,_ = bp["load_motion"](files,oc,ivs,ctx)
    windows = z[:,idx,:]
    missing = eligible&~np.isfinite(windows).all(axis=(0,2))
    ok = eligible&~np.isin(anchors,np.unique(anchors[missing]))
    d,n = Counter(days[ok&roles]).most_common(1)[0]
    assert sum(ok&roles)==416 and n==178 and d=="2015-03-02"
    def evaluate(include):
        return fit_dates(X[:,:-1],Y,days,w,roles,known,api["fit"],idx,include,windows)
    full = evaluate(ok)
    print("date n H then raw gain, clipped gain, fraction outside for leads 2 and 12")
    for date,n,line in full:
        print(date,n,*line.round(7))
    agg = summary("full",full)
    np.testing.assert_allclose(agg[[0,4]],[.5573988,.0090492],rtol=0,atol=6e-8)
    summary("omit scores",[r for r in full if r[0]!=d])
    summary("omit refit",evaluate(ok&(days!=d)))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
