"""Clock and pulse availability on the 19-8 decisions. See rapid-results.md."""
from collections import namedtuple
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
import pandas as pd
import pymupdf

rc = runpy.run_path(str(Path(__file__).with_name("rapid_control.py")))
KEYS = ["source","near","forward","reverse",*("s"+str(x) for x in rc["SHIFTS"])]
NAMES = ["255b","255c"]


def previous(m,p300,data):
    # Recover #300's pulse-screen membership independently of #906.
    level = p300/"buzz_level.py"
    m["pin"](level,"827d748c40903bae62511f2cd4763822b6eb6ef6e512f58542aeffbd0a82ee0f")
    f = runpy.run_path(str(level))
    tracks = f["load"](data/"Supplementary_data.Rdata",True,[NAMES])
    rows = f["cases"](tracks,[NAMES])
    assert len(rows)==582
    env = m["readers"](p300,data/"plots.pdf")
    # Only eligibility is needed. The turn outcome is never tested.
    env["Trial"] = namedtuple("Trial","who pos depth prev last recent along back finish peak")
    code = (p300/"buzz_ffi.py").read_text(encoding="utf-8")
    exec(compile(code[code.index("def measure("):code.index("def analyze(")],
                 "buzz_ffi.py","exec"),env)
    keep = set()
    with pymupdf.open(data/"plots.pdf") as doc:
        for b,part in rows.groupby("B"):
            page, = env["PANELS"][b]
            x,y = list(env["panel"](doc[page-1]))[0]
            bt,d,_,_,ids,_ = tracks[b]
            t = bt/1000-bt[0]//86400000*86400
            j = np.searchsorted(x,t).clip(1,len(x)-1)
            j -= t-x[j-1]<=x[j]-t
            ok = np.isfinite(d)&(abs(x[j]-t)<=3)
            err = abs(d[ok]-y[j[ok]])
            assert len(err)>=30 and np.median(err)<=5 and np.percentile(err,90)<=15
            for r in part.itertuples():
                u = t[r.b_row-ids[0]]
                measured = env["measure"](x,y,u,3,r)
                if not isinstance(measured,str):
                    keep.add((r.A,r.cue_row,r.B,r.b_row))
    print("prior screen on 255",len(keep))
    return tracks,keep


def located(rows,tags,tracks,keep):
    for r in rows.itertuples():
        A,B = tags[r.a],tags[r.b]
        j, = np.flatnonzero(A.row==r.cue)
        i, = np.flatnonzero(B.row==r.row)
        a,b = tracks[r.a],tracks[r.b]
        assert abs(A.time[j]-a[0][j]/1000)<1e-5 and abs(B.time[i]-b[0][i]/1000)<1e-5
        assert int(r.buzz)==a[3][j]
        pos = r.a,a[4][j],r.b,b[4][i]
        u = A.time[j]
        ix = np.flatnonzero((B.time<u+67)&(B.time+60>u-7))
        known = (len(ix)>0 and B.time[ix[0]]<=u-7 and B.time[ix[-1]]+60>=u+67
                 and np.isin(B.buzz[ix],[0,1]).all())
        local = int(B.buzz[ix].max()) if known else -1
        assert np.all(B.time[ix]+60<=B.time[i])
        yield dict(a=r.a,old=int(pos in keep),mark=int(r.buzz),local=local,
                   pos=pos[-1],donor=pos[1],row=r.row,cue=r.cue,u=u)


def summarize(df):
    z = df[(df.old==0)&(df.mark==1)]
    ctrl = int(z[KEYS[3:]].sum().max())
    win = z[(z.local==0)&z.forward&~z.reverse]
    hits = z.forward.sum()
    print("new marked",len(z),"hits",hits,"best control",ctrl,
          "no B flag and forward only",len(win),"directions",win.a.nunique(),
          "pass",hits>=10 and hits>2*ctrl and len(win)>=3 and win.a.nunique()==2)
    print("new marked all shift counts",*z[KEYS[4:]].sum())
    grouped = df.groupby(["old","mark","a"],sort=True)
    for key,g in grouped:
        print("prior mark source",int(key[0]),int(key[1]),key[2],"n",len(g),
              "rapid near fwd rev both",*g[KEYS[:4]].sum(),(g.forward&g.reverse).sum(),
              "max shift",g[KEYS[4:]].sum().max(),
              "forward B unknown/0/1",*(sum(g.forward&(g.local==k)) for k in [-1,0,1]))
    r, = df[df.row==41877].itertuples()
    print("41877 position",r.pos,"A row/position",r.cue,r.donor,
          "prior mark local",r.old,r.mark,r.local,
          "windows near fwd rev",r.windows,int(r.near),int(r.forward),int(r.reverse))


def main(p906,p300,prior,data):
    for filename,digest in [
        ("crossing_clicks.py","c343b2bde16cd01ef2ae924a7d9b73d0d9b775cf9e67507728578a78b16c9611"),
        ("minute_crossing.py","a8decf959b53c80b787d482df2ac5001fbf8fb769ee440d52cc21bb20b39cd93")]:
        if hashlib.sha256((prior/filename).read_bytes()).hexdigest()!=digest:
            raise ValueError("Check pinned "+filename)
    src = runpy.run_path(str(prior/"crossing_clicks.py"))
    m = src["m"]
    tags,df = m["original"](p906,data)
    rows = df[df.pair=="19-8"]
    assert len(rows)==455 and rows.cue.is_unique and rows.row.is_unique
    tracks,keep = previous(m,p300,data)
    cases = list(located(rows,tags,tracks,keep))
    assert len({(a,b) for a,b,c,d in keep})==len(keep)
    for r in cases:
        assert r["old"]==int((r["a"],r["donor"]) in {(a,b) for a,b,c,d in keep})
    clock = src["sources"](tags,p300,data)
    elapsed = rc["read"](data/"clall.txt",NAMES)
    for name in NAMES:
        assert np.array_equal(clock[name]["raw"][0]+2,clock[name]["fit"][0])
    for fit,pad in [("fit",0),("raw",0),("fit",5)]:
        trains = {}
        for n in NAMES:
            raw = clock[n]["raw"][0]
            # Build windows on elapsed seconds as in #300.
            start = tags[n].time[0]//86400*86400+(25901 if n=="255b" else 28993)
            # Test gaps before adding epoch-scale origins, exactly as in #300.
            assert np.array_equal(elapsed[n][0]+start,np.unique(raw))
            trains[n] = rc["runs"](elapsed[n][0])+(start+2*(fit=="fit"))
        out = []
        for row in cases:
            a = row["a"]
            b = NAMES[int(a=="255b")]
            w = trains[a]
            u = row["u"]
            x = w[slice(*w[:,0].searchsorted([u-pad,u+60+pad]))]
            v = rc["probe"](x,trains[b])
            out.append(dict(row,windows=len(x),**dict(zip(KEYS,v))))
        print("clock",fit,"padding",pad)
        summarize(pd.DataFrame(out))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
