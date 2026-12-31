"""FL108. Positive actual depth-change contrasts under three perturbations."""
from dataclasses import dataclass
from itertools import permutations,combinations
from math import floor,fsum
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

sys.path.insert(0,str(Path(__file__).resolve().parent))
from early import GROUPS
from offsets import TAGS,sources,weight
from qualify import levels,verify_one,within
from reselect import BIG,marks_and_offsets


def motion(tr,t):
    return tr.at(t+30)-tr.at(t)


def count(tr,times,x=0.):
    return sum(motion(tr,a+x)>motion(tr,b+x) for a,b in zip(times[::2],times[1::2]))


def verify(tr,times,x,cap,n):
    ok,cost,_ = verify_one(tr,times,x)
    assert ok and within(cost,cap)
    changes = []
    for t in times:
        u = t+x
        assert tr.history(u)=='still' and tr.covered(u-30,u+30)
        changes.append(float(tr.z[floor((u+30)*tr.fs)])-float(tr.z[floor(u*tr.fs)]))
    assert n==sum(a-b>0 for a,b in zip(changes[::2],changes[1::2]))


def fixed(tr,ts,xs,cap):
    accepted = {}
    for x in xs:
        ok,cost,_ = levels(tr,ts,x)
        if ok and within(cost,cap):
            accepted.setdefault(count(tr,ts,x),x)
    for n,x in accepted.items():
        verify(tr,ts,x,cap,n)
    return min(accepted),max(accepted)


def permute(tr,ts,cap):
    data = {}
    for t in ts:
        data[t] = tr.at(t),tr.at(t)-tr.at(t-30),motion(tr,t)
    fixed_sum = fsum((-1)**j*data[t][2] for j,t in enumerate(ts))
    outcomes = {}
    valid = 0
    for right in permutations(ts[1::2]):
        v = list(zip(ts[::2],right))
        if any(abs(data[a][0]-data[b][0])>20 for a,b in v):
            continue
        costs = [sum(round(abs(data[a][i]-data[b][i])*1e6) for a,b in v) for i in (1,0)]
        costs.append(sum(round(abs(a-b)*1000) for a,b in v))
        if not within(costs,cap):
            continue
        valid += 1
        assert abs(fsum(data[a][2]-data[b][2] for a,b in v)-fixed_sum)<1e-9
        n = sum(data[a][2]>data[b][2] for a,b in v)
        outcomes.setdefault(n,[i for pair in v for i in pair])
    for n,seq in outcomes.items():
        verify(tr,seq,0.,cap,n)
    return (min(outcomes),max(outcomes)),valid


@dataclass
class Edge:
    i: int
    j: int
    cost: tuple
    wins: int


def edges(tr,rows,cap):
    for i,a in enumerate(rows):
        if a.role:
            continue
        for j,b in enumerate(rows):
            if not b.role or abs(a.time-b.time)<60:
                continue
            times = a.time,b.time
            ok,cost,_ = levels(tr,times,0.)
            if ok and within(cost,cap):
                yield Edge(i,j,cost,count(tr,times))


def exhaustive(es,rows,k,cap):
    scores = []
    assert k in (1,2)
    for selected in combinations(es,k):
        times = sorted(rows[i].time for e in selected for i in (e.i,e.j))
        if any(b-a<60 for a,b in zip(times,times[1:])):
            continue
        if within([sum(e.cost[q] for e in selected) for q in range(3)],cap):
            scores.append(sum(e.wins for e in selected))
    return min(scores),max(scores)


def constraint(es,rows,k,cap):
    # A span anchored at the earlier of any two conflicting times
    # contains both. Every pair of ends in a span is in conflict.
    a = np.zeros((4+len(rows),len(es)))
    a[0] = 1
    for j,e in enumerate(es):
        a[1:4,j] = e.cost
        for h,v in enumerate(rows):
            a[4+h,j] = sum(0<=rows[i].time-v.time<60 for i in (e.i,e.j))
    assert a[4:].max()==1
    upper = np.r_[k,cap,np.ones(len(rows))]
    lower = np.zeros_like(upper)
    lower[0] = k
    return LinearConstraint(csc_matrix(a),lower,upper)


def rematch(tr,rows,ts,cap):
    es = list(edges(tr,rows,cap))
    k = len(ts)//2
    constraint_rows = constraint(es,rows,k,cap)
    wins = np.asarray([e.wins for e in es],dtype=int)
    extremes = []
    for sign in (1,-1):
        fit = milp(sign*wins,integrality=1,bounds=Bounds(0,1),constraints=constraint_rows,
                   options={'time_limit':90.,'mip_rel_gap':0.})
        assert fit.status in (0,1)
        assert fit.status==0 or k==8
        if fit.x is not None:
            take = np.flatnonzero(fit.x>.5)
            assert len(take)==k
            assert np.max(np.abs(fit.x-np.rint(fit.x)))<1e-5
            n = sum(es[i].wins for i in take)
            assert abs(fit.fun-sign*n)<1e-6
            selected = [(rows[es[i].i],rows[es[i].j]) for i in take]
            chosen = [x.time for pair in selected for x in pair]
            verify(tr,chosen,0.,cap,n)
            print('min' if sign>0 else 'max',n,'optimal' if fit.status==0 else 'timeout witness',
                  'pairs',*('%d/%d'%(a.line,b.line) for a,b in selected))
        else:
            n = count(tr,ts)
            verify(tr,ts,0.,cap,n)
            print('timeout original',n,'outer bounds 0 through 8')
        orig = count(tr,ts)
        if fit.status==0:
            assert sign*n<=sign*orig
        extremes.append(min(n,orig) if sign>0 else max(n,orig))
    if k<8:
        assert tuple(extremes)==exhaustive(es,rows,k,cap)
    return tuple(extremes)


def summary(name,bounds,sizes):
    for omit in (False,True):
        groups = GROUPS[1:] if omit else GROUPS
        tags = [t for g in groups for t in g]
        def stat(tags,col):
            return fsum(v*bounds[t][col]/sizes[t] for t,v in weight(tags).items())
        n = sum(sizes[t] for t in tags)
        for j in (0,1):
            raw = sum(bounds[t][j] for t in tags)
            date = stat(tags,j)
            mean_all = fsum(stat(g,j) for g in groups)/len(groups)
            print(name,'omit061' if omit else 'all','low' if j==0 else 'high',
                  'count %d/%d dates %.8f groups %.8f'%(raw,n,date,mean_all))


def run(args):
    _,tracks,raw,schedules,_ = sources(*args)
    sizes = {}
    checks = {n:{} for n in ('parent','permute','shift','fresh')}
    for tag in TAGS:
        tr = tracks[tag]
        ts = schedules['parent'][tag]
        cap = levels(tr,ts,0.)[1]
        pool,xs,rows = marks_and_offsets(tag,tr,raw)
        sizes[tag] = len(ts)//2
        orig = count(tr,ts)
        verify(tr,ts,0.,cap,orig)
        perms,ways = permute(tr,ts,cap)
        shifts = fixed(tr,ts,xs,cap)
        print(tag,'parent',orig,'of',sizes[tag],'permutations',ways,perms,'shift',shifts)
        fresh = rematch(tr,rows,ts,cap)
        for name,q in zip(checks,[(orig,orig),perms,shifts,fresh]):
            assert q[0]<=orig<=q[1]
            checks[name][tag] = q
    assert sum(x[0] for x in checks['parent'].values())==13
    for name,bounds in checks.items():
        summary(name,bounds,sizes)
    print('original count, permutation sums, scalar witnesses, five exhaustive cross-checks passed')


if __name__=='__main__':
    run(sys.argv[1:])
