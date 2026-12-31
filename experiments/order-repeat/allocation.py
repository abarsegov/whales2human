"""Two paths between the conditional A versus B reference contrasts."""
from pathlib import Path
import importlib.util
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("role", Path(__file__).with_name("role.py"))
role = importlib.util.module_from_spec(spec)
spec.loader.exec_module(role)
o = role.o


def contrast(p,v,core,linked):
    # Train once on each date complement and apply to every V row on
    # its held date, including rows off the smaller support.
    dates = np.array([r["date"] for r in v])
    f = np.array(["linked" if linked and d in p.LINKED_DATES else d for d in dates])
    y = np.array([r["V"]["y"] for r in v])
    same = np.array([r["bits"]["R"] == r["bits"]["U"] for r in v])
    c = np.array([r["anchor"] in core for r in v])
    s = np.isin(dates,dates[c])
    assert c.sum()==len(core) and np.all(s[c])
    all_v = np.ones(len(v),bool)

    def forecast(eligible,clock):
        pool = [r for r,e in zip(v,eligible) if e]
        _,actual,native = o.calculate(p,pool,clock,linked,False)
        assert np.array_equal(y[eligible],actual)
        err = {}
        for k in ("R","U"):
            z = np.full(len(v),np.nan)
            x = np.array([r[clock]["x"][:21]+[r["bits"][k]]
                          if clock=="V" or ok else [np.nan]*22 for r,ok in zip(v,c)])
            for fold in sorted(set(f[s if clock=="F" else all_v])):
                test = (f==fold) & (c if clock=="F" else all_v)
                train = (f!=fold) & eligible
                assert not set(dates[train]) & set(dates[test])
                assert len(set(y[train]))==2 and np.isfinite(x[train]).all()
                z[test] = o.parameters(x[train],y[train],o.weights(dates[train]))(x[test])
            assert np.max(np.abs(z[eligible]-native[k]))<1e-10
            err[k] = (z-y)**2
        return err["U"]-err["R"]

    def score(diff,sel):
        w = o.weights(dates[sel])
        a,b = diff[sel],same[sel]
        return np.array([w@a,w@(a*b),w@(a*~b)])
    vv,cv,cf = forecast(all_v,"V"),forecast(c,"V"),forecast(c,"F")
    a,b,d = (score(vv,m) for m in (all_v,s,c))
    e,g,h = score(cv,s),score(cv,c),score(cf,c)
    first = np.array([b-a,d-b,g-d,h-g])
    other = np.array([b-a,g-e,e-b,h-g])
    avg = (first+other)/2
    for u in [first,other,avg]:
        assert np.max(abs(u.sum(axis=0)-(h-a)))<1e-12
        assert np.max(abs(u[:,0]-u[:,1]-u[:,2]))<1e-12
    names = ["dates","assessment","training","clock"]
    net = h[0]-a[0]
    dominant = [n for n,t1,t2 in zip(names,first[:,0],other[:,0])
                if min(t1*np.sign(net),t2*np.sign(net))>abs(net)/2]
    return (len(v),int(s.sum()),int(c.sum())),[a,b,d,e,g,h],first,other,avg,"+".join(dominant) or "none"


def show(x):
    return " ".join(f"{s:.9f}" for s in x)


def main(script,csv):
    p,views = o.load(script,csv)
    raw,_ = p.catalogue(Path(csv))
    v,f = [role.annotate(p,raw,k,views[k]) for k in "VF"]
    assert all(r["clean"] for r in v+f)
    core = {r["anchor"]:r for r in f}
    for r in v:
        if r["anchor"] in core:
            u = core[r["anchor"]]
            assert r["date"]==u["date"] and r["bits"]==u["bits"]
            assert r["V"]["y"]==u["F"]["y"]
            assert r["V"]["x"][19:] == u["F"]["x"][19:]
    sizes,vals,x,y,m,label = contrast(p,v,core,False)
    assert round(vals[0][0],8)==.00755927 and round(vals[-1][0],8)==-.00600560
    print("sizes V S C",*sizes)
    print("cell total same different")
    for name,val in zip(("V_V","V_S","V_C","C_S","C_C","F_F"),vals):
        print(name,show(val))
    for name,a in zip(("dates","assessment","training","clock"),m):
        print("average",name,show(a))
    print("net",show(vals[-1]-vals[0]))
    print("both paths: dates assessment training clock")
    print("assessment-first",show(x[:,0]))
    print("training-first",show(y[:,0]),label)
    for day in ["linked"]+sorted({r["date"] for r in v}):
        vv = [r for r in v if r["date"]!=day]
        cc = {k for k,r in core.items() if r["date"]!=day}
        _,z,i,j,mean,rule = contrast(p,vv,cc,day=="linked")
        print(day if day=="linked" else "omit "+day,show([z[0][0],z[-1][0]]),
              show(mean[:,0]),rule)


if __name__ == "__main__":
    main(*sys.argv[1:])
