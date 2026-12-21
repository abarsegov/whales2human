"""Projected last-click probabilities. Same arguments as scheduled_click.py."""
from bisect import bisect_left,insort
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np

sc = runpy.run_path(str(Path(__file__).with_name("scheduled_click.py")))


def sweep(library,queries):
    # For each offset range count trains with at least one click in [lo,hi).
    points = sorted((t,i) for i,seq in enumerate(library) for t in seq)
    prior = [None]*len(library)
    recent,answer = [],np.zeros(len(queries),dtype=np.int64)
    k = 0
    for j in sorted(range(len(queries)),key=lambda j:queries[j][1]):
        lo,hi = queries[j]
        while k<len(points) and points[k][0]<hi:
            t,i = points[k]
            if prior[i] is not None:
                recent.pop(bisect_left(recent,prior[i]))
            prior[i] = t
            insort(recent,t)
            k += 1
        answer[j] = len(recent)-bisect_left(recent,lo)
    return answer


def intervals(starts,E,t,U,span):
    if t<=E:
        return
    for s in starts[bisect_left(starts,E+1-span):bisect_left(starts,t)]:
        for k,h in enumerate([U//4,2*U,4*U,8*U]):
            yield k,(max(E+1,t-h)-s,t-s)


def test():
    seq = [(0,2,7),(0,1,3),(0,)]
    starts = [-2,1,5]
    for t in range(-1,14):
        q = list(intervals(starts,0,t,4,7))
        prob = np.ones(4)
        for (k,_),n in zip(q,sweep(seq,[v for _,v in q])):
            prob[k] *= 1-n/len(seq)
        result = np.diff(np.r_[0.,1-prob])
        expected = np.zeros(5)
        for choice in product(seq,repeat=len(starts)):
            click = sorted(s+x for s,row in zip(starts,choice) for x in row)
            expected[sc["band"](click,0,t,4)] += 1/(len(seq)**len(starts))
        np.testing.assert_allclose(result,expected[1:],atol=1e-10)


def prepare(oc,ivs,ctx,x,meta):
    pause,d,source = meta[:3]
    days,index = np.unique(d,return_inverse=True)
    tag_day = {v["tag"]:v["date"] for v in ivs}
    assert all(tag_day[v["tag"]]==v["date"] for v in ivs)
    libraries = [[] for _ in days]
    starts = {}
    for tag,day in tag_day.items():
        rows = [r for r in ctx[tag]["group"] if r["focal"]==0]
        starts[tag] = sorted(r["start"] for r in rows)
        lib = libraries[list(days).index(day)]
        for r in rows:
            train = tuple(t-r["start"] for t in r["clicks"])
            assert train[0]==0 and all(a<b for a,b in zip(train,train[1:]))
            lib.append(train)
    span = max(seq[-1] for lib in libraries for seq in lib)
    loc,queries = [],[]
    ticks = x[:,:15]@np.arange(1,16)
    for z,i in enumerate(pause):
        v = ivs[i]
        E = v["E"]
        t = E+(2*int(ticks[z])-1)*oc.U//4
        for k,q in intervals(starts[v["tag"]],E,t,oc.U,span):
            loc.append(z*4+k)
            queries.append(q)
    hits = np.stack([sweep(lib,queries) for lib in libraries],axis=1)
    for i in np.linspace(0,len(queries)-1,17,dtype=int):
        lo,hi = queries[i]
        check = [sum(any(lo<=t<hi for t in row) for row in lib) for lib in libraries]
        np.testing.assert_array_equal(hits[i],check)
    sizes = np.array(list(map(len,libraries)))
    loc = np.array(loc)
    print("library rows, query count",sizes.sum(),len(loc))

    def project(held):
        train = np.array([not np.any(held[d==day]) for day in days])
        assert np.array_equal(train[index],~held)
        # Exclude all held dates and each snapshot's own date.
        donors = np.broadcast_to(train,(len(days),len(days))).copy()
        np.fill_diagonal(donors,False)
        assert not donors[:,~train].any() and not donors.diagonal().any()
        den = sizes@donors.T
        assert den.min()>0
        snapshots = index[loc//4]
        num = hits[:,train].sum(axis=1)-train[snapshots]*hits[np.arange(len(loc)),snapshots]
        prob = num/den[snapshots]
        assert np.all((prob>=0)&(prob<=1))
        miss = np.ones(len(x)*4)
        np.multiply.at(miss,loc,1-prob)
        y = np.diff(1-miss.reshape((-1,4)),axis=1,prepend=0.)
        assert y.min()>-1e-10 and y.sum(axis=1).max()<1+1e-10
        return y.clip(0,1)
    return project


def run(cu,oc,ivs,tags,ctx):
    x,meta = sc["table"](oc,ivs,tags,ctx,oc.U//2)
    pause,d,source,y,unknown,different = meta
    assert (len(x),sum(unknown),sum(different))==(10273,20,2490)
    project = prepare(oc,ivs,ctx,x,meta)
    def fold(held):
        other = project(held)
        roster = [x[:,:24],np.column_stack((x[:,:24],other)),x,np.column_stack((x,other))]
        train = (~held)&(unknown==0)
        assert set(pause[train]).isdisjoint(pause[held])
        return np.column_stack([sc["fit"](a[train],y[train],a[held]) for a in roster])

    def evaluate(label,p,y,unknown,gate):
        loss = (p-y[:,None])**2
        alt = (p-(y+unknown)[:,None])**2
        def contrasts(L):
            return L[:,[0,0,1,1]]-L[:,[1,2,2,3]]
        gains = contrasts(loss)
        bounds = np.stack([gains,np.minimum(gains,contrasts(alt)),
                           np.maximum(gains,contrasts(alt))],axis=1)
        print(label,"loss A P C PC",*loss.mean(axis=0).round(9))
        print("observed lower upper, columns P/A C/A C/P PC/P")
        print(bounds.mean(axis=0).round(9),flush=True)
        assert abs(gains[:,1].mean()-gate)<1e-7
        return bounds

    p = np.zeros((len(x),4))
    days = sorted(set(d))
    for day in days:
        p[d==day] = fold(d==day)
    b = evaluate("all",p,y,unknown,.00019661)
    day = np.stack([b[d==k].mean(axis=0) for k in days])
    print("equal date C/P PC/P",day.mean(axis=0)[:,2:].round(9))
    print("dates positive C/P PC/P",*(day[:,0,2:]>0).sum(axis=0),len(days))
    lowers = [b[:,1,2:].mean(axis=0),day[:,1,2:].mean(axis=0)]
    for s in ["S19A","S04"]:
        rows = b[source==s]
        print(s,"C/P PC/P",rows.mean(axis=0)[:,2:].round(9))
        lowers.append(rows[:,1,2:].mean(axis=0))
    held = source=="S04"
    t = evaluate("transfer",fold(held),y[held],unknown[held],.00015243)
    lowers.append(t[:,1,2:].mean(axis=0))
    lo,hi = cu["jack"]([b[d!=k,1,2].mean() for k in days],b[:,1,2].mean())
    passed = np.all(np.asarray(lowers)>0)
    print("C/P lower jackknife",round(lo,9),round(hi,9),"gate",passed,"stable",passed and lo>0)


if __name__=="__main__":
    test()
    run(*sc["prior"]["fp"]["load"](*map(Path,sys.argv[1:]),return_ctx=True))
