"""Account for all main-stream errors, then allow one retrospective bit of grouping."""
from collections import Counter
import sys

import numpy as np
from build import read_tracks, collapse, collect, M
from bridge import source, paired
from score import design, predict, report, summarize


def main(paths):
    data = read_tracks(paths)
    src = source(paths,data[1])
    _,matched = paired(data,src)
    records = {}
    for key,track in data[0].items():
        for t,r,k,_ in collapse(track,2000):
            records[key,t] = (r,k)
    rows,d,g,x,y = design(collect(data),1)
    label = []
    for row in rows:
        k = row["tag"],row["rec"]
        a,b = row["key"][:2]
        i,j = records[k,a]
        q,l = records[k,b]
        if q != i:
            name = "different"
        elif (j,l) != (0,1):
            name = "fragment"
        elif i in matched:
            assert matched[i][0]["key"][:2] == (a,b)
            name = "F" if i in src["F"] else "A"
        else:
            name = "other"
        label.append(name)
    assert (len(label),label.count("F"),label.count("A")) == (2555,610,982)
    label = np.array(label)
    exact = np.isin(label,["F","A","other"])
    basepred = predict(d,g,x,y)
    err = (basepred-y[:,None])**2
    b,f,gain,_,_ = summarize(d,g,err)
    assert abs(gain-.00018461) < 5e-9
    weights = Counter(d)
    w = np.array([1/(len(weights)*weights[v]) for v in d])
    contributions = (err[:,0]-err[:,1])*w*100/b
    assert abs(sum(contributions)-100*gain)<1e-10
    first = np.array([(r["key"][1]-r["key"][0])/M for r in rows])
    print("class n mean-gap-s mean-span-s share-of-gain-pp")
    for name in ("F","A","other","different","fragment"):
        m = label == name
        if m.any():
            print(name,sum(m),f"{first[m].mean():.6f}",f"{y[m].mean():.6f}",
                  f"{contributions[m].sum():+.7f}")
        else:
            print(name,0,"NA NA +0")
    print("sum pp",f"{sum(contributions):+.7f}")
    print("setting stage n dates blocks uncapped mixed H-MSE G-MSE gain omission-low high")
    alt = np.full_like(err,np.nan)
    for name,m in (("opening",exact),("rest",~exact)):
        if min(len(set(d[m & (g!=h)])) for h in set(g)) < 2:
            print("unsupported split")
            return
        report("joint-"+name,1,d[m],g[m],y[m],err[m])
        pred = predict(d[m],g[m],x[m],y[m])
        alt[m] = (pred-y[m,None])**2
        report("split-"+name,1,d[m],g[m],y[m],alt[m])
    assert np.isfinite(alt).all()
    report("split-all",1,d,g,y,alt)
    hb,fg,*_ = summarize(d,g,alt)
    print("effect of grouping at fixed model H G",f"{1-hb/b:+.8f}",f"{1-fg/f:+.8f}")


if __name__ == "__main__":
    main(sys.argv[1:])
