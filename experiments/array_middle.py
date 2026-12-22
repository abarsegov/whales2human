"""39cb9c0f. python -I array_middle.py vertical_line.py vertical_line_updated.py data"""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_beat as ab

FS = 48000


def rebuild(v, rows, time, paths):
    info = ab.context(v, rows, paths)
    eligible = []
    for path in paths.values():
        for j in range(5, len(path)):
            prior = path[j-5:j+1]
            i = prior[-1]
            f = int(rows[i, v.FILE])
            g = np.diff(time[prior])
            p = sorted(g)[2]
            if min(g) < FS//4 or max(g) > FS*3//2 or any(5*abs(d-p) > p for d in g):
                continue
            if rows[prior[0], v.FILE] != f or 22*p+FS > 10*(60*FS*f-time[i]):
                continue
            dt = 10*(time[path[j+1]]-time[i]) if j+1 < len(path) else 10000*FS
            if dt <= 16*p:
                continue
            cue = ab.feature(v, rows, time, info, i, p, False)[0]
            eligible.append(dict(f=f, prior=prior, calm=all(10*abs(d-p) <= p for d in g),
                                 hit=int(dt <= 22*p and dt >= 18*p), far=cue == "far", p=p))
    if not hasattr(v, "SAME"):
        assert len(eligible) == 79
    test = []
    for r in eligible:
        if r["f"] <= 4:
            continue
        tr = [u for u in eligible if u["f"] < r["f"]]
        same = [u for u in tr if u["calm"] == r["calm"]]
        base = (sum(u["hit"] for u in tr)+1)/(2+len(tr))
        q = (sum(u["hit"] for u in same)+5*base)/(len(same)+5)
        mod = 3*q/(2+q) if r["far"] else q
        r["gain"] = (q-r["hit"])**2-(mod-r["hit"])**2
        test.append(r)
    if not hasattr(v, "SAME"):
        assert len(test) == 59 and sum(r["hit"] for r in test) == 21 and sum(r["far"] for r in test) == 38
        assert abs(np.mean([r["gain"] for r in test])+.01786787) < 1e-8
    return test


def report(name, cases):
    print(name, "n far returns", len(cases), sum(r["far"] for r in cases),
          sum(r["hit"] for r in cases), "gain",
          round(float(np.mean([r["gain"] for r in cases])), 8) if cases else "undefined")


def main(*args):
    v, rows = ab.ar.inputs(*args)
    time = np.rint(rows[:, v.T]*FS).astype(int)
    paths, _ = ab.ar.replay(v, rows)
    who = {i: key for key, path in paths.items() for i in path}
    cases = rebuild(v, rows, time, paths)
    audit(v, rows, time, who, cases)


def audit(v, rows, time, who, cases):
    if not cases:
        print("no test histories")
        return
    d = np.rint(rows[:, [v.D4, v.D5]]*48).astype(int)
    x = np.rint(rows[:, v.D1]*48).astype(int)
    ok = abs(rows[:, v.R1]) >= .7

    def close(i, j):
        return 10*max(abs(d[i]-d[j])) <= 288

    def describe(a, b):
        span = time[b]-time[a]
        inside = [c for c in range(a+1, b) if c in who and who[c] != who[a] and close(a, c)]
        near = [c for c in inside if close(b, c)]

        def within(c, left, right):
            return left*span <= 100*(time[c]-time[a]) <= right*span

        early, mid, late = [[c for c in near if within(c, lo, lo+20)] for lo in (15, 40, 65)]
        loose = [c for c in inside if within(c, 40, 60)]
        assess = [c for c in mid if ok[c] and ok[a] and ok[b]]
        support = [c for c in assess if max(abs(x[c]-x[a]), abs(x[c]-x[b])) <= 48]
        return [int(bool(part)) for part in (early, mid, late, loose, assess, support)], {who[c] for c in mid}

    gaps = {}
    first = []
    for r in cases:
        prior = r["prior"]
        keys = list(zip(prior, prior[1:]))
        for key in keys:
            if key not in gaps:
                gaps[key] = describe(*key)
        r["counts"] = np.sum([gaps[key][0] for key in keys], axis=0)
        other = Counter(k for key in keys for k in gaps[key][1])
        r["recurrent"] = max(other.values(), default=0) >= 3
        i = prior[-1]
        for k in range(i+1, len(time)):
            if 10*(time[k]-time[i]) > 16*r["p"]:
                break
            if k in who and close(i, k):
                assert who[k] != who[i]
                first.append(((time[k]-time[i])/FS, (time[k]-time[i])/r["p"]))
                break

    counts = np.stack([r["counts"] for r in cases])
    repeated = counts >= 3
    f = np.array([r["f"] for r in cases])
    print("early middle late start-only measurable-on-1 confirmed-on-1")
    print("gap uses", counts.shape[0]*5, *counts.sum(0))
    print("unique gaps", len(gaps), *np.sum([v[0] for v in gaps.values()], axis=0))
    print("histories >=3", len(cases), *repeated.sum(0))
    print("histories same competing track >=3", sum(r["recurrent"] for r in cases))
    print("middle multiplicity", sorted(Counter(map(int, counts[:, 1])).items()))
    diff = repeated[:, 1].astype(float)-repeated[:, [0, 2]].mean(1)
    leave = [diff[f != j].mean() for j in sorted(set(f)) if np.any(f != j)] or [np.nan]
    print("file n repeated early middle late")
    for j in sorted(set(f)):
        print(j, sum(f == j), *repeated[f == j, :3].sum(0))
    print("middle excess, omit range", *np.round([diff.mean(), min(leave), max(leave)], 6))
    print("first similar-path mark before decision", len(first), "/", len(cases))
    if first:
        for j, unit in enumerate(("seconds", "periods")):
            print(unit, "min q25 median q75 max", *np.round(np.percentile(np.array(first)[:, j],
                                                                           [0, 25, 50, 75, 100]), 6))
    report("primary", cases)
    report("fewer than 3", [r for r in cases if r["counts"][1] < 3])
    report("no middle", [r for r in cases if r["counts"][1] == 0])
    print("repeated midpoint criterion", bool(repeated[:, 1].mean() > .5 and
                                                diff.mean() >= .30 and min(leave) > 0))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
