"""Is matching these two openings useful beyond their marginal commonness?"""
from pathlib import Path
import importlib.util
import sys

import numpy as np


spec = importlib.util.spec_from_file_location("order",Path(__file__).with_name("order.py"))
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)


def match_matrix(raw, rows):
    calls = {r.line:r for stream in raw.values() for r in stream}
    now,old = [],[]
    for r in rows:
        a = calls[r["anchor"]]
        b = max((calls[i] for i in r["prior"] if calls[i].role==a.role),
                key=lambda x:x.onset)
        assert a.group == b.group and b.clicks[-1] < a.onset
        now.append(a.gaps[:2])
        old.append(b.gaps[:2])
    m = np.array([[all(4*t<=5*u and 4*u<=5*t for t,u in zip(x,y,strict=True))
                   for y in old] for x in now],float)
    assert np.array_equal(m.diagonal(),[r["bits"]["R"] for r in rows])
    return m


def typicality(m,train,folds,dates):
    # Donor indices run over columns. Queries (rows) can be train or test.
    w = np.zeros_like(m)
    t = np.zeros((len(m),2))
    for key in set(folds):
        queries = folds==key
        donors = train & ~queries
        assert donors.any() and not set(dates[donors]) & set(dates[queries])
        w[np.ix_(queries,donors)] = o.weights(dates[donors])
        day_list = sorted(set(dates[donors]))
        for j,a in enumerate([m,m.T]):
            t[queries,j] = np.mean([a[np.ix_(queries,dates==d)].mean(axis=1)
                                    for d in day_list],axis=0)
    assert not w[:,~train].any() and not w.diagonal().any()
    assert np.allclose(w.sum(axis=1),1,rtol=0,atol=1e-12)
    direct = np.stack([(a*w).sum(axis=1) for a in [m,m.T]],axis=1)
    assert np.max(abs(direct-t))<1e-12
    return t


def fit(p,rows,m,c,linked=False,full=False):
    d = np.array([r["date"] for r in rows])
    f = np.array(["linked" if linked and k in p.LINKED_DATES else k for k in d])
    g = np.array([r[c]["x"][:21] for r in rows])
    y = np.array([r[c]["y"] for r in rows])
    r = m.diagonal()[:,None]
    names = ("prior","G","R","now","T","TR","bare","bareR") if full else ("T","TR")
    z = {k:np.full(len(rows),np.nan) for k in names}
    for key in sorted(set(f)):
        test = f==key
        train = ~test
        assert len(set(y[train]))==2
        t = typicality(m,train,f,d)
        x = {"G":g,"R":np.hstack((g,r)),"now":np.hstack((g,t[:,:1])),
             "T":np.hstack((g,t)),"TR":np.hstack((g,t,r)),
             "bare":t,"bareR":np.hstack((t,r))}
        w = o.weights(d[train])
        for k in names:
            if k=="prior":
                z[k][test] = w@y[train]
            else:
                z[k][test] = o.parameters(x[k][train],y[train],w)(x[k][test])
    assert all(np.isfinite(a).all() for a in z.values())
    w = o.weights(d)
    loss = {k:w@((v-y)**2) for k,v in z.items()}
    change = (z["T"]-y)**2-(z["TR"]-y)**2
    delta = w@change
    if not full:
        return delta
    _,_,base = o.calculate(p,rows,c)
    assert all(np.max(abs(z[k]-base[k]))<1e-10 for k in ("G","R","prior"))
    assert [round(loss[k],9) for k in ("G","R")] == (
        [.230675495,.222770741] if c=="V" else [.326435413,.320897981])
    print("Brier",*(f"{k} {loss[k]:.9f}" for k in names))
    day = sorted(set(d))
    contributions = [float(change[d==a].mean()) for a in day]
    lo,hi = p.uncertainty(contributions)
    assert abs(delta-np.mean(contributions))<1e-12
    print("increment lo hi matches mismatches now-R bare_increment",
          *(f"{v:.9f}" for v in (delta,lo,hi,w@(change*r[:,0]),w@(change*(1-r[:,0])),
                                 loss["now"]-loss["R"],loss["bare"]-loss["bareR"])))
    def remove(exclude):
        good = np.array([k not in exclude for k in d])
        keep = [row for row,ok in zip(rows,good) if ok]
        return fit(p,keep,m[np.ix_(good,good)],c)
    omitted = [remove({a}) for a in day]
    drop = remove(p.LINKED_DATES)
    group = fit(p,rows,m,c,linked=True)
    for a,b,e in zip(day,contributions,omitted):
        print("date",a,"increment and refit without",f"{b:.9f}",f"{e:.9f}")
    print("delete min max drop_linked linked_fold",
          *(f"{v:.9f}" for v in (min(omitted),max(omitted),drop,group)))
    ok = (delta>=.002 and min(lo,*omitted,drop,group)>0 and
          loss["TR"]<min(loss["prior"],loss["G"]) and loss["bareR"]<loss["bare"])
    print("passes" if c=="V" else "descriptive_only",bool(ok))


def main(script,csv):
    p,panels = o.load(script,csv)
    raw,_ = p.catalogue(Path(csv))
    for c in "VF":
        rows = panels[c]
        print("clock",c)
        fit(p,rows,match_matrix(raw,rows),c,full=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
