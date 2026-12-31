"""Challenge a fixed calibrated detector. No claims about unobserved animals."""
from fractions import Fraction as F

import numpy as np
from scipy.optimize import linprog

from inputs import checked, counts3
from fl75_vertices import extrema


def matrix(trials, n):
    hits = [[0]*3 for _ in range(3*n)]
    total = [0]*(3*n)
    for _,t,f in trials:
        j = min(t*n//10000,3*n-1)
        total[j] += 1
        if 0 <= f < 3:
            hits[j][f] += 1
    if not all(total) or not all(map(sum,hits)):
        return None, total, hits
    return [tuple(F(k,count) for k in row) for count,row in zip(total,hits,strict=True)],total,hits


def solve(cols,y,n,check=False):
    """Use an explicit response scale. The verifier eliminates this variable."""
    if cols is None or not all(any(c[j] for c in cols) for j in range(3)):
        return "unsupported", None
    A = np.array(cols,float).T
    obs = np.array(y,float)
    a = np.column_stack([A,-obs])
    a = np.vstack((a,np.r_[np.zeros(n),np.ones(len(cols)-n),0.]))
    objective = np.r_[2*np.ones(n),np.zeros(len(cols)-n+1)]
    rows = []
    for sign in (1,-1):
        opt = linprog(sign*objective,A_eq=a,b_eq=[0.,0.,0.,1.],bounds=(0,None),method="highs")
        if opt.status == 2:
            if check:
                assert extrema(cols,y,n) is None
            return "infeasible",None
        if opt.status == 3:
            return "unbounded",None
        assert opt.success, opt.message
        x, scale = opt.x[:-1], opt.x[-1]
        assert scale > 0 and x.min() >= -1e-9 and abs(x[n:].sum()-1) < 1e-9
        assert np.allclose(A @ x,scale*obs,atol=1e-9,rtol=0)
        assert abs(opt.fun*sign-2*x[:n].sum()) < 1e-9
        rows.append((float(2*x[:n].sum()),x))
    if check:
        other = extrema(cols,y,n)
        assert other and max(abs(float(d)-f[0]) for d,f in zip(other,rows,strict=True)) < 1e-8
    return "finite",rows


def toys():
    I = [(1,0,0),(0,1,0),(0,0,1)]
    for c,y,r in [(I,(1,1,1),1),(I,(3,1,2),2),
                  ([I[0],(0,F(1,2),F(1,2)),(0,F(1,2),F(1,2))],(2,1,1),2)]:
        status,rows = solve(c,y,1,True)
        assert status == "finite" and all(abs(v-r)<1e-10 for v,_ in rows)
    assert solve(c,(1,2,1),1,True)[0] == "infeasible"
    assert solve([I[0],I[1],I[1]],(1,2,1),1)[0] == "unsupported"
    assert solve([(1,1,1)]*3,(1,1,1),1)[0] == "unbounded"
    print("verified identity, asymmetric, dependent, infeasible, absent, unbounded")


def line(label, cols, y, n, check=False, show=False):
    status,ans = solve(cols,y,n,check)
    if ans is None:
        print(label,status)
        return None
    lo,hi = (z[0] for z in ans)
    print(label, f"{lo:.8f} {hi:.8f}" + (" exact check" if check else ""))
    if show:
        for objective,x in ans:
            print("input weights", " ".join(f"{v:.9f}" for v in x))
    return (lo,hi)


def score():
    toys()
    plants,groups,fields,raw = checked()
    y = counts3(fields)
    for n in (1,2,4):
        cols,total,hits = matrix(plants,n)
        print("denominators",total,"outputs",hits)
        val = line("bins per second "+str(n),cols,y,n,True,n==4)
    if val is None:
        print("primary not identified")
        return
    print("primary admits unity or less, spans 2.98",val[0]<=1,val[0]<=2.98<=val[1])
    line("raw pairs",cols,counts3(raw),4,True)
    for kind,ids in [("field",groups),("plant",sorted({e for e,_,_ in plants}))]:
        values = []
        for group in ids:
            if kind == "field":
                sample = cols
                target = counts3([v for v in fields if v[0]!=group])
            else:
                sample = matrix([row for row in plants if row[0]!=group],4)[0]
                target = y
            pair = line(f"omit {kind} {group}",sample,target,4)
            if pair is not None:
                values.append(pair)
        print(kind,"finite",len(values),"of",len(ids))
        if values:
            a,b = zip(*values)
            print("min-max by endpoint",*(f"{z:.8f}" for z in (min(a),max(a),min(b),max(b))))
            print("all lower above one",len(values)==len(ids) and min(a)>1,
                  "count admitting unity or less",sum(z<=1 for z in a))


if __name__ == "__main__":
    score()
