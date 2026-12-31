"""What the first positive exposure and recording edges alone allow."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import sha1
from pathlib import Path
from types import ModuleType
import importlib.util
import subprocess
import sys

import numpy as np


spec = importlib.util.spec_from_file_location("support", Path(__file__).with_name("support.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
T = s.T
FIELDS = ("SEL_max_incr", "NS", "TS", "UPAS_2h")


def limits(path, tags):
    source = subprocess.check_output(["git","show",s.BASE+":experiments/buzz_rdx.py"],
                                     cwd=Path(__file__).resolve().parents[2])
    assert sha1(b"blob "+str(len(source)).encode()+b"\0"+source).hexdigest() == (
        "ce245e4c4a2843d21f7d0526db46562a5f74abec")
    mod = ModuleType("reader")
    sys.modules["reader"] = mod
    exec(compile(source, "buzz_rdx.py", "exec"), mod.__dict__)
    x = mod.XDR(Path(path))
    frame = x.pairs(x.parse())["mtab"]
    assert x.i == len(x.data)
    cols = {name.val: z for name,z in zip(frame.attr["names"].val, frame.val)
            if name.val in (*FIELDS,"datetime","ind")}
    assert len(cols) == 6
    assert [item.val for item in cols["datetime"].attr["tzone"].val] == ["GMT"]
    levels = [z.val for z in cols["ind"].attr["levels"].val]
    out = {}
    for key in tags:
        tag = levels.index(key)+1
        ix = np.where(cols["ind"].val == tag)[0]
        times = cols["datetime"].val[ix]
        assert len(ix) and np.all(np.isfinite(times))
        ms = np.rint(times*1000).astype(np.int64)
        mask = np.column_stack([cols[k].val[ix] for k in FIELDS]) > 0
        first = int(ms.min())
        last = int(ms.max())+T
        censor = min([last, *map(int, ms[mask.any(axis=1)])])
        out[key] = first,censor
        print(key, "samples pre positive_fields_at_first",
              len(ix), sum(ms < censor), int(mask[ms == censor].sum()))
    return out


def intersect(gaps, outer):
    windows = s.windows(gaps, outer)
    ordered = sorted(windows)
    starts = [w[0] for w in ordered]
    pairs = []
    for l,h,i,live in windows:
        lo = bisect_left(starts, l+s.DELTA-T-5)
        hi = bisect_right(starts, h+s.DELTA)
        for a,b,j,later in ordered[lo:hi]:
            a,b = max(l,a-s.DELTA), min(h,b-s.DELTA)
            if a <= b:
                pairs.append((a,b,live,later))
    return pairs


def phase(pairs, start, end):
    cols = []
    for idx in (2,3):
        intervals = [(max(r[0],start), min(r[1],end)) for r in pairs
                     if r[idx] and r[0] <= end and r[1] >= start]
        cols.append(s.residues(intervals))
    return np.column_stack(cols)


def direct(gaps, ranges, outer):
    # Independent direct iteration over integer q after each earlier end.
    # Only count if at least one of the two marks is a restart.
    pad = 2*int(outer)
    ends = [e for e,_ in gaps]
    selected = [set(),set()]
    def flags(q, e, z):
        ret = (q <= z+pad) & (z < q+T+(pad+1 if outer else 0)) & (
            20000-pad <= z-e <= 120000+pad)
        age = (q+pad >= e) & (q <= e+T+pad)
        return age & (ret | (z+pad >= q+T)), age & ret
    for e,z in gaps:
        if e > max(b for a,b in ranges.values())+pad:
            break
        if e+T+pad < min(a for a,b in ranges.values()):
            continue
        l = bisect_left(ends,e+2*T-2*pad)
        h = bisect_right(ends,e+4*T+2*pad)
        for j in range(l,h):
            other, nxt = gaps[j]
            if not (20000-pad <= z-e <= 120000+pad or 20000-pad <= nxt-other <= 120000+pad):
                continue
            q = np.arange(e-pad,e+T+pad+1,dtype=np.int64)
            ok, live = flags(q,e,z)
            ok2, later = flags(q+3*T,other,nxt)
            if ok.any() and ok2.any():
                selected[0].update(q[live & ok2].tolist())
                selected[1].update(q[ok & later].tolist())
    src = [np.array(sorted(a),dtype=np.int64) for a in selected]
    return {key: np.column_stack([np.bincount(x[(x >= a) & (x <= b)] % T, minlength=T)
                                  for x in src]) for key,(a,b) in ranges.items()}


def frontier(two):
    a,b = two
    z = {(i+k, j+l) for i,j in a for k,l in b}
    return sorted((i,j) for i,j in z if not any(x >= i and y >= j and (x,y) != (i,j)
                                                for x,y in z))


def main(path):
    tags = s.inputs()
    edges = limits(path,tags)
    for mode in ("separate","sum","outer"):
        outer = mode == "outer"
        pad = 2*int(outer)
        print(mode)
        both = defaultdict(list)
        for key, raw in tags.items():
            first,end = edges[key]
            alt,stop = next(v for k,v in edges.items() if k != key)
            gaps = s.spans(raw,mode)
            pairs = intersect(gaps,outer)
            ranges = {}
            for label,skew,guard in (("A",s.INF,20000),("pair20",20000,20000),
                                     ("pair0",0,20000),("A_relaxed",s.INF,0)):
                start = max(first,alt-skew)+100000-pad
                finish = min(end,stop+skew)-240000-guard+pad
                assert start < finish
                ranges[label] = (start,finish)
            check = direct(gaps,ranges,outer)
            for label,(a,b) in ranges.items():
                values = phase(pairs,a,b)
                assert np.array_equal(values,check[label])
                choices = set(map(tuple,values.tolist()))
                both[label].append(choices)
                print(key,label,"max_live_future", *values.max(axis=0))
        for label,choices in both.items():
            top = frontier(choices)
            print("combined", label, "best_floor", max(map(min,top)), "frontier", top)
    print("All 24 phase panels agree for both counts in every millisecond.")


if __name__ == "__main__":
    main(sys.argv[1])
