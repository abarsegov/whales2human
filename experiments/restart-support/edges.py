"""Rebuild issue eligibility from start order, independent of gap intersections."""
from collections import Counter
from pathlib import Path
from bisect import bisect_left
import importlib.util
import math
import sys
import types
import subprocess

import numpy as np


spec = importlib.util.spec_from_file_location("censor", Path(__file__).with_name("censor.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
s = c.s
T = 60000


def calendar(path, keys):
    # The original XDR bytes have already been pinned by c.limits.
    data = subprocess.check_output(["git", "show", s.BASE+":experiments/buzz_rdx.py"],
                                   cwd=Path(__file__).resolve().parents[2])
    mod = types.ModuleType("rdx_second")
    sys.modules["rdx_second"] = mod
    exec(compile(data, "buzz_rdx.py", "exec"), mod.__dict__)
    dec = mod.XDR(Path(path))
    tbl = dec.pairs(dec.parse())["mtab"]
    fields = {k.val: v for k,v in zip(tbl.attr["names"].val, tbl.val)}
    levels = fields["ind"].attr["levels"].val
    out = {}
    for key in keys:
        ts = []
        active = []
        for i,z in enumerate(fields["ind"].val):
            if levels[int(z)-1].val != key:
                continue
            t = round(float(fields["datetime"].val[i])*1000)
            ts.append(t)
            values = [float(fields[k].val[i]) for k in ("NS", "UPAS_2h", "SEL_max_incr", "TS")]
            if any(math.isfinite(v) and v > 0 for v in values):
                active.append(t)
        assert len(set(ts)) == len(ts)
        out[key] = min(ts), min(active+[max(ts)+60000])
    return out


def events(raw):
    rows = sorted((round(float(a/1000)*1000), round((float(a/1000)+float(d/1000))*1000))
                  for a,d in raw)
    merged = []
    for lo,hi in rows:
        if merged and lo <= merged[-1][1]:
            merged[-1] = (merged[-1][0],max(hi,merged[-1][1]))
        else:
            merged.append((lo,hi))
    nom = s.union([(round(a),round(a)+round(d)) for a,d in raw])
    assert len(merged) == len(nom)
    largest = max(abs(k-j) for pair,ref in zip(merged,nom) for k,j in zip(pair,ref))
    print("binary64 spans max endpoint deviation ms",len(merged), largest)
    assert largest <= 1
    return tuple(zip(*merged))


def flags(q, starts, ends):
    i = bisect_left(starts,q)
    if not i or not q-T <= ends[i-1] <= q:
        return -1
    if i == len(starts) or starts[i] >= q+T:
        return 0
    return 1 if 20000 <= starts[i]-ends[i-1] <= 120000 else -1


def direct(starts,ends,lo,hi):
    # Every integer phase cell on which the vector of eligible issues
    # is constant. 180 s leaves the same set of residues.
    cuts = {0,T,lo%T,(hi+1)%T}
    for a,b in zip(starts,ends):
        cuts.update(((a+1)%T,b%T,(b+1)%T))
    phases = sorted(cuts)
    hist = Counter()
    u = np.array(starts+(10**17,), dtype=np.int64)
    v = np.array((-10**17,)+ends, dtype=np.int64)

    def status(q):
        k = np.searchsorted(u,q,side="left")
        ok = (k > 0) & (v[k] >= q-T) & (v[k] <= q)
        restart = (u[k]-v[k] >= 20000) & (u[k]-v[k] <= 120000)
        return np.where(ok, np.where(u[k] >= q+T, 0, np.where(restart,1,-1)), -1)

    ticks = np.arange(lo//T, hi//T+1, dtype=np.int64)*T
    for i in range(0,len(phases)-1,128):
        batch = phases[i:min(i+128,len(phases)-1)]
        q = ticks[:,None]+np.array(batch)
        a,b = status(q),status(q+180000)
        both = (a >= 0) & (b >= 0) & (q >= lo) & (q <= hi)
        live = np.sum(both & (a==1),axis=0)
        later = np.sum(both & (b==1),axis=0)
        for j,k in enumerate(batch):
            hist[int(live[j]),int(later[j])] += phases[i+j+1]-k
    assert sum(hist.values()) == T
    return hist


def breakpoints(starts, ends, lo, hi):
    # A separate time-domain pass. Evaluate both ends of every cell
    # in absolute time with scalar binary searches. Combine adjacent
    # phase bins with the same scores by a difference array.
    ticks = {lo, hi+1}
    for a,b in zip(starts,ends):
        for change in (a+1, a-T+1, b, b+T+1):
            for q in (change,change-180000):
                if lo <= q <= hi:
                    ticks.add(q)
    out = np.zeros((T+1,2),dtype=np.int64)
    times = sorted(ticks)
    for start, stop in zip(times,times[1:]):
        def at(t):
            return (flags(t, starts,ends),flags(t+180000,starts,ends))
        z = at(start)
        assert z == at(stop-1)
        if min(z) < 0 or max(z) < 1:
            continue
        a,b = start%T, stop%T
        out[0] += (stop//T-start//T)*np.array(z)
        out[a] += z
        out[b] -= z
    return Counter(map(tuple, np.cumsum(out[:-1],axis=0).tolist()))


def main(path):
    tags = s.inputs()
    limits = c.limits(path,tags)
    assert limits == calendar(path,tags)
    totals = {}
    for key, raw in tags.items():
        start, stop = limits[key]
        other, end = next(z for name,z in limits.items() if name != key)
        low = max(start,other-20000)
        high = min(stop,end+20000)
        windows = {
            "pair": (low+100000,high-260000),
            "no_guard": (low+100000,high-240000),
            "no_guard_or_initial_cut": (low-80000,high-240000),
            "paired_start_only": (low+100000,stop-260000),
            "paired_end_only": (start+100000,high-260000),
        }
        starts, ends = events(raw)
        print(key)
        for name,(lo,hi) in windows.items():
            hist = direct(starts,ends,lo,hi)
            assert hist == breakpoints(starts,ends,lo,hi)
            totals.setdefault(name,[]).append(hist)
            print(name, "live future phase_count", sorted((x,y,w) for (x,y),w in hist.items()))
    for name,(a,b) in totals.items():
        combined = Counter()
        for (i,j),n in a.items():
            for (k,l),m in b.items():
                combined[i+k,j+l] += n*m
        assert sum(combined.values()) == T*T
        print("combined",name,"frontier",c.frontier([set(a),set(b)]),
              "passing_phase_pairs",sum(w for pair,w in combined.items() if min(pair) >= 5))
    print("calendar, event endpoints and phase multiplicities checked")


if __name__ == "__main__":
    main(sys.argv[1])
