"""Crossing between minute readings. Usage: python -I minute_crossing.py P906 P300 D"""
import hashlib
import re
import runpy
import sys
from collections import Counter,defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
import pypdf


def pin(path,sha):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError("Wrong file for "+path.name)


def original(folder,data):
    pin(folder/"repeated_buzz.py","5f59c9f72f75fc014af86ea5e30c5ed66b1e508b1fad1ba443bd38b7587be035")
    pin(folder/"far_edge.py","1ac268a4c1c56c4296406b755b874781672acabe6495793eb890ddac86b6654f")
    src = runpy.run_path(str(folder/"far_edge.py"))
    tags = src["load"](data,True)
    df = src["cases"](tags,0)
    src["score"](df)
    assert len(df)==1955 and df.b.nunique()==8
    assert [(int(g.y.sum()),len(g)) for _,g in df.groupby("buzz")]==[(394,1060),(301,895)]
    scores = df.groupby("b")[["base","loss"]].mean().mean().to_numpy()
    assert np.allclose(scores,[.070316,.070163],rtol=0,atol=1e-6)
    print("gate",len(df),df.y.sum(),scores,flush=True)
    return tags,df


def readers(folder,path):
    pin(path,"2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19")
    code = folder/"buzz_ffi.py"
    check = folder/"buzz_ffi_check.py"
    pin(code,"a093a24473f73f1950d95ffe2c1ca2e110463e66248c729c81bf3c1b7a5c6d09")
    pin(check,"dd4e75e687b5aefb906da3f92fc7ea2e55b4233e1cb4add4512ce72b10ca8ebb")
    # Only the two pinned vector decoders and their grid constants.
    env = {"np":np,"re":re}
    for p,a,b in [(code,"EARLY =","def zero("),(check,"TICKS =","def recount(")]:
        s = p.read_text(encoding="utf8")
        exec(compile(s[s.index(a):s.index(b)],p.name,"exec"),env)
    return env


def clock(tag,day,x,y):
    t = tag.time-day*86400
    j = x.searchsorted(t).clip(1,len(x)-1)
    j -= t-x[j-1]<=x[j]-t
    ok = np.isfinite(tag.depth) & (abs(t-x[j])<=3)
    if not ok.any():
        return 0,np.nan,np.nan
    return ok.sum(),*np.percentile(abs(y[j[ok]]-tag.depth[ok]),[50,90])


def plots(folder,data,tags,df):
    path = data/"plots.pdf"
    env = readers(folder,path)
    peer = dict(zip(df.b,df.a))
    lines = [defaultdict(list),defaultdict(list)]
    with pymupdf.open(path) as doc,path.open("rb") as fh:
        pdf = pypdf.PdfReader(fh)
        assert len(doc)==len(pdf.pages)==344
        for who,pages in env["PANELS"].items():
            if who not in tags:
                continue
            day = tags[who].time[0]//86400+(who=="244a")
            for page in pages:
                black = list(env["panel"](doc[page-1]))[1]
                alt = env["raw"](pdf,page,True)
                for d,(x,y) in enumerate([black,alt]):
                    assert np.all(np.diff(x)>0)
                    n,med,q = clock(tags[who],day,x,y)
                    decoy = clock(tags[peer[who]],day,x,y)
                    print("panel",who,page,d,n,round(med,4),round(q,4),
                          "peer",decoy[0],round(decoy[1],4),flush=True)
                    if n>=30 and med<=5 and q<=15:
                        lines[d][who].append((page,day,x,y))
    return lines


def inspect(curves,t,direction,threshold):
    panels = []
    bracket = False
    for page,day,x,y in curves:
        t0 = t-day*86400
        left = x.searchsorted(t0,"right")-1
        right = x.searchsorted(t0+60,"left")
        if left<0 or right>=len(x):
            continue
        bracket = True
        if np.diff(x[left:right+1]).max()>6.1:
            continue
        at = x[left+1:right]-t0
        assert np.all((at>0)&(at<60))
        distance = direction*y[left+1:right]-threshold
        cross = np.any(distance>=0)
        strict = np.any((at>=3)&(at<=57)&(distance>=3))
        panels.append((page,bool(cross),bool(strict)))
    if len(panels)==1:
        return panels[0]
    return (-3 if panels else -2 if bracket else -1),False,False


def crossings(tags,df,lines):
    rows = []
    for row in df.itertuples():
        a,b = tags[row.a],tags[row.b]
        i, = np.flatnonzero(b.row==row.row)
        j, = np.flatnonzero(a.row==row.cue)
        t = b.time[i]
        assert abs((t-a.time[j+1])-row.lag)<1e-6
        direction = np.sign(b.depth[i]-a.depth[j+1])
        edge = max(direction*b.depth[i-5:i+1])+10
        assert int(direction*b.depth[i+1]>=edge)==row.y
        assert row.buzz==a.buzz[j]
        rows.append(inspect(lines[row.b],t,direction,edge))
    return np.array(rows,dtype=int)


def fixed(df,y):
    y = np.asarray(y,dtype=float)
    b = df.b.to_numpy()
    g = (df.history.to_numpy()-y)**2-(df.updated.to_numpy()-y)**2
    wh = {name:g[b==name].mean() for name in sorted(set(b))}
    pairs = {p:np.mean([wh[k] for k in sorted(set(rows.b))]) for p,rows in df.groupby("pair")}
    return np.mean(list(wh.values())),pairs


def display(name,df,y):
    avg,per = fixed(df,y)
    print(name,len(df),df.b.nunique(),int(sum(y)),"gain",round(float(avg),9),
          "pairs",{k:round(float(v),9) for k,v in per.items()})
    return avg,per


def bounds(df,outcome,allowed,label):
    assert df.b.nunique()==8 and not (outcome & allowed).any()
    n = df.groupby("b").row.transform("size").to_numpy()
    shift = 2*(df.updated-df.history).to_numpy()/(8*n)
    base,pair = fixed(df,outcome)
    print("uncertainty",label,"eligible",allowed.sum())
    for end,benefit in [("low",shift<0),("high",shift>0)]:
        take = allowed & benefit
        avg,per = display(end,df,outcome|take)
        assert abs(base+shift[take].sum()-avg)<1e-12
    # Each row is unique to one recipient. Changes have constant weight
    # within a recipient. With fixed probabilities the gain is linear in y.
    feasible = avg>=.001 and min(per.values())>0
    print("joint gate possible",feasible)
    if not feasible:
        return
    chosen = np.zeros(len(df),bool)
    changes = np.flatnonzero(allowed & (shift>0))
    order = changes[np.argsort(-shift[changes],kind="stable")]
    # First pay the least number of flips needed by every pair. At that count
    # the largest gains leave the most progress toward the overall threshold.
    for p,score in pair.items():
        contribution = score/4
        for i in order:
            if contribution>0:
                break
            if df.pair.iat[i]==p:
                chosen[i] = True
                contribution += shift[i]
        assert contribution>0
    required = chosen.sum()
    gain = base+shift[chosen].sum()
    for i in order:
        if gain>=.001:
            break
        if not chosen[i]:
            chosen[i] = True
            gain += shift[i]
    avg,per = display("best minimum",df,outcome|chosen)
    assert abs(gain-avg)<1e-12 and avg>=.001 and min(per.values())>0
    print("minimum additions",chosen.sum(),"pair minima",required,
          "by pair",dict(Counter(df.pair[chosen])))


def run(p906,p300,data):
    tags,df = original(p906,data)
    lines = plots(p300,data,tags,df)
    y = df.y.to_numpy(dtype=bool)
    print("decoder columns: panel (negative is unavailable), any, strict")
    left,right = [crossings(tags,df,curves) for curves in lines]
    cov = (left[:,0]>0)&(right[:,0]>0)&(left[:,0]==right[:,0])
    print("uncovered -1 outside -2 gap -3 ambiguous",dict(Counter(left[~cov,0])),
          "disagreement",(left!=right).sum(axis=0))
    for name,labels in zip(("MuPDF","pypdf"),(left,right)):
        mask = labels[:,0]>0
        print(name,"covered",int(mask.sum()))
        for col in [1,2]:
            display(name+" "+str(col),df,y|(mask&(labels[:,col]>0)))
    print("flag order zero then one. cells n, endpoints, extra, conservative extras")
    broad = (~y)&cov&(left[:,1]>0)&(right[:,1]>0)
    strict = (~y)&cov&(left[:,2]>0)&(right[:,2]>0)
    assert not (strict & ~broad).any()
    for who in ["all",*sorted(df.b.unique())]:
        idx = cov if who=="all" else cov&(df.b==who).to_numpy()
        def counts(flag):
            sel = idx&(df.buzz==flag).to_numpy()
            return [int(sel.sum()),int(y[sel].sum()),int(broad[sel].sum()),int(strict[sel].sum())]
        print("recipient",who,counts(0),counts(1))
    print("outward before cue, total, endpoint, extra, strict",
          [int((idx & (df.pre>0).to_numpy()).sum()) for idx in [cov,cov&y,broad,strict]])
    print("both directions and flags throughout",
          all(g.b.nunique()==2 and g.buzz.nunique()==2 for _,g in df[cov].groupby("pair"))
          and df[cov].pair.nunique()==4)
    for name,labels in [("endpoint",y),("interior",y|broad),("conservative",y|strict)]:
        display("covered "+name,df[cov],labels[cov])
        display("full "+name,df,labels)
    bounds(df,y|broad,~(y|broad),"every remaining negative")
    bounds(df,y|broad,(~cov)&~y,"uncovered only")
    bounds(df,y|strict,(~cov)&~y,"uncovered only, conservative support")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    run(*map(Path,sys.argv[1:]))
