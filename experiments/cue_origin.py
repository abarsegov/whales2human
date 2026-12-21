"""Adversarial origins for earlier and mirrored cues. Same inputs as local_cue.py."""
import runpy
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path

import numpy as np

base = runpy.run_path(str(Path(__file__).with_name("local_cue.py")))
M = 200


def windows(points,step):
    # Units are hundredths of an original tick. A rotation step is 10 ms.
    # The first side uses (t-1,t-.2], the second [t+.2,t+1).
    for t,w in points.items():
        if w:
            yield 100*t-100*step,100*t-20*step,w,0
            yield 100*t+20*step-1,100*t+100*step-1,w,1


def evaluate(on,points,step):
    span = step*M
    starts = sorted(t*100 for t in on)
    queries = list(windows(points,step))
    actual = [0.,0.]
    for lo,hi,w,side in queries:
        if bisect_right(starts,hi)>bisect_right(starts,lo):
            actual[side] += w
    rows = np.zeros((M,2))
    flags = base["flags"]
    for grid in range(M):
        origin = grid*step
        blocks = defaultdict(list)
        for t in starts:
            blocks[(t-origin)//span].append(t)
        total = [0.,0.]
        for lo,hi,w,side in queries:
            k = (lo-origin)//span
            left = origin+k*span
            a = b = 0
            if k in blocks:
                a = flags(blocks[k],left,lo,hi,step).bit_count()
            if hi>=left+span and k+1 in blocks:
                b = flags(blocks[k+1],left+span,lo,hi,step).bit_count()
            total[side] += w*(M*(a+b)-a*b)
        rows[grid] = np.array(total)/(M*M)
    return np.array(actual),rows


def lookup(times,left,step):
    # Independent enumeration of all 200 simultaneous shifts. Query their
    # union using a sparse table of bitwise ORs over sorted shifted starts.
    entries = sorted((left+(t-left+step*j)%(step*M),1<<j) for t in times for j in range(M))
    positions = [t for t,b in entries]
    sparse = [[b for t,b in entries]]
    stride = 1
    while 2*stride<=len(entries):
        row = sparse[-1]
        sparse.append([x|y for x,y in zip(row,row[stride:])])
        stride *= 2
    def misses(a,b,side):
        bisect = bisect_right if side==0 else bisect_left
        i,j = bisect(positions,a),bisect(positions,b)
        if i==j:
            return 1.
        k = (j-i).bit_length()-1
        union = sparse[k][i] | sparse[k][j-(1<<k)]
        return 1-union.bit_count()/M
    return misses


def check(on,points,step,index):
    origin,span = step*index,M*step
    by_left = defaultdict(list)
    for t in on:
        start = 100*t
        by_left[start-(start-origin)%span].append(start)
    tables = {l:lookup(v,l,step) for l,v in by_left.items()}
    value = [0.,0.]
    for t,w in points.items():
        for side,(a,b) in enumerate(((-100,-20),(20,100))):
            lo,hi = t*100+a*step,t*100+b*step
            left = lo-(lo-origin)%span
            miss = 1.
            for l in [left,left+span]:
                if l in tables:
                    miss *= tables[l](lo,hi,side)
            value[side] += w*(1-miss)
    return value


def unit(on,points,step):
    actual,expected = evaluate(on,points,step)
    delta = actual-expected
    residuals = np.column_stack((delta,delta[:,0]-delta[:,1]))
    low,high = residuals.argmin(axis=0),residuals.argmax(axis=0)
    for index in sorted(set(low.tolist()+high.tolist()+[0,100])):
        verified = check(on,points,step,index)
        assert np.allclose(verified,expected[index],atol=1e-8,rtol=0)
    return actual,expected,residuals,low,high

def report(label,data,results,units,detail=True):
    counts = data[3]
    n = sum(counts[u] for u in units)
    scale = 100/n
    raw = sum(results[u][0] for u in units)*scale
    exp = sum(results[u][1] for u in units)*scale
    common = sum(results[u][2] for u in units)*scale
    lo = sum(results[u][2].min(axis=0) for u in units)*scale
    hi = sum(results[u][2].max(axis=0) for u in units)*scale
    print(label,"n",n,"lower",np.round(lo,6),"upper",np.round(hi,6),flush=True)
    if detail:
        print("raw",np.round(raw,6),"expected at 0 and 1 s",np.round(exp[[0,100],:].ravel(),6))
        print("common origin lower",np.round(common.min(axis=0),6),
              "upper",np.round(common.max(axis=0),6))
    return lo,hi,exp[[0,100],0]


def test():
    for t,side,is_hit in [(-100,0,0),(-20,0,1),(-19,0,0),(20,1,1),(100,1,0),(99,1,1)]:
        obs,e = evaluate([t],{0:1.},100)
        assert obs[side]==is_hit and obs[1-side]==0
    unit([-205,-199,-100,-20,20,99,100,212],{-1:1.,0:-.1,5:.5},100)


def run(paths):
    test()
    datasets = base["datasets"](*paths)
    for name,reference in [("S19A",[5.492640,6.028236]),("May",[4.231474,3.070703]),
                            ("screen",[4.059043,3.280308])]:
        data = datasets[name]
        step,on,points,counts,dates = data
        units = sorted(points)
        results = {}
        for u in units:
            results[u] = unit(on[u],points[u],step)
            print("witness",name,u,"min/max 10 ms indices",results[u][3],results[u][4],flush=True)
        lo,hi,zero = report(name,data,results,units)
        assert np.allclose(zero,reference,rtol=0,atol=1e-6)
        if name=="S19A":
            report("omit sw061b",data,results,[u for u in units if u!="sw061b"])
            group = dates
        else:
            group = {u:u[:6] for u in units}
        for date in sorted({dates[u] for u in units}):
            sub = [u for u in units if dates[u]==date]
            report(name+" "+date,data,results,sub,False)
        for key in sorted({group[u] for u in units}):
            left = [u for u in units if group[u]!=key]
            report(name+" omit "+key,data,results,left,False)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    run(list(map(Path,sys.argv[1:])))
