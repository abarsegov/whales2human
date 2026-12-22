"""Post hoc explanation of the raw and conditional contrasts in before_beat.py."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import importlib.util
from itertools import permutations
import math
from pathlib import Path
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("early", Path(__file__).with_name("before_beat.py"))
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
wj = f.wj


def strata(root, panel):
    """Construct matching strata using exact timestamp boundaries, verify row alignment."""
    obs = wj.load(root, wj.manifest())
    date = wj.tag_dates(obs)
    with (root/wj.S19A).open(encoding="utf-8-sig", newline="") as fh:
        roles = {i:r["Whale"].strip() for i,r in enumerate(csv.DictReader(fh), 2)}
    U = wj.U
    keys = []
    for tag in sorted(t for t in date if date[t]):
        same = [r for r in obs if r["tag"] == tag]
        stop = max(r["start"] for r in same)
        b = sorted(r["start"] for r in same if r["focal"] == 1)
        non = sorted(r["start"] for r in same if r["focal"] == 0)
        callers = defaultdict(list)
        for r in same:
            if r["focal"] == 0:
                callers[roles[r["line"]]].append((r["start"],r["line"]))
        schedule = []
        for who, recs in callers.items():
            recs.sort()
            a = [start for start,_ in recs]
            for i in range(1,len(a)):
                period = a[i]-a[i-1]
                if not 2*U <= period <= 8*U:
                    continue
                for k in range((period-2*U)//U+1):
                    t = a[i]+period-k*U-4*U//5
                    low = t-6*U//5
                    if t+4*U//5 > stop or bisect_right(a,low) > bisect_right(a,a[i]):
                        continue
                    j = bisect_right(b,t)
                    if j and U <= t-b[j-1] <= 30*U:
                        schedule.append((t,who,recs[i][1],period,k,t-b[j-1],j))
        last = None
        for t,who,line,p,k,age,j in sorted(schedule):
            if last is not None and t-last < 4*U//5:
                continue
            last = t
            low = t-6*U//5
            count = bisect_right(non,low)-bisect_right(non,low-3*U)
            a = [q[0] for q in callers[who]]
            cue = bisect_right(a,t-U//5) > bisect_right(a,low)
            day, tag2, outcome, features = panel[len(keys)]
            assert (day,tag2) == (date[tag],tag)
            assert outcome == (bisect_left(b,t+4*U//5)>j)
            assert (p/U,k,math.log(age/U),count,cue) == tuple(features[i] for i in [0,1,2,7,8])
            keys.append((tag,bisect_right([4*U,6*U],p),k>0,
                         bisect_right([2*U,4*U,8*U],age),count>=2))
    assert len(keys)==len(panel)
    return keys


def matched(rows, keys):
    by_key = defaultdict(list)
    for row, key in zip(rows, keys, strict=True):
        by_key[key].append(row)
    used, days = [], set()
    for cell in by_key.values():
        a = [int(r[2]) for r in cell if r[3][8]]
        b = [int(r[2]) for r in cell if not r[3][8]]
        if a and len(b)>=2:
            used.extend(v-sum(b)/len(b) for v in a)
            days.add(cell[0][0])
    n = sum(r[3][8] for r in rows)
    print(f"Matched {len(used)}/{n} exposed in {len(days)} dates,",
          f"difference {np.mean(used):+.6f}" if used else "no support")
    return 2*len(used) >= n and len(days) >= 5 and np.mean(used)<0


def estimate(rows, full=True):
    d, _, y, x = f.arrays(rows)
    early = x[:,8].astype(bool)

    def contrast(a):
        return a[early].mean()-a[~early].mean()

    groups = [[0,1], [2,3,4,5], [6,7]]
    gaps = {}
    for mask in range(8) if full else [7]:
        cols = [i for j,g in enumerate(groups) if mask & (1<<j) for i in g]
        pred = np.full(len(y),np.nan)
        for day in sorted(set(d)):
            held = d == day
            pred[held] = (f.predict(x[~held],y[~held],x[held],cols)[0] if cols else y[~held].mean())
        assert np.isfinite(pred).all()
        gaps[mask] = contrast(pred)
    raw, gap, residual = contrast(y), gaps[7], contrast(y-pred)
    assert abs(raw-gap-residual)<1e-12
    if not full:
        return residual
    for name, use in [("Early",early), ("Rest",~early)]:
        print(f"{name} n={sum(use)} observed {y[use].mean():.6f} predicted {pred[use].mean():.6f}",
              f"observed minus expected {(y[use]-pred[use]).sum():+.6f}")
    attr = np.zeros(3)
    for order in permutations(range(3)):
        a = 0
        for i in order:
            b = a | (1<<i)
            attr[i] += (gaps[b]-gaps[a])/6
            a = b
    assert abs(attr.sum()+gaps[0]-gap) < 1e-12
    print(f"Raw {raw:+.6f}, history {gap:+.6f}, residual {residual:+.6f}")
    print(f"Composition {gaps[0]:+.6f}, schedule {attr[0]:+.6f}, wearer {attr[1]:+.6f},",
          f"nonwearers {attr[2]:+.6f}")
    return residual


def main(root):
    panel = f.build(root)
    assert len(panel)==2456 and sum(r[2] for r in panel)==337
    keys = strata(root,panel)
    reversals, stable = [], []
    for mode in ["all","without sw061b"]:
        print(mode)
        pick = [i for i,r in enumerate(panel) if mode=="all" or r[1]!="sw061b"]
        rows = [panel[i] for i in pick]
        reversals.append(estimate(rows)<0)
        stable.append(matched(rows,[keys[i] for i in pick]))
        delta = [estimate([r for r in rows if r[0]!=day],False) for day in sorted({r[0] for r in rows})]
        print(f"Residual below zero after deletions {sum(x<0 for x in delta)}/{len(delta)}",
              f"range {min(delta):+.6f}..{max(delta):+.6f}")
    print("Fitted contrast exceeds raw on both:", all(reversals))
    print("Matched reversal meets criteria:", all(stable))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
