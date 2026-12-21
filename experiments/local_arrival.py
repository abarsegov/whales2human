"""Local timing control for arrival_may.py. Same four command line arguments."""
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np

base = runpy.run_path(str(Path(__file__).with_name("arrival_may.py")))
inner, outer = base["INNER"], base["OUTER"]


def rotate(w, o, low, high):
    """Integrate over one common rotation of all o in a block. w may lie outside."""
    length = high - low
    if not length:
        h, m = base["observed"](w, o)[:2]
        return [Counter({k:F(1)}) for k in (h,m,h+m,h-m)]
    events = defaultdict(lambda: [0,0])
    events[0]
    events[length]
    for b in w:
        for i,(left, right) in enumerate(((b-outer,b-inner), (b+inner,b+outer))):
            l, r = max(low,left), min(high,right)
            if r <= l:
                continue
            for a in o:
                start = (l-a) % length
                stop = start + r-l
                events[start][i] += 1
                events[min(stop,length)][i] -= 1
                if stop > length:
                    events[0][i] += 1
                    events[stop-length][i] -= 1
    out = [Counter() for _ in range(4)]
    h = m = prev = 0
    for edge, (dh,dm) in sorted(events.items()):
        if edge > prev:
            for dest, k in zip(out,(h,m,h+m,h-m)):
                dest[k] += (edge-prev)/length
        h, m, prev = h+dh, m+dm, edge
        assert h >= 0 and m >= 0
    assert h == m == 0 and all(sum(t.values()) == 1 for t in out)
    # Independent check. The marginal CDF of each shifted onset is uniform
    # on this block regardless of how many onsets are rotated together.
    def cdf(x):
        return max(0,min(1,(x-low)/length))
    for table,(x,y) in zip(out, [(-outer,-inner),(inner,outer)]):
        expected = len(o)*sum(cdf(b+y)-cdf(b+x) for b in w)
        assert expected == sum(k*v for k,v in table.items())
    return out


def blocks(items, offset):
    rows = []
    for date, name, span, w, o in items:
        groups = defaultdict(list)
        for a in o:
            assert 0 <= a <= span
            left = offset + 2*((a-offset)//2)
            if left == span and span > 0:
                left -= 2
            bounds = max(0,left), min(span,left+2)
            assert bounds[0] <= a <= bounds[1]
            groups[bounds].append(a)
        total = np.zeros(6, dtype=int)
        for (left,right), other in sorted(groups.items()):
            wearer = [b for b in w if left-outer <= b <= right+outer]
            obs = base["observed"](wearer,other)
            total += obs
            rows.append(((date,name,left,right),obs,rotate(wearer,other,left,right)))
        assert np.array_equal(total,base["observed"](w,o))
    return rows


def inputs(code, s19, loader, root):
    base["checked"](code,"7ee893a44cf009f13987e6fb8c85628789c174c8fec05842042a01f6874584ea")
    a = runpy.run_path(str(code))
    records = a["read"](s19)
    for key in ("DEV","REUSED"):
        source, _, _ = a["prepare"](records, a[key])
        def rel(row, who):
            return [F(float(v))-F(float(row["lo"])) for v in row[who]]
        yield key, [(r["date"],r["key"],F(float(r["span"])),rel(r,"w"),rel(r,"o"))
                    for r in source]
    yield "May", base["sample"](base["may"](loader,root)[0])


if __name__ == "__main__":
    assert rotate([F(0)],[F(0),F(1)],F(0),F(2))[1][1] == F(9,20)
    assert rotate([F(21,10)],[F(1)],F(0),F(2))[0][1] == F(1,5)
    for label, items in inputs(*map(Path,sys.argv[1:])):
        for offset in [0,1]:
            result = blocks(items,offset)
            print(label, "grid offset",offset,"s. Counts below refer to occupied blocks.")
            base["compare"](label,result)
