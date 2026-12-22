"""Do the post-click shallow observations precede a later deep sample?"""
from collections import Counter
import importlib.util
from pathlib import Path
import sys

import numpy as np


spec = importlib.util.spec_from_file_location("norway",Path(__file__).with_name("norway_pressure.py"))
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)


def shallow(e,records,margin,bias):
    t,z = records[e.second]
    a,b = n.interval(e)
    return bool(((t>a+margin)&(t<b-margin)&(z+bias<10)).any())


def post(e,records,margin,bias):
    t,z = records[e.second]
    _,b = n.interval(e)
    j,k = t.searchsorted(b,"right")-1,t.searchsorted(b+600)
    if j<0 or k>=len(t) or (np.diff(t[j:k+1])!=60).any():
        return "incomplete",False,False
    i = (t>b+margin)&(t<b+600-margin)
    x = t[i]-b
    z = z[i]
    ok = z-bias>=20
    deep = z-bias>=200
    consecutive = ok[1:]&ok[:-1]
    down = bool(np.any(consecutive & (deep[1:]|deep[:-1])))
    early = bool(np.any(consecutive & (x[1:]<180-margin)))
    later = bool(np.any(z[:np.argmax(deep) if deep.any() else len(z)]+bias<10))
    # Verify with a streaming scan over raw minute values.
    last = None
    descended,soon,low,passed = False,False,False,False
    for tt,depth in zip(*records[e.second]):
        if not b+margin<tt<b+600-margin:
            continue
        if not passed and depth<10-bias:
            low=True
        if depth>=200+bias:
            passed=True
        if last is not None and min(last,depth)>=20+bias:
            if tt<b+180-margin:
                soon=True
            if max(last,depth)>=200+bias:
                descended=True
        last=depth
    assert (down,early,later)==(descended,soon,low)
    return "transition" if down else "no_transition",early,later


def run(data):
    cases = [e for e in n.f.opportunities(n.f.read(data/"clall.txt")) if e.day=="241"]
    records = n.table(data)
    selected = [[i for i,e in enumerate(cases) if shallow(e,records,dt,dz)]
                for dt,dz in [(3,5),(5,7)]]
    assert selected[0]==selected[1] and len(selected[0])==4
    events = [cases[i] for i in selected[0]]
    assert not any(e.gone() for e in events)
    print("Four identical cases in both shallow screens")
    for dt,dz in [(3,5),(5,7)]:
        rows = Counter()
        outcomes = Counter()
        for e in events:
            label = "deep" if e.z>=15 else "shallow" if e.z+5<10 else "uncertain"
            t,z = records[e.second]
            end = n.interval(e)[1]
            at = abs(t-end)<=3
            near = "none" if not at.any() else "within_5m" if abs(z[at][0]-e.z)<=5 else "discrepant"
            state,early,later = post(e,records,dt,dz)
            rows[e.shared,label,near,state,early,later] += 1
            outcomes[state] += 1
            if state!="incomplete":
                outcomes["two_20m_early"] += int(early)
                outcomes["shallow_again_before_first_observed_deep_or_end"] += int(later)
        print("Margin and bias",dt,dz,"summary",dict(sorted(outcomes.items())))
        print("near shared, t1 annotation class, minute check at t1, transition, early pair, later shallow, n")
        for row,value in sorted(rows.items()):
            print(*row,value)
    print("Consecutive-pair replay passed")


if __name__=="__main__":
    run(Path(sys.argv[1]))
