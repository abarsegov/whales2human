"""Extra evidence within 19-8, the limiting pair. Same CLI as minute_crossing.py.
P300 also holds buzz_ffi_arrival.py and D also holds clall.txt.
"""
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pymupdf
import pypdf

m = runpy.run_path(str(Path(__file__).with_name("minute_crossing.py")))
NAMES = ("255b","255c")


def click_data(path):
    m["pin"](path,"266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    tables = []
    for chunk in pd.read_csv(path,sep=" ",names=["row","sss","tag","z"],skiprows=1,
                             usecols=["sss","tag","z"],chunksize=200000):
        use = chunk.tag.isin(["sw19_"+n for n in NAMES])
        tables.append(chunk.loc[use & np.isfinite(chunk.sss) & np.isfinite(chunk.z)])
    return pd.concat(tables,ignore_index=True)


def sources(tags,folder,data):
    env = m["readers"](folder,data/"plots.pdf")
    source = folder/"buzz_ffi_arrival.py"
    m["pin"](source,"f1a717eaa04cd063bea4dc62d856dad45f3824f94b731cae33cabc23e74767e8")
    code = source.read_text(encoding="utf-8")
    env["ffi"] = SimpleNamespace(EARLY=env["EARLY"])
    exec(compile(code[code.index("START ="):code.index("def bursts(")],source.name,"exec"),env)
    clicks = click_data(data/"clall.txt")
    results = {}
    with pymupdf.open(data/"plots.pdf") as doc,(data/"plots.pdf").open("rb") as fh:
        pdf = pypdf.PdfReader(fh)
        for name in NAMES:
            no, = env["PANELS"][name]
            day = tags[name].time[0]//86400
            a,black = list(env["panel"](doc[no-1]))
            b = env["raw"](pdf,no,False)
            curves = {}
            for label,(x,y) in zip(["combined","check","black"],[a,b,black]):
                n,med,q = m["clock"](tags[name],day,x,y)
                print(name,label,"matches median p90",n,round(med,4),round(q,4))
                assert n>=30 and med<=5 and q<=15
                curves[label] = (x+day*86400,y)
            tracks = {name:(np.rint(tags[name].time*1000).astype(np.int64),tags[name].depth)}
            panels = {name:[(no,[a,black])]}
            records = clicks[clicks.tag=="sw19_"+name].sort_values("sss")
            raw,aligned = env["origin"](name,tracks,panels,records)
            print(name,"points",len(records),"offset",None if aligned is None else aligned-raw)
            for label,start in [("raw",raw),("fit",aligned)]:
                if start is None:
                    curves[label] = (np.empty(0),np.empty(0))
                else:
                    curves[label] = (records.sss.to_numpy()+start,records.z.to_numpy())
            results[name] = curves
    return results


def readout(curve,t,sign,threshold):
    x,y = curve
    a,b = x.searchsorted(t,"right"),x.searchsorted(t+60,"left")
    when,depth = x[a:b]-t,y[a:b]*sign
    seen = b>a
    crossed = np.any(depth>=threshold)
    robust = np.any((when>=3)&(when<=57)&(depth>=threshold+3))
    # Alternative direct selection independent of index slicing and signed maxima.
    active = (x>t)&(x<t+60)
    assert active.sum()==len(when)
    for k,answer in [(0,crossed),(3,robust)]:
        ys = y[active & (x>=t+k)&(x<=t+60-k)]
        hit = len(ys)>0 and (ys.max()>=threshold+k if sign>0 else ys.min()<=-threshold-k)
        assert bool(hit)==bool(answer)
    return seen,crossed,robust


def rate(df,y):
    r = np.asarray(y,dtype=float)
    p = df.updated.to_numpy()
    q = df.history.to_numpy()
    group = df.b.to_numpy()
    direct = np.mean([np.mean(((r-q)**2-(r-p)**2)[group==tag]) for tag in NAMES])
    score = m["fixed"](df,y)[0]
    assert abs(direct-score)<1e-12
    return round(float(score),9)


def outcomes(df,tags,curves):
    result = {k:[] for k in curves[NAMES[0]]}
    for row in df.itertuples():
        a,b = tags[row.a],tags[row.b]
        i, = np.flatnonzero(b.row==row.row)
        j, = np.flatnonzero(a.row==row.cue)
        t = b.time[i]
        sign = np.sign(b.depth[i]-a.depth[j+1])
        edge = max(sign*b.depth[i-5:i+1])+10
        for k,curve in curves[row.b].items():
            result[k].append(readout(curve,t,sign,edge))
    return {k:np.array(v).T for k,v in result.items()}


def run(p906,p300,data):
    tags,full = m["original"](p906,data)
    df = full[full.pair=="19-8"].reset_index(drop=True)
    assert len(df)==455
    curves = sources(tags,p300,data)
    results = outcomes(df,tags,curves)
    y = df.y.to_numpy(dtype=bool)
    black = []
    for row in df.itertuples():
        t = tags[row.b].time[np.flatnonzero(tags[row.b].row==row.row)[0]]
        x,_ = curves[row.b]["black"]
        l,r = x.searchsorted(t,"right")-1,x.searchsorted(t+60,"left")
        black.append(l>=0 and r<len(x) and np.diff(x[l:r+1]).max()<=6.1)
    covered = np.array(black,dtype=bool)
    baseline = y|(covered&results["black"][1])
    assert covered.sum()==393 and baseline.sum()==y.sum()+3
    print("baseline",y.sum(),baseline.sum(),"gain",rate(df,baseline))
    print("combined disagreements",(results["combined"]!=results["check"]).sum(axis=1))
    for k in ["combined","check","fit","raw"]:
        seen,hits,robust = results[k]
        print(k,"seen all, new-candidate, endpoints, black extras, uncovered",
              [int(sum(seen&subset)) for subset in [~np.zeros(len(y),bool),~baseline,y,baseline&~y,~covered]],
              "supports original extra",int(sum(hits&baseline&~y)))
    # Existing endpoint and covered black positives always stay fixed.
    for ix in [1,2]:
        combined = results["combined"][ix]&results["check"][ix]
        fit,raw = results["fit"][ix],results["raw"][ix]
        print("rule",ix,"fit additions also at raw clock",sum(fit&raw&~baseline))
        for name,evidence in [("combined",combined),("fit",fit),("raw",raw),
                              ("union",combined|fit),("both",combined&fit)]:
            extra = evidence&~baseline
            target = baseline|extra
            favorable = (df.updated>df.history).to_numpy()
            top = target|(~covered&favorable)
            optimistic = target|favorable
            print(name,"extra",int(extra.sum()),"with buzz",int((extra&df.buzz.to_numpy(bool)).sum()),
                  "uncovered",int((extra&~covered).sum()),"gain",rate(df,target),
                  "upper missing",rate(df,top),"upper all",rate(df,optimistic))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(*map(Path,sys.argv[1:]))
