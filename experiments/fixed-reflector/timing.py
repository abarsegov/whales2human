"""Time-only necessary speed bounds across single-launch doublets."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
import plane

SPEEDS = (5,10,20,40)


def times(row,two):
    ans = []
    for s in "AB":
        key = "t" if row["station"]==s else "p"
        a,b = sorted(int(row[key+k]) for k in "12")
        ans.extend((a,b) if two else (a,))
    return tuple(ans)


def ratio(low,high):
    assert low>0 and high>0
    return Q(1400)*max(0,low-high)/(low+high)


def bound(steps,eps):
    # Native frame differences. eps is the landmark allowance in frames.
    assert min(steps)>2*eps
    by = {}
    for k,s in enumerate("AB"):
        d = steps[k*len(steps)//2:(k+1)*len(steps)//2]
        by[s] = ratio(max(d)-2*eps,min(d)+2*eps)
    by["AB"] = ratio(Q(max(steps)-2*eps,101),Q(min(steps)+2*eps,99))
    return max((v,k) for k,v in by.items())


def feasible(obs,eps,speed):
    # Units are file seconds minus each station's first nominal time.
    # Variables are two true/nominal scale factors, n launches, n*m arrivals.
    n,m = len(obs),len(obs[0])
    size = 2+n+n*m
    eye = np.eye(size)
    scales = eye[:2]
    launch = eye[2:2+n]
    arrival = eye[2+n:].reshape(n,m,size)
    A = []
    for i,row in enumerate(obs):
        for j,frame in enumerate(row):
            s = 2*j//m
            rel = frame-obs[0][s*m//2]
            tag = scales[s]/16000
            a = arrival[i,j]
            A += [a-(rel+eps)*tag,(rel-eps)*tag-a]
            if i:
                delta = launch[i]-launch[i-1]
                d = a-arrival[i-1,j]
                A += [d-(1+speed/1400)*delta,(1-speed/1400)*delta-d]
        if i:
            A.append(launch[i-1]-launch[i])
    A = np.array(A)
    bounds = [(100/101,100/99)]*2+[(0,0)]+[(None,None)]*(size-3)
    sol = linprog(np.zeros(size),A_ub=A,b_ub=np.zeros(len(A)),bounds=bounds,method="highs")
    assert sol.status in (0,2),sol.message
    if sol.success:
        assert (A@sol.x).max()<1e-6
        assert abs(sol.x[2])<1e-6 and all(100/101-1e-6<=v<=100/99+1e-6 for v in sol.x[:2])
    return sol.success


def fmt(x):
    # Round the exact nonnegative lower bound down.
    t = floor(x*1000)
    return f"{t//1000}.{t%1000:03d}"


def report(label,rows,ms,two,show=False):
    eps = ms*16
    files = defaultdict(list)
    for row in rows:
        files[int(row["file"])].append(row)
    witness = []
    exact = {v:set() for v in SPEEDS}
    failed = {v:[] for v in SPEEDS}
    for f,group in sorted(files.items()):
        if len(group)<2:
            continue
        group.sort(key=lambda r:times(r,two)[0])
        obs = [times(r,two) for r in group]
        examined = []
        for i,j in combinations(range(len(obs)),2):
            diff = tuple(b-a for a,b in zip(obs[i],obs[j],strict=True))
            if min(diff)<=2*eps:
                raise ArithmeticError(("unresolved order",f,group[i]["id"],group[j]["id"],diff))
            v,key = bound(diff,eps)
            names = (group[i]["id"],group[j]["id"])
            examined.append((v,names,key,diff))
            if show:
                print("pair",two,ms,f,*names,*diff,key,fmt(v))
        v,names,key,diff = max(examined)
        witness.append((v,f,names))
        answers = []
        for s in SPEEDS:
            ok = feasible(obs,eps,s)
            assert not (ok and v>s),(s,f,v)
            if v>s:
                exact[s].add(group[0]["day"])
            if not ok:
                failed[s].append(f)
            answers.append("Y" if ok else "N")
        if show:
            print("witness",two,ms,f,*names,key,*diff,fmt(v),"LP","".join(answers))
    peak = max(witness,default=(Q(0),0,("-","-")))
    print("summary",label,"both" if two else "earlier",ms,"files",len(witness),
          "peak",fmt(peak[0]),peak[1],*peak[2],"dates>",*(len(exact[s]) for s in SPEEDS),
          "LP fails",*(len(failed[s]) for s in SPEEDS))
    for s in SPEEDS:
        print("limit",label,two,ms,s,"days",",".join(sorted(exact[s])) or "-",
              "LP rejects",",".join(map(str,failed[s])) or "-")


def main(folder):
    assert __debug__
    data,scenes = plane.inputs(folder)
    print("thresholds",*SPEEDS,"m/s. Frames follow A then B. LP Y indicates relaxation feasible")
    for two in (True,False):
        report("main",data,4,two,True)
        report("relaxed",data,8,two,True)
        for phase in ("parent","forward"):
            report(phase,[r for r in data if r["phase"]==phase],4,two)
        report("donor",[r for r in data if r["id"] in scenes and scenes[r["id"]]["donor"]!="-"],4,two)
    print("all arrival orders unambiguous and LP checks consistent with exact lower bounds")


if __name__=="__main__":
    main(*sys.argv[1:])
