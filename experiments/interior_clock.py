"""Frozen held-out input sensitivity. Same arguments as projected_click.py."""
from pathlib import Path
import runpy
import sys

import numpy as np

pr = runpy.run_path(str(Path(__file__).with_name("projected_click.py")))
sc = pr["sc"]


def possible(rows,E,t,U):
    endpoints = sorted(x for r in rows for x in (r[0],r[-1]) if E<x<t)
    latest = endpoints[-1] if endpoints else E
    base = sc["band"](endpoints,E,t,U)
    codes = {base}
    # Insert at most one new latest pulse. All earlier interior clicks
    # can be omitted. No carrier limit is needed for this relaxation.
    for row in rows:
        if len(row)<3:
            continue
        lo = max(latest+1,row[0]+1)
        hi = min(t-1,row[-1]-1)
        short = 0
        for k,long in enumerate((U//4,2*U,4*U,8*U),1):
            if max(lo,t-long)<=min(hi,t-short-1):
                codes.add(k)
            short = long
    return base,codes


def check():
    for group in [[(-1,1,7)],[(0,3,5),(2,4,6)],[(1,3,8),(2,5)],[(0,),(1,2)]]:
        fixed = {x for r in group for x in (r[0],r[-1])}
        free = sorted({x for r in group if len(r)>=3 for x in range(r[0]+1,r[-1])})
        for E in range(3):
            for t in range(-1,11):
                hit = set()
                for mask in range(2**len(free)):
                    z = sorted(fixed|{x for k,x in enumerate(free) if mask&(1<<k)})
                    hit.add(sc["band"](z,E,t,4))
                base,codes = possible(group,E,t,4)
                assert codes==hit and base==sc["band"](sorted(fixed),E,t,4)


def assignment(oc,ctx,ivs,x,pause):
    calls = {k:[r["clicks"] for r in c["group"] if r["focal"]==0]
             for k,c in ctx.items()}
    cache = {}
    allowed = np.zeros((len(x),5),bool)
    original = (x[:,24:28]@np.arange(1,5)).astype(int)
    k = (x[:,:15]@np.arange(1,16)).astype(int)
    delete,reverse = [],[]
    for j,i in enumerate(pause):
        E = ivs[i]["E"]
        if i not in cache:
            cache[i] = [r for r in calls[ivs[i]["tag"]] if r[-1]>E and r[0]<E+8*oc.U]
        rows = cache[i]
        t = E+(2*int(k[j])-1)*oc.U//4
        base,codes = possible(rows,E,t,oc.U)
        flipped = sorted(r[0]+r[-1]-v for r in rows for v in r)
        rev = sc["band"](flipped,E,t,oc.U)
        assert {original[j],rev,base}<=codes
        delete.append(base)
        reverse.append(rev)
        allowed[j,list(codes)] = True
    return np.column_stack([original,delete,reverse]),allowed


def evaluate(label,y,miss,codes,allowed,pred,gate):
    # pred columns P, PC without a pulse, PC with pulse codes 1 through 4
    losses = (pred[:,:,None]-(y[:,None,None]+miss[:,None,None]*np.arange(2)))**2
    values = losses[:,:1]-losses[:,1:]
    idx = np.arange(len(codes))
    chosen = values[idx[:,None],codes]
    changed = (codes[:,1:]!=codes[:,0,None]).sum(axis=0)
    overall = np.column_stack([chosen[:,:,0],chosen.min(axis=2),chosen.max(axis=2),
                               np.where(allowed,values.min(axis=2),np.inf).min(axis=1),
                               np.where(allowed,values.max(axis=2),-np.inf).max(axis=1)])
    avg = overall.mean(axis=0)
    assert abs(avg[0]-gate)<1e-7
    assert np.all(overall[:,9,None]<=overall[:,:9]+1e-14)
    assert np.all(overall[:,10,None]>=overall[:,:9]-1e-14)
    print(label,"n",len(codes),"changed delete/reverse, any editable",*changed,
          int((allowed.sum(axis=1)>1).sum()))
    print("observed / low / high, original delete reverse, outer",*avg.round(9))
    return overall


def run(cu,oc,ivs,tags,ctx):
    x,meta = sc["table"](oc,ivs,tags,ctx,oc.U//2)
    pause,d,source,y,unknown,_ = meta
    project = pr["prepare"](oc,ivs,ctx,x,meta)
    codes,allowed = assignment(oc,ctx,ivs,x,pause)
    def fold(held):
        train = (~held)&(unknown==0)
        assert set(d[train]).isdisjoint(d[held])
        p = project(held)
        design = np.column_stack((x[:,:24],p))
        base = sc["fit"](design[train],y[train],design[held])
        pc = np.column_stack((x,p))
        test = np.tile(pc[held],(5,1))
        test[:,24:28] = np.repeat(np.vstack([np.zeros(4),np.eye(4)]),held.sum(),axis=0)
        table = sc["fit"](pc[train],y[train],test).reshape((5,-1)).T
        return np.column_stack([base,table])
    pred = np.zeros((len(x),6))
    days = sorted(set(d))
    for day in days:
        pred[d==day] = fold(d==day)
    gains = evaluate("all",y,unknown,codes,allowed,pred,.000128934)
    dates = np.stack([gains[d==day].mean(axis=0) for day in days])
    print("equal day",*dates.mean(axis=0).round(9))
    print("positive dates",*(dates[:,:3]>0).sum(axis=0),len(days))
    for s in ["S19A","S04"]:
        print(s,*gains[source==s].mean(axis=0).round(9))
    held = source=="S04"
    transfer = evaluate("transfer",y[held],unknown[held],codes[held],allowed[held],
                        fold(held),.000242164)
    minimal = np.minimum(gains.mean(axis=0),transfer.mean(axis=0))
    print("positive on deletion",minimal[4]>0,"positive under outer",minimal[9]>0)


if __name__=="__main__":
    check()
    run(*sc["prior"]["fp"]["load"](*map(Path,sys.argv[1:]),return_ctx=True))
