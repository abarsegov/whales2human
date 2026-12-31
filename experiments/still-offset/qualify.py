"""FL102. Keep only clock shifts compatible with the frozen matching rules."""
from math import ceil, floor, fsum
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offsets import TAGS, boundaries, curves, direct, grid, group, sources, value, weight

POLICIES = ('fixed','eligible','nominal','concurrent')


def levels(tr,times,x):
    depth = [tr.at(t+x) for t in times]
    previous = [tr.at((t+x)-30.) for t in times]
    move = [d-a for d,a in zip(depth,previous)]
    diffs = [[abs(a-b) for a,b in zip(seq[::2],seq[1::2])] for seq in (move,depth,times)]
    budget = tuple(sum(round(v*w) for v in col) for col,w in zip(diffs,(10**6,10**6,1000)))
    ok = max(diffs[1])<=20 and all(tr.history(t+x)=='still' for t in times)
    return ok,budget,tuple(map(fsum,diffs))


def within(cost,limit):
    return all(a<=b for a,b in zip(cost,limit))


def valid(selected,base,nominal):
    return (True,selected[0],selected[0] and within(selected[1],nominal[1]),
            selected[0] and base[0] and within(selected[1],base[1]))


def verify_one(tr,ts,x):
    ordered = sorted(ts)
    assert all(b-a>=60 for a,b in zip(ordered,ordered[1:]))
    ok = True
    cap = [0,0,0]
    diffs = []
    for i in range(0,len(ts),2):
        pair = []
        for t in ts[i:i+2]:
            end = t+x
            assert tr.covered(end-30,end+30)
            begin = end-30
            a,b,c = [float(tr.z[int(u*tr.fs)]) for u in (begin,end,end+30)]
            lo,hi = min(a,b),max(a,b)
            for j in range(int(begin),int(end)+1):
                if begin<=j<=end:
                    z = float(tr.z[int(j*tr.fs)])
                    lo,hi = min(lo,z),max(hi,z)
            ok &= lo>=10 and hi<=400 and hi-lo<=2
            pair.append((b-a,b,t,(c-b)-(b-a)))
        other,wearer = pair
        ok &= abs(other[1]-wearer[1])<=20
        for k,w in enumerate((1000000,1000000,1000)):
            cap[k] += round(abs(other[k]-wearer[k])*w)
        diffs.append((other[-1]-wearer[-1],abs(wearer[-1])-abs(other[-1])))
    return ok,cap,tuple(fsum(column)/len(diffs) for column in zip(*diffs))


def audit(tr,ts,ps,x,policy):
    ok,cost,metrics = verify_one(tr,ts,x)
    if policy!='fixed':
        assert ok
    if policy in ('nominal','concurrent'):
        good,limits,_ = verify_one(tr,ps,0. if policy=='nominal' else x)
        assert good and all(cost[j]<=limits[j] for j in range(3))
    return metrics


def run(args):
    _,tracks,_,schedules,_ = sources(*args)
    selected,parent = schedules['guard-Rmin'],schedules['parent']
    fixture = {}
    for ln in Path(args[0]).read_text(encoding='utf-8').splitlines():
        fields = ln.split()
        if fields[:1]==['witness'] and fields[1] in ('guard-Rmin','parent'):
            fixture[fields[1],fields[2]] = tuple(map(float,fields[7:10]))
    points = {-1.,0.,1.}
    for tag in TAGS:
        tr = tracks[tag]
        times = sorted(set(selected[tag]+parent[tag]))
        points.update(grid(tr,times))
        for t in times:
            points.update(boundaries(lambda x:ceil((t+x)-30.)))
            points.update(boundaries(lambda x:floor(t+x)))
        for name in ('guard-Rmin','parent'):
            ok,cost,raw = levels(tr,schedules[name][tag],0.)
            assert ok and all(abs(v-w)<.000001 for v,w in zip(raw,fixture[name,tag]))
    xs = sorted(points)
    print('joint grid',len(xs),'all tag costs verified')
    scores,flags = {},{}
    for tag in TAGS:
        tr = tracks[tag]
        ts,ps = selected[tag],parent[tag]
        nominal = levels(tr,ps,0.)
        decisions = [valid(levels(tr,ts,x),levels(tr,ps,x),nominal) for x in xs]
        flags[tag] = np.array(decisions,dtype=bool)
        scores[tag] = curves(tr,ts,xs)
        assert all(decisions[xs.index(0.)])
        print(tag,'admissible grid entries',*(int(v) for v in flags[tag].sum(axis=0)))
    w = weight(TAGS)
    for p,name in enumerate(POLICIES):
        print(name)
        previous = None
        for mode in ('all','date','tag'):
            vals = []
            for metric in (0,1):
                for choose in (np.argmin,np.argmax):
                    shifts,sub = {},[]
                    for tags in group(TAGS,mode).values():
                        allowed = np.nonzero(np.logical_and.reduce([flags[k][:,p] for k in tags]))[0]
                        arr = sum(w[k]*scores[k][allowed,metric] for k in tags)
                        loc = int(choose(arr))
                        sub.append(float(arr[loc]))
                        shifts.update({k:xs[int(allowed[loc])] for k in tags})
                    direct_value = value(tracks,selected,shifts,metric)
                    audit_value = fsum(w[k]*audit(tracks[k],selected[k],parent[k],shifts[k],name)[metric]
                                       for k in TAGS)
                    assert abs(direct_value-fsum(sub))<1e-10 and abs(audit_value-direct_value)<1e-10
                    vals.append(direct_value)
                    if mode=='tag' and metric==1 and choose is np.argmax:
                        # Decimal repr roundtrips at each step boundary.
                        print('H maximum shifts in tag order',*(repr(shifts[k]) for k in TAGS))
            if previous is not None:
                assert all((a<=b+1e-10 if i%2==0 else a>=b-1e-10)
                           for i,(a,b) in enumerate(zip(vals,previous)))
            previous = vals
            print(mode,'R [%+.8f,%+.8f] H [%+.8f,%+.8f]'%tuple(vals))
        if name=='fixed':
            assert tuple(round(v,8) for v in vals)==(.68578558,1.27983330,-.30019310,.07331282)
        print('positive H feasible',vals[-1]>0)
    print('all scalar history, cap and witness checks passed')


if __name__=='__main__':
    run(sys.argv[1:])
