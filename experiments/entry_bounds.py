"""Cardinality certificates and exact assignment bounds for the #1070 diagnostic."""
from collections import Counter,defaultdict
from itertools import combinations,permutations
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0,str(Path(__file__).resolve().parent))
import entry_transfer as tr


def maximum(adj):
    # Augment a matching. Non-reached left plus reached right vertices cover
    # every edge and give an upper bound with exactly the matching's size.
    right = {}
    def visit(i,seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in right or visit(right[j],seen):
                right[j] = i
                return True
        return False
    for i in adj:
        visit(i,set())
    assert len(right)==len(set(right.values())) and all(j in adj[i] for j,i in right.items())
    L = set(adj)-set(right.values())
    R = set()
    for _ in range(len(adj)+1):
        R.update(j for i in L for j in adj[i])
        L.update(right[j] for j in R if j in right)
    cover = set(adj)-L
    assert all(i in cover or j in R for i in adj for j in adj[i])
    assert len(cover)+len(R)==len(right)
    return len(right)


def assign(n,m,cost,k,integer=True):
    if k==0:
        return []
    # Rows are n late plus m-k dummy. Columns m earlier plus n-k dummy.
    # Dummy/dummy is forbidden, hence exactly k real edges are chosen.
    N = n+m-k
    C = np.full((N,N),np.inf)
    C[:n,m:] = 0
    C[n:,:m] = 0
    for ij,v in cost.items():
        C[ij] = v
    r,p = linear_sum_assignment(C)
    assert np.array_equal(r,np.arange(N)) and sorted(p)==list(range(N))
    assert np.all(np.isfinite(C[r,p]))
    if integer:
        # Reassign row i to column p[j]. A cheaper permutation would contain
        # a cycle of negative cost. Verify no such cycle with integer arithmetic.
        w = C[:,p]-C[r,p,None]
        z = [[(j,int(v)) for j,v in enumerate(row) if np.isfinite(v)] for row in w]
        dist = [0]*N
        for _ in range(N):
            prev = dist[:]
            for i,row in enumerate(z):
                for j,v in row:
                    dist[j] = min(dist[j],prev[i]+v)
            if dist==prev:
                break
        assert all(dist[j]<=dist[i]+v for i,row in enumerate(z) for j,v in row)
    edges = [(i,int(j)) for i,j in enumerate(p[:n]) if j<m]
    assert len(edges)==k and all(x in cost for x in edges)
    return edges


def extrema(n,m,cost,k):
    vals = []
    for s in (1,-1):
        pairs = assign(n,m,{ij:s*v for ij,v in cost.items()},k)
        vals.append(sum(cost[p] for p in pairs))
    return tuple(vals)


def checks():
    rng = np.random.default_rng(1070)
    for n,m in [(1,1),(3,2),(2,4),(4,4),(5,4)]:
        for _ in range(12):
            cost = {(i,j):int(rng.integers(-50,51)) for i in range(n) for j in range(m)
                    if rng.random()<.55}
            adj = {i:[j for j in range(m) if (i,j) in cost] for i in range(n)}
            largest = maximum(adj)
            for k in range(min(n,m)+1):
                values = [sum(cost[z] for z in zip(I,J)) for I in combinations(range(n),k)
                          for J in permutations(range(m),k) if all(z in cost for z in zip(I,J))]
                assert bool(values)==(k<=largest)
                if values:
                    assert extrema(n,m,cost,k)==(min(values),max(values))
    print("60 enumerated graphs passed",flush=True)


def one(e,cases):
    A = [u for u in cases if u.late]
    B = [u for u in cases if not u.late]
    n,m = len(A),len(B)
    cost = {}
    mismatch = {}
    adj = {i:[] for i in range(n)}
    for i,a in enumerate(A):
        for j,b in enumerate(B):
            p,q = a.period,b.period
            if a.activity==b.activity and 4*max(p,q)<=5*min(p,q):
                adj[i].append(j)
                cost[i,j] = a.wait-b.wait
                mismatch[i,j] = abs(log(p/q))
    greedy = list(e.match(cases))
    k = maximum(adj)
    g = len(greedy)
    assert k>=g
    orig = sum(a.wait-b.wait for a,b in greedy)
    lo,hi = extrema(n,m,cost,g)
    best = assign(n,m,mismatch,k,False)
    near = sum(cost[z] for z in best)
    a,b = extrema(n,m,cost,k)
    assert lo<=orig<=hi and a<=near<=b
    return np.array([g,orig,lo,hi,k,near,a,b],dtype=np.int64)


def analyze(label,e,records,local=False):
    pools = defaultdict(list)
    for (date,rec),seq in records.items():
        pools[date,rec if local else ""].extend(e.opportunities(seq,Counter()))
    days = defaultdict(lambda:np.zeros(8,dtype=np.int64))
    for (date,rec),cases in sorted(pools.items()):
        days[date] += one(e,cases)
    for d,row in days.items():
        if row[4]:
            print("day",label,d,*row)
    g,orig,lo,hi,k,near,a,b = sum(days.values()).tolist()
    assert g>0 and k>=g
    nd = sum(int(r[4]>0) for r in days.values())
    print("bound",label,nd,g,orig/g/1000,lo/g/1000,hi/g/1000,k,near/k/1000,
          a/k/1000,b/k/1000,"structural",k<15 or nd<4,flush=True)
    return g,orig

def run(source,root,may):
    checks()
    m,e = tr.import_code(source)
    assert analyze("development",e,m.data(root,False))==(40,-9052900)
    views,_ = tr.views_for(m,root,may)
    primary,alt = (tr.recordings(views,flag) for flag in (False,True))
    assert analyze("primary",e,primary)==(14,542915)
    analyze("sameREC",e,primary,True)
    assert analyze("alternate",e,alt)[0]==14
    for day in ("091","100"):
        mix = {k:v for k,v in primary.items() if k[0]!=day}
        mix.update({k:v for k,v in alt.items() if k[0]==day})
        analyze("switch"+day,e,mix)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
