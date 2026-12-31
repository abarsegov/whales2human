"""All chronological disjoint assignments on the nominal S06 pressure panel."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

sys.path.insert(0,str(Path(__file__).resolve().parent))
import ticks as t


def graph(A,B):
    rows = []
    for s in range(int(B.ticks[0]//t.U)//120*120,int(B.ticks[-1]//t.U)+1,120):
        if s*t.U < B.ticks[0]:
            continue
        ea,a = t.features(A,s*t.U,60)
        eb,b = t.features(B,s*t.U,120)
        if ea==eb=="ok" and not t.copied(a[-1],b[-1]):
            rows.append(dict(time=s*t.U,a=a,b=b))
    # No future measurements in vertex or edge selection.
    edges = [(i,j) for j,v in enumerate(rows) for i,u in enumerate(rows[:j])
             if v["time"]-u["time"]<=900*t.U and t.compatible(u,v)]
    records = [t.minutes(B,r) for r in rows]
    score = {}
    for i,j in edges:
        if records[i] is None or records[j] is None:
            score[i,j] = None
        else:
            h,l = sorted((i,j),key=lambda k:-rows[k]["a"][1])
            diff = t.components(records[h][0])-t.components(records[l][0])
            score[i,j] = t.delta(diff)[[0,2,4]]
    return rows,score


def insert(table,key,ways,low,high):
    if key in table:
        n,a,b = table[key]
        table[key] = n+ways,np.minimum(a,low),np.maximum(b,high)
    else:
        table[key] = ways,low,high


EMPTY = {(0,0):(1,np.zeros(3),np.zeros(3))}


def paths(rows,score,mode):
    @lru_cache(None)
    def visit(j,available):
        if j==len(rows):
            return EMPTY
        assert len(available)<=7
        possible = [i for i in available if (i,j) in score]
        if mode=="wait" or not possible:
            possible.append(None)
        elif mode=="near":
            possible = possible[-1:]
        elif mode=="old":
            possible = possible[:1]
        out = {}
        for i in possible:
            later = (*available,j) if i is None else tuple(v for v in available if v!=i)
            if j+1<len(rows):
                later = tuple(v for v in later if rows[j+1]["time"]-rows[v]["time"]<=900*t.U)
            else:
                later = ()
            value = score.get((i,j))
            for (n,g),(count,lo,hi) in visit(j+1,later).items():
                change = 0 if value is None else value
                insert(out,(n+int(i is not None),g+int(value is not None)),count,lo+change,hi+change)
        return out
    ans = visit(0,())
    visit.cache_clear()
    return ans


def check(n,edges,complete):
    selected = [(i,j) for (i,j),v in edges.items() if v is not None or not complete]
    if not selected:
        return 0
    a = np.zeros((n,len(selected)))
    for k,(i,j) in enumerate(selected):
        a[[i,j],k]=1
    res = milp(-np.ones(len(selected)),integrality=1,bounds=Bounds(0,1),
               constraints=LinearConstraint(a,0,1), options={"mip_rel_gap":0.})
    assert res.success
    sol = np.rint(res.x)
    assert (a@sol<=1).all() and abs(sum(sol)+res.fun)<1e-8
    return int(sum(sol))


def combine(x,y):
    out = {}
    for (a,b),(m,v,w) in x.items():
        for (c,d),(n,u,z) in y.items():
            insert(out,(a+c,b+d),m*n,v+u,w+z)
    return out


def summary(days,mode):
    print("mode",mode)
    lower,upper = [],[]
    blocks = defaultdict(int)
    allraw,allgrades,ways = 0,0,1
    for day in sorted(days):
        table = days[day]
        num = sum(item[0] for item in table.values())
        ways *= num
        raw = max(k for k,g in table)
        mn,mx = min(g for k,g in table),max(g for k,g in table)
        blocks["090" if day=="091" else day] += mx
        allraw += raw
        allgrades += mx
        print(day,"max edges and grade range",raw,mn,mx,"assignments",num)
        eligible = [(a/g,b/g) for (k,g),(n,a,b) in table.items() if g>0]
        if mode!="wait":
            assert eligible
            lo,hi = np.min([v for v,w in eligible],axis=0),np.max([w for v,w in eligible],axis=0)
            lower.append(lo)
            upper.append(hi)
            print("day bounds 20 5 hidden",t.fmt(lo),"to",t.fmt(hi))
    print("total max edges, max grades, max by block, blocks with ten",allraw,allgrades,
          sorted(blocks.items()),sum(n>=10 for n in blocks.values()))
    if mode!="wait":
        a,b = np.mean(lower,axis=0),np.mean(upper,axis=0)
        print("equal-day bounds 20 5 hidden",t.fmt(a),"to",t.fmt(b),"assignments",ways)
        if mode in ("near","old"):
            assert ways==1
            np.testing.assert_allclose(a[1]-a[0],a[2],rtol=0,atol=1e-10)
        if mode=="near":
            assert (allraw,allgrades)==(55,54)
            np.testing.assert_allclose(a,[.313690,.342092,.028402],rtol=0,atol=1e-6)


def main(*args):
    assert __debug__
    tags = t.read(*args)
    modes = ["near","old","immediate","wait"]
    data = {mode:{} for mode in modes}
    total = 0
    for pair in t.PAIRS:
        day = pair[0][-4:-1]
        for a,b in (pair,pair[::-1]):
            rows,edges = graph(tags[a],tags[b])
            total += len(rows)
            print(b,"vertices, edges, incomplete edges",len(rows),len(edges),sum(v is None for v in edges.values()))
            for mode in modes:
                table = paths(rows,edges,mode)
                if mode=="wait":
                    assert check(len(rows),edges,False) == max(k for k,g in table)
                    assert check(len(rows),edges,True) == max(g for k,g in table)
                data[mode][day] = combine(data[mode].get(day,EMPTY),table)
    assert total==560
    for mode in modes:
        summary(data[mode],mode)
    print("all 20 edge-capacity checks match")


if __name__=="__main__":
    main(*sys.argv[1:])
