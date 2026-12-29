"""First-gap implementation with integer clocks. Run with S19A and S01 paths."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cohort
import threshold

ZERO, EIGHT = F(0), F(8)
NOW, FIXED = (EIGHT, ZERO), (F(1, 10), EIGHT)


def predict(marks, d, h):
    earlier = marks[0]
    for next_mark in marks[1:]:
        if next_mark - earlier >= d or next_mark >= h:
            break
        earlier = next_mark
    return min(h, earlier + d)


def grid(points, end):
    points = sorted({p for p in points if 0 < p < end} | {0, end})
    return sorted(points + [(a+b)//2 for a,b in zip(points, points[1:])])


def best(rows, check=False):
    """Return (reset, offset). Each result is (rate, max count, d, h, chosen count)."""
    assert rows and all(q.y is not None for q in rows)
    unit = 2 * lcm(*(v.denominator for q in rows for v in (*q.marks, q.y)))
    def tick(f):
        return f.numerator * (unit // f.denominator)
    sizes = Counter(q.day for q in rows)
    denom = lcm(*sizes.values())
    w = [denom // sizes[q.day] for q in rows]
    db, hb, data = [], [], []
    for i,q in enumerate(rows):
        marks = list(map(tick,q.marks))
        upper = tick(q.y)
        lower = upper - 2*unit
        hb.extend((lower, upper))
        # Only record-high gaps can be the first gap >= d.
        records, prev = [], []
        for a,b in zip(marks,marks[1:]):
            gap = b-a
            db.append(gap)
            if not records or gap > records[-1]:
                records.append(gap)
                prev.append(a)
        prev.append(marks[-1])
        for t in marks:
            db.extend((lower-t, upper-t))
        data.append((1<<i, lower, upper, records, prev))
    # Equal bit pairs give identical hits for every partner parameter.
    # Retain the first representative in the prespecified tie order.
    dm, hm = {}, {}
    for d in reversed(grid(db,8*unit)):
        lo = hi = 0
        for bit,a,b,gaps,prev in data:
            expiry = prev[bisect_left(gaps,d)] + d
            if expiry >= a:
                lo |= bit
            if expiry >= b:
                hi |= bit
        dm.setdefault((lo,hi),d)
    for h in grid(hb,8*unit):
        lo = hi = 0
        for bit,a,b,_,_ in data:
            if h >= a:
                lo |= bit
            if h >= b:
                hi |= bit
        hm.setdefault((lo,hi),h)
    memo = {}
    def optimum(reset):
        winner = (-1,0,0)
        highest = -1
        for (hl,hh),h in hm.items():
            for (dl,dh),d in dm.items():
                # min(expiry,h) must be >= y-2 but strictly < y.
                bits = (dl & hl) & ~(dh & hh)
                if bits not in memo:
                    memo[bits] = sum(v for i,v in enumerate(w) if bits & (1<<i))
                value = (memo[bits],-h,d)
                if value > winner:
                    winner, count = value, bits.bit_count()
                highest = max(highest,bits.bit_count())
                if not reset:  # first d is 8, so every cap is a pure offset
                    assert d == 8*unit
                    break
        score, nh, d = winner
        result = F(score,denom*len(sizes)), highest, F(d,unit), F(-nh,unit), count
        if check:
            cases = [(q.marks if reset else (ZERO,),q.y) for q in rows]
            independent = threshold.verify_grid(cases,[q.day for q in rows])
            assert result == independent, (result, independent)
            assert count == sum(cohort.hit(predict(q.marks,*result[2:4]),q.y) for q in rows)
        return result
    return optimum(True), optimum(False)


def scoring_days(rows):
    return sorted({q.day for q in rows if q.y is not None})


def learner(train, check):
    cache = {}
    def fit(banned=()):
        key = frozenset(banned)
        if key not in cache:
            cache[key] = best([q for q in train if q.y is not None and q.day not in key],check)
        return cache[key]
    return fit


def pct(x):
    return f"{float(100*x):.4f}"


def assess(test, fit, omit=(), check=False, verbose=False):
    days = scoring_days([q for q in test if q.day not in omit])
    if len(days) < 3:
        return None
    totals = [0]*4
    scores = [ZERO]*4
    wins = [0,0]
    changes = [[0,0],[0,0]]
    unknown = [0,0]
    for day in sorted({q.day for q in test if q.day not in omit}):
        reset, offset = fit((*omit,day))
        pars = (NOW, FIXED, offset[2:4], reset[2:4])
        counts = [0]*4
        n = 0
        for q in test:
            if q.day != day:
                continue
            times = [predict(q.marks,*p) for p in pars]
            if check:
                for t,p in zip(times,pars):
                    assert 0 <= t <= 8 and t == threshold.ring(q.marks,*p)
                    prefix = tuple(m for m in q.marks if m < t) or (ZERO,)
                    assert predict(prefix,*p) == t
                    altered = tuple(sorted(set(prefix) | {t,(t+8)/2,EIGHT}))
                    assert predict(altered,*p) == t
            if q.y is None:
                for j,k in enumerate((0,2)):
                    unknown[j] += int(times[3] != times[k])
                continue
            n += 1
            hits = [int(cohort.hit(t,q.y)) for t in times]
            counts = [a+b for a,b in zip(counts,hits)]
            for j,k in enumerate((0,2)):
                changes[j][0] += hits[3] > hits[k]
                changes[j][1] += hits[3] < hits[k]
        if verbose:
            print("  hold",day,"n",n,"offset",pars[2][1],"reset d,h",*pars[3],"hits",*counts)
        if n:
            for j,k in enumerate((0,2)):
                wins[j] += counts[3] > counts[k]
            for j,v in enumerate(counts):
                totals[j] += v
                scores[j] += F(v,n*len(days))
    gains = [totals[3]-totals[k] for k in (0,2)]
    diff = [scores[3]-scores[k] for k in (0,2)]
    size = min(gains) >= 2 and min(diff) >= F(1,10)
    bounds = [(a-u,a+u) for a,u in zip(gains,unknown)]
    if verbose:
        print("  totals",*totals,"equal-date %",*map(pct,scores))
        print("  vs immediate and offset: gained/lost",changes,"winning dates",wins,
              "pp",*map(pct,diff),"size",size,"three dates",min(wins)>=3)
        print("  missing-only +/-",unknown,"total delta bounds",bounds)
    return diff, size, min(wins)>=3


def main():
    for m,d,h,t in [((0,1,2),1,8,1),((0,1,2),2,8,4),((0,1),3,1,1),
                    ((0,1,2),3,8,5),((0,),8,0,0)]:
        assert predict(tuple(map(F,m)),F(d),F(h)) == t
    assert not cohort.hit(0,0) and cohort.hit(0,2) and not cohort.hit(0,F(2001,1000))
    panels = cohort.assemble(*sys.argv[1:])
    print("Hits in order: immediate, reset 100 ms, learned offset, learned reset. Times in s.")
    results = {}
    for name, rows in panels.items():
        fit = learner(rows,True)
        print(name)
        for kind,ans in zip(("reset","offset"),fit()):
            print("  hindsight",kind,"equal-date %",pct(ans[0]),"max hits",ans[1],
                  "chosen d,h and count",*ans[2:])
        results[name] = assess(rows,fit,check=True,verbose=True)
        omissions = []
        for day in scoring_days(rows):
            result = assess(rows,fit,(day,),True)
            if result is not None:
                omissions.append(min(result[0])>0)
                print("  omit",day,"refit pp",*map(pct,result[0]))
        if not omissions:
            print("  omission abstention, fewer than three dates left")
        if name == "all":
            leave = len(omissions)==len(scoring_days(rows)) and all(omissions)
        if name.endswith("19"):
            print(name,"->",name[:-2]+"01","same held parameters")
            target = panels[name[:-2]+"01"]
            assert [q.day for q in rows]==[q.day for q in target]
            results[name+"to01"] = assess(target,fit,check=True,verbose=True)
    primary = results["all"]
    shared = all(min(v[0])>0 for k,v in results.items() if k.startswith("pair"))
    strict = all(min(v[0])>=0 for k,v in results.items() if k.startswith("strict"))
    flags = [primary[1],primary[2],leave,shared,strict]
    print("Size, dates, deletions, common, strict:",*flags,"pass",all(flags))
    print("All observed grid comparisons, tie and prefix tests passed.")


if __name__ == "__main__":
    main()
