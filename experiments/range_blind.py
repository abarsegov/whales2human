"""Use all shared stretches in the Norwegian pair. No maker cue, even for selection."""
from fractions import Fraction as Q
import hashlib
import importlib.util
from pathlib import Path
import sys

import numpy as np


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


n = load("names", Path(__file__).with_name("range_names.py"))
c = n.c


def extract(source, path):
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == c.r.SHA
    m = load("upstream", source)
    clicks = m.read(path)
    (a, za), (b, zb) = clicks[m.TEST[0]], clicks[m.TEST[1]]
    b = b + 4230
    runs = m.bouts(a, b)
    assert len(runs) == 50
    t, d = np.asarray([np.median(run, 0) for run in runs]).T
    z = np.asarray([np.nanmedian(abs(np.interp(run[:,0], a, za) -
                                     np.interp(run.sum(1), b, zb))) for run in runs])
    assert np.isfinite(z).all() and np.all(np.diff(t) >= 0)
    times = [Q(float(x)) for x in t]
    blocks = np.cumsum([0] + [int(y-x > 600) for x,y in zip(times, times[1:])])
    end = sorted(set(times) | {x-3600 for x in times})
    probes = end + [(x+y)/2 for x,y in zip(end, end[1:])]
    masks = {tuple(not(s <= x < s+3600) for x in times) for s in probes}
    masks.discard((True,)*len(t))
    # Positive seed here only fixes enumeration order. Both signs are always searched.
    return (t, d, z, np.ones(len(t)), blocks), [np.asarray(v) for v in sorted(masks)]


def grid(data, active):
    t, d, z, _, _ = data
    origin = (t.min()+t.max())/2
    offsets, slopes = np.meshgrid(np.arange(-100,101)/100, np.arange(-50,51)/1e6)
    o, p = offsets.ravel(), slopes.ravel()
    for i in np.flatnonzero(active):
        ok = abs(d[i]-o-p*(t[i]-origin)) > max(0.,z[i]/1500-.020)
        o, p = o[ok], p[ok]
    if not len(o):
        return 0, None
    span, _ = c.r.span(data, active, origin, (o,p))
    return len(o), span


def compute(data, active, goal):
    count, span = grid(data, active)
    original = c.inputs(data, active)
    cells = list(n.feasible(original))
    if not cells:
        assert count == 0
        return "infeasible", count, span, 0, None
    state = "covered"
    for _,rows,poly in cells:
        status, pt = n.decide(rows, poly, goal)
        if status == "witness":
            neg = sum(c.travel(row,pt) < 0 for row in original)
            example = n.verify(original, pt, neg, goal)
            return status, count, span, len(cells), example
        if status != "covered":
            state = "unresolved"
    if state == "covered" and count:
        assert span*1000 >= goal-1e-5
    return state, count, span, len(cells), None


def main(source, path):
    c.checks()
    data, hours = extract(source, path)
    b = data[-1]
    cache = {}
    print("50 stretches,", len(set(b)), "blocks,", len(hours), "hour masks")
    for label, goal, masks in [("Full",2000000,[b>=0]),
                               ("Block",1400000,[b!=k for k in sorted(set(b))]),
                               ("Hour",1400000,hours)]:
        records = []
        for mask in masks:
            key = (goal,mask.tobytes())
            if key not in cache:
                cache[key] = compute(data, mask, goal)
            records.append(cache[key])
        print(label, "cases", len(records),
              {s:sum(v[0]==s for v in records) for s in ["covered","witness","infeasible","unresolved"]})
        found = [v[2] for v in records if v[1]]
        print("  grid cases",len(found), "minimum lines",min(v[1] for v in records),
              "minimum span m", round(min(found),6) if found else None,
              "feasible sign polygons",sum(v[3] for v in records))
        counter = [v[4] for v in records if v[4] is not None]
        if counter:
            print("  smallest encountered witness m", round(min(counter),6))


if __name__ == "__main__":
    main(*sys.argv[1:])
