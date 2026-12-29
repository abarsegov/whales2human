"""One first-start opportunity per B history. Times from each release stay separate."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recount

SHA19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
ONOFF = {"sw106a": (9925,30598), "sw114b": (0,23339), "sw119b": (0,31572),
         "sw061b": (0,26738), "sw078a": (0,35538), "sw085a": (0,34153), "sw090b": (0,32423)}
DAYS = dict(zip(ONOFF, "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
# Public physical-line flags from #4592 via the frozen #4971 inventory.
BAD = set(map(int, """106 110 156 161 166 169 175 176 182 269 293 396 465 550 552 555 558 644 779 781 859 860 883 892 896 1013 1038 1072 1194 1198 1206 1237 1238 1340 1347 1376 1379 1391 1432 1458 1473 1637 1644 1645 1650 1657 1695 1699 1753 1802 1843 1882 1883 2197 2238 2254 2420 2452 2459 2555 2571 2605 2708 2773 2774 2838 2860 3137 3165 3228 3313 3367 3368 3415 3462 3641""".split()))
MS = D(".001")


@dataclass(frozen=True)
class Event:
    line: int
    rec: str
    tag: str
    bout: str
    role: str
    start: D
    gaps: tuple
    marks: tuple


@dataclass(frozen=True)
class Trial:
    day: str
    t: D
    line: int
    marks: tuple
    y: F | None
    warning: F | None


def read(path, s01=False):
    assert sha256(Path(path).read_bytes()).hexdigest() == (SHA01 if s01 else SHA19)
    result = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for i, r in enumerate(csv.DictReader(fh), 2):
            rec = r["REC"]
            tag = rec[:6] if s01 else r["Tag"]
            bout = "-" if s01 else r["Bout"]
            if tag not in ONOFF or not all([rec, bout, r["Whale"]]):
                continue
            x = D(r["TsTo"] or "NaN")
            low, high = ONOFF[tag]
            if not x.is_finite() or not low <= x < high:
                continue
            gaps = []
            for j in range(1, int(D(r["nClicks"] or 1))):
                q = D(r.get(f"ICI{j}") or "NaN")
                if not q.is_finite() or q <= 0:
                    break
                gaps.append(q)
            result[i] = Event(i, rec, tag, bout, r["Whale"], x, tuple(gaps),
                              tuple(accumulate(gaps, initial=x)))
    return result


def index(values, key):
    result = defaultdict(list)
    for v in values:
        result[key(v)].append(v)
    return result


def match(left, right, shift):
    pool = index((v for v in right.values() if len(v.gaps)>=2), lambda z:z.tag)
    pairs = []
    for tag, others in pool.items():
        others.sort(key=lambda v:v.start)
        onsets = [v.start+shift for v in others]
        for v in left.values():
            if v.tag != tag or len(v.gaps)<2:
                continue
            for w in others[bisect_left(onsets,v.start-MS):bisect_right(onsets,v.start+MS)]:
                if max(abs(v.gaps[k]-w.gaps[k]) for k in [0,1]) <= MS:
                    pairs.append((v.line, w.line))
    c, d = Counter(x for x,y in pairs), Counter(y for x,y in pairs)
    return {x:y for x,y in pairs if c[x]==d[y]==1}


def qualifies(v):
    if len(v.gaps)<8 or v.marks[8]+10 >= ONOFF[v.tag][1]:
        return False
    a,b = v.gaps[:2]
    cut = 0 if max(a,b)<D(".1") else (1 if a>=b else 2)
    return (min(v.gaps[:8])>=D(".015") and max(a,b)<=D(".23") and
            D(".03")<=median(v.gaps[cut:cut+6])<=D(".06"))


def choose(group, a):
    t = a.marks[8]
    ordered = sorted((v for v in group if v.role != a.role), key=lambda v:(v.start,v.line))
    latest = max((v for v in ordered if v.start<t), key=lambda v:v.start, default=None)
    if latest is None or latest.start<t-10 or latest.start>=a.start:
        return None
    same = [v for v in ordered if v.role == latest.role]
    prior = max((v for v in same if latest.start-30<=v.start<latest.start),
                key=lambda v:v.start, default=None)
    if prior is None or any(a.start<=x<t for v in same for x in v.marks):
        return None
    target = next((v for v in same if t<=v.start<=t+10), None)
    return prior, latest, target


def make(group, a, target):
    t = a.marks[8]
    marks = {F(x-t) for v in group if v.role == a.role for x in v.marks if t<=x<=t+8}
    w = next((F(x-t) for x,y in zip(a.marks[8:],a.gaps[7:]) if y>=D(".1") and x<=t+10),None)
    return Trial(DAYS[a.tag], t, a.line, tuple(sorted(marks)), None if not target else F(target.start-t), w)


def flagged(group, members, t, bad):
    return any(v and v.line in bad for v in members) or any(
        v.line in bad and any(t-40<=x<=t+10 for x in v.marks) for v in group)


def clear(a, others):
    return (not any(g<D(".015") for v in [a,*others] for g in v.gaps)
            and not any(abs(x-y)<=MS for v in others for x in a.marks for y in v.marks))


def assemble(f19, f01, verbose=False):
    s, r = read(f19), read(f01, True)
    ids = match(s,r,0)
    rev = {b:a for a,b in ids.items()}
    assert not match(s,r,30) and not match(s,r,-30)
    recs = index(r.values(), lambda c:c.rec)
    full, linked, strict, stats = {}, {}, {}, Counter()
    originals, twins = {}, {}
    for group in index(s.values(), lambda v:(v.tag,v.rec,v.bout)).values():
        used = set()
        for a in sorted(filter(qualifies,group),key=lambda z:(z.marks[8],z.line)):
            picks = choose(group,a)
            if not picks:
                continue
            first, last, target = picks
            state = last.role, last.start
            if state in used:
                continue
            used.add(state)
            trial = full[a.line] = make(group, a, target)
            originals[a.line] = (first.line,last.line,target.line if target else None,trial.marks,trial.y)
            t = trial.t
            if flagged(group,[a,*picks],t,BAD):
                stats["withheld-19"] += 1
                continue
            if a.line not in ids:
                stats["unknown"] += 1
                continue
            z = r[ids[a.line]]
            rows = recs[z.rec]
            mapped = [r[ids[v.line]] for v in group if v.line in ids and r[ids[v.line]].rec==z.rec]
            other = choose(mapped,z) if qualifies(z) else None
            if flagged(rows,[z,*(other or ())],t,{52,129,3514}) or any(
                    v and rev[v.line] in BAD for v in (other or ())):
                stats["withheld-other"] += 1
                continue
            if any(t-40<=v.start<=t+10 and v.line not in rev for v in rows):
                stats["unknown"] += 1
                continue
            if not target or not other or any(x is None for x in other):
                stats["unknown"] += 1
                continue
            assert tuple(ids.get(v.line) for v in picks)==tuple(v.line for v in other)
            alt = make(mapped,z,other[-1])
            assert (trial.warning==alt.warning or
                    (trial.warning is not None and alt.warning is not None and abs(trial.warning-alt.warning)<=F(1,1000)))
            linked[a.line] = (trial,alt)
            safe = clear(a,picks) and clear(z,other)
            if safe:
                strict[a.line] = linked[a.line]
            twins[a.line] = (z.line,*(v.line for v in other),alt.marks,alt.y,safe)
    audit_all, audit_pairs = recount.roster(f19,f01)
    assert originals == audit_all, "original trials or marks differ"
    assert twins == audit_pairs, "paired trials or marks differ"
    assert len(full)==25 and len(linked)==10 and len(strict)==7
    assert stats["unknown"]==2 and sum(stats.values())==15
    if verbose:
        print("Mutual links",len(ids),"shifted links 0; exclusions",sorted(stats.items()))
        print("Two reconstructions match both histories, targets and clocks on 25 trials and 10 links")
    order = lambda q:(q.day,q.t,q.line)
    result = {"all":sorted(full.values(),key=order)}
    for name,values in [("pair",linked),("strict",strict)]:
        keys = sorted(values,key=lambda k:order(full[k]))
        for j,which in enumerate(["19","01"]):
            result[name+which] = [values[k][j] for k in keys]
    return result


def hit(alarm, y):
    return alarm is not None and alarm < y <= alarm+2


def report(panels):
    for name, panel in panels.items():
        included = [q for q in panel if q.y is not None]
        nine = [q for q in included if hit(0,q.y)]
        slow = [q for q in included if hit(q.warning,q.y)]
        reached = [q for q in included if any(hit(t, q.y) for t in q.marks)]
        expected = (20,13,8) if name=="all" else (10,6,3) if name.startswith("pair") else (7,3,2)
        assert (len(included),len(nine),len(slow)) == expected
        lost = set(nine)-set(slow)
        print(name,"available",len(included),"unknown",len(panel)-len(included),"nine",len(nine),
              "slow",len(slow),"late/tied",sum(q.warning is not None and q.warning>=q.y for q in lost),
              "no trigger",sum(q.warning is None for q in lost),"new hits",len(set(slow)-set(nine)),
              "reachable at any same-role mark through 8 s",len(reached))
        print("  day n nine slow",*(f"{k} {len(v)} {sum(q in nine for q in v)} {sum(q in slow for q in v)}"
                  for k,v in sorted(index(included,lambda q:q.day).items())))


if __name__ == "__main__":
    report(assemble(*sys.argv[1:],verbose=True))
