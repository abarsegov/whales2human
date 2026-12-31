"""Best achievable direction on each of the recorded return arcs."""
from collections import defaultdict
from pathlib import Path
import importlib.util
import math
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("selector",Path(__file__).with_name("selector.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def snapshots(root):
    original = s.forecast
    samples = []
    def capture(data,t):
        samples.append([s.direction(data,index) for index in (t,t-50,t+50)])
        return original(data,t)
    s.forecast = capture
    try:
        rows = s.rebuild(root)
    finally:
        s.forecast = original
    s.audit(rows)
    assert len(samples)==len(rows)*2
    return rows,samples


def optimum(now,old,y,lo,hi):
    along = old-(now@old)*now
    theta = math.atan2(np.linalg.norm(along),now@old)
    assert 0<theta<math.pi
    u = along/np.linalg.norm(along)
    center = math.atan2(y@u,y@now)
    angles = [lo*theta,hi*theta]
    if angles[0]<=center<=angles[1]:
        angles.append(center)
    def error(v):
        z = math.cos(v)*now+math.sin(v)*u
        return math.degrees(math.atan2(np.linalg.norm(np.cross(z,y)),z@y))
    exact = min(map(error,angles))
    # Independent slerp plus chord error. Every arc point is within
    # half a grid step of some candidate, so the loss is too.
    steps = 8192
    r = np.linspace(lo,hi,steps+1)
    t = math.acos(max(-1,min(1,now@old)))
    grid = (np.sin((1-r)*t)[:,None]*now+np.sin(r*t)[:,None]*old)/math.sin(t)
    norm = np.linalg.norm(grid-y,axis=1)
    upper = math.degrees(2*math.asin(min(1,float(norm.min())/2)))
    lower = upper-math.degrees(t)*(hi-lo)/(2*steps)
    assert lower-1e-7<=exact<=upper+1e-7
    return np.array([exact,upper,lower])


def fixtures():
    x = np.array([1.,0,0])
    z = np.array([0.,1,0])
    for y,want in [(x,18.),(z,36.),((x+z)/math.sqrt(2),0.),
                   (np.ones(3)/math.sqrt(3),math.degrees(math.asin(1/math.sqrt(3)))),
                   (np.array([0.,0,1]),90.),(-x,126.)]:
        assert abs(optimum(x,z,y,.2,.6)[0]-want)<1e-7
    print("six fixtures passed")


def score(rows,samples,early):
    results = defaultdict(list)
    for pos,(tag,source,other,curr,prior) in enumerate(rows):
        history,changed,hold,_ = prior if early else curr
        slow = s.slow(source)
        triple = samples[2*pos+int(early)]
        limits = ((.2,.4 if slow else .2),(.2,.4),(.2,1 if slow else .2),(.2,1),(0,1))
        choices = np.array([optimum(*triple,*z) for z in limits])
        assert choices[1,0]<=min(history,changed)+1e-7 and choices[4,0]<=hold+1e-7
        assert choices[0,0]>=choices[1,0]-1e-7 and choices[2,0]>=choices[3,0]-1e-7
        assert choices[1,0]>=choices[3,0]-1e-7 and choices[3,0]>=choices[4,0]-1e-7
        results[tag[:3]].append(np.c_[history-choices,hold-choices[:,0],
                                         np.full(5,history-min(history,changed))])
    means = {k:np.mean(v,axis=0) for k,v in results.items()}
    print("pre-call" if early else "at issue")
    for day,v in sorted(means.items()):
        print("date",day,"history savings",s.fmt(v[:,0]))
    tab = np.mean(list(means.values()),axis=0)
    assert np.max(abs(tab[:,4]-tab[0,4]))<1e-10
    if not early:
        assert abs(tab[0,4]-.5174084)<1e-7
    print("binary oracle",s.fmt([tab[0,4]]))
    print("rule best_over_history grid_lo grid_hi best_over_hold reaches_both")
    for i,name in enumerate(("slow_20_40","all_20_40","slow_20_100","all_20_100","all_0_100")):
        out = tab[i]
        print(name,s.fmt(out[:4]),bool(out[0]>=1 and out[3]>0))
        for drop in sorted(means):
            rem = np.mean([v[i] for k,v in means.items() if k!=drop],axis=0)
            print("omit",drop,name,s.fmt([rem[0],rem[3]]),bool(rem[0]>=1 and rem[3]>0))


if __name__=="__main__":
    fixtures()
    records,vectors = snapshots(Path(sys.argv[1]))
    for earlier in (False,True):
        score(records,vectors,earlier)
