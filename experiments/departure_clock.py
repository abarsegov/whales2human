"""Separate depth annotation time from physical pressure at the first listed click."""
from collections import Counter
from dataclasses import replace
import importlib.util
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("dep", Path(__file__).with_name("departure_pressure.py"))
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
TAG, END, SHIFT = "sw15_091a", 6443.23, 11.23
USABLE = {"robust", "underwater", "surface", "indeterminate"}


def med(p,t):
    # Work in nanoseconds to get half-open time bounds without snapping bins.
    tc = round(float(t)*10**9)
    a = -((500000000-tc)//100000000)
    if a < 0 or a+10 > len(p) or not np.isfinite(p[a:a+10]).all():
        return np.nan
    return float(np.median(p[a:a+10]))


def late(e):
    return e.second==TAG and e.t0-15.5>END


def control(clicks, events, trace):
    windows = [(e.t0-135.5,max(e.t0+135.5,e.t1+130.5)) for e in events if e.second==TAG]
    bins = {}
    for t,z in clicks[TAG].T:
        if t<=END or not np.isfinite(z) or int(t//60) in bins:
            continue
        if any(a<=t<=b for a,b in windows):
            continue
        res = [abs(med(trace,t+q)-z) for q in [0,-SHIFT,SHIFT]]
        if np.isfinite(res).all():
            bins[int(t//60)] = res
    if not bins:
        print("No calibration marks")
        return False
    values = np.array(list(bins.values()))
    stats = np.median(values, axis=0)
    n = len(values)
    ok = int((values[:,0]<=5).sum())
    passed = n>=30 and stats[0]<=1 and stats[0]<min(stats[1:]) and ok>=.9*n
    print(f"Off-window bins {n}, raw within 5 m {ok}, medians raw/minus/plus in m",
          *(f"{v:.4f}" for v in stats), "pass",bool(passed))
    return passed


def stress(e, p):
    a,b = e.t0,e.t1
    lo,hi = a-30.5, max(a+30.5,b+10.5)
    if e.second.endswith("078c") and hi>=16346.25:
        return None
    if e.second==TAG and hi>=6432:
        if lo<=END:
            return None
        a,b,hi = a-SHIFT,b-SHIFT,hi-SHIFT
    if hi>=f.RELEASE.get(e.second[-4:],np.inf)-30:
        return None
    values = [med(p,a+i) for i in range(-30,31)]
    through = [med(p,a+i) for i in range(31,int(np.floor(b-a+1e-8))+1)]+[med(p,b)]
    if not np.isfinite(values+through).all():
        return None
    return min(values)>=20 and min(through)>=5, min(values[15:46])>=20 and values[45]-values[15]>=5


def main(path,*folders):
    clicks = f.read(Path(path))
    events = f.opportunities(clicks)
    pressure = f.pressure([Path(root) for root in folders])
    records = [(e,*f.classify(e,pressure)) for e in events]
    failures = [e for e,k,err in records if k=="discordant"]
    assert len(failures)==2
    late_rows = [e for e,k,err in records if err is not None and late(e)]
    recovered = [e for e in late_rows if abs(med(pressure[TAG],e.t1)-e.z)<=5]
    print("Discordances on post-skip 091a",sum(late(e) for e in failures),"of 2")
    print("Raw-depth agreement on comparable post-skip 091a",len(recovered),"of",len(late_rows))
    passed = control(clicks,events,pressure[TAG])
    rescue = passed and all(e in recovered for e in failures) and len(recovered)==len(late_rows)
    print("Separate reassessment permitted:",bool(rescue))
    for flag in [False,True]:
        valid, added, switched = [], [], 0
        for e,k,err in records:
            if e.gone()!=flag or err is None:
                continue
            z = med(pressure[e.second],e.t1 - (SHIFT if late(e) else 0))
            assert abs(abs(z-e.z)-err) < 1e-5
            if rescue and late(e):
                # Compare the annotation on the product clock above, then use
                # only sensor depth on the physical clock for event status.
                outcome, _ = f.classify(replace(e,z=z),pressure)
                if k=="discordant":
                    added.append(outcome)
                k = outcome
            if k in USABLE:
                valid.append(k)
                switched += int((z>2*(e.t1-e.t0))!=flag)
        print("Original", "flagged" if flag else "unresolved", "total comparable",len(valid),
              "classes",dict(sorted(Counter(valid).items())), "speed changes",switched)
        if rescue:
            print("  Added by raw annotation check",dict(sorted(Counter(added).items())))
    primary = [e for e,k,_ in records if not e.gone() and k=="robust"]
    assert len(primary)==1
    extra = [stress(e,pressure[e.second]) for e in primary]
    print("Primary extra cases",len(primary),"eligible wider",sum(x is not None for x in extra),
          "wide pass",sum(bool(x and x[0]) for x in extra),
          "deepening pass",sum(bool(x and x[1]) for x in extra))


if __name__ == "__main__":
    main(*sys.argv[1:])
