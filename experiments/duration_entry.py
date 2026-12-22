"""eb0f6c9d. python -I duration_entry.py size_wait.py sperm-whale-dialogues.csv"""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import mean


S = 10**9
D = 2_000_000
PIN = "e75ddfc18e7f87fd19e6c8b1d512b35ccf25c47001977b8f7c2c178aab16c812"


def ticks(raw):
    return int((Decimal(raw)*S).to_integral_value())


@dataclass(frozen=True)
class Call:
    row: int
    role: str
    on: int
    dur: int
    marks: tuple
    complete: bool
    source: object

    @property
    def end(self):
        return self.on+self.dur

    @property
    def ok(self):
        return self.complete and abs(self.marks[-1]-self.dur) <= D


def load(code, path, inventory=True):
    if sha256(code.read_bytes()).hexdigest() != PIN:
        raise ValueError("Check size_wait.py")
    sys.path.insert(0, str(code.resolve().parent))
    import size_wait as src
    assert Path(src.__file__).resolve() == code.resolve()
    raw = src.load(path, src.S01_SHA)
    kept, _ = src.one_view(raw)
    cases, left = src.events(kept)
    assert len(raw) == 219 and len(kept) == 182 and sum(map(len, kept.values())) == 3396
    assert len(cases) == 631 and left["overlapped by another role"] == 1447
    views, data = defaultdict(list), defaultdict(list)
    with path.open(newline="") as f:
        for line, rec in enumerate(csv.DictReader(f), 2):
            key = rec["REC"]
            if key not in kept:
                continue
            t, dur = float(rec["TsTo"]), float(rec["Duration"])
            n = int(float(rec["nClicks"]))
            c = src.Coda(t, t+dur, rec["Whale"], n, dur)
            offsets = [0]
            for j in range(1, n):
                raw_gap = rec.get(f"ICI{j}") or "0"
                if not isfinite(float(raw_gap)) or float(raw_gap) <= 0:
                    break
                offsets.append(offsets[-1]+ticks(raw_gap))
            data[key].append(Call(line, c.role, ticks(rec["TsTo"]), ticks(rec["Duration"]),
                                  tuple(offsets), len(offsets) == n, c))
    for key, v in data.items():
        v.sort(key=lambda c: (c.on, c.row))
        assert sorted(c.source for c in v) == kept[key]
    if inventory:
        print("parent", len(raw), len(kept), sum(map(len, kept.values())), len(cases), dict(left))
        for k in raw:
            views[src.date(k), src.tag(k)].append(k)
        print("date tag recordings retained marks kept first last")
        for (date, tag), names in sorted(views.items()):
            rows = [x for r in names for x in raw[r]]
            print(date, tag, len(names), sum(k in data for k in names), len(rows),
                  sum(len(data[k]) for k in names if k in data),
                  min(c.on for c in rows), max(c.end for c in rows))
    return src, data


def reference(lengths, shift=0):
    # Square of median duration on a log scale, exact at 1 ns input resolution.
    v = sorted(max(0, n+shift) for n in lengths)
    return v[(len(v)-1)//2]*v[len(v)//2]


def compare(a, b):
    return (a > b)-(a < b)


def witness(marks, base, wait, guard):
    return any(x*x > base and x+guard < wait for x in marks)


def audit(c, lengths, wait):
    mid = reference(lengths)
    low, high = reference(lengths, -2*D), reference(lengths, 2*D)
    size = compare(c.dur**2, mid)
    v = Counter(n=1)
    v[{-1: "short", 0: "tied", 1: "long"}[size]] += 1
    if size > 0:
        v["age"] = int(wait**2 > mid)
        v["past200"] = int(wait > S//5 and (wait-S//5)**2 > mid)
        v["unresolved"] = int(not c.ok)
        if c.ok:
            for ms in (0, 150, 300):
                g = ms*1_000_000
                observed = witness(c.marks, mid, wait, g)
                assert observed == witness(tuple(u for u in c.marks if u < wait), mid, wait, g)
                v[f"seen{ms}"] = int(observed)
            assert v["seen300"] <= v["seen150"] <= v["seen0"] <= v["age"]
    certain = max(0, c.dur-2*D)**2 > high
    possible = (c.dur+2*D)**2 > low
    if possible:
        # Over-credit any possible addition as a success, even where order is doubtful.
        v["possible"] = 1
        v["uncertain_size"] = int(not certain)
        v["optimistic"] = int(not c.ok or not certain or
                              any((x+2*D)**2 > low and x < wait+2*D for x in c.marks))
    return size, v


def classify(src, data):
    flow, profiles, disagree = Counter(), defaultdict(lambda: defaultdict(Counter)), Counter()
    by_date = defaultdict(Counter)
    by_role = Counter()
    for rec, calls in sorted(data.items()):
        day = src.date(rec)
        for c in calls:
            if c.dur <= 0:
                flow["invalid"] += 1
                continue
            own = [v for v in calls if v.role == c.role and v.dur > 0]
            if len(own) < 6:
                flow["sparse"] += 1
                continue
            # Use the original floating endpoints for exact #1105 overlap membership.
            hit = [v for v in calls if v.role != c.role and
                   max(c.source.on, v.source.on) <= min(c.source.end, v.source.end)]
            if not hit:
                flow["no-overlap"] += 1
                continue
            flow["overlap"] += 1
            by_date[day]["overlap"] += 1
            if len(hit) > 1:
                flow["multiple"] += 1
            prior = [v for v in hit if v.on <= c.on]
            later = [v for v in hit if v.on > c.on]
            if prior:
                flow["active"] += 1
                flow["equal-onsets"] += int(any(v.on == c.on for v in prior))
                flow["active-plus-later"] += int(bool(later))
                by_date[day]["active"] += 1
                continue
            wait = min(v.on for v in later)-c.on
            flow["new"] += 1
            flow["tied-new"] += int(sum(v.on == c.on+wait for v in later) > 1)
            flow["incomplete"] += int(not c.complete)
            flow["bad-end"] += int(c.complete and not c.ok)
            by_role[c.role] += 1
            by_date[day]["new"] += 1
            size, full = audit(c, [v.dur for v in own], wait)
            profiles["full"][day].update(full)
            past = [v.dur for v in own if v.end < c.on]
            if len(past) < 3:
                by_date[day]["no-prior"] += 1
                flow["no-prior"] += 1
                continue
            typ, before = audit(c, past, wait)
            disagree[size, typ] += 1
            profiles["past"][day].update(before)
    assert flow["overlap"] == flow["active"]+flow["new"] == 1447
    print("flow", dict(flow))
    print("new by A role", dict(by_role))
    print("full and past classes -1 short 0 tie 1 long", dict(sorted(disagree.items())))
    print("date overlap active new no-prior")
    for day, row in sorted(by_date.items()):
        print(day, *(row[n] for n in ("overlap", "active", "new", "no-prior")))
    return profiles, flow


def report(name, daily, extra):
    keys = ("n", "short", "tied", "long", "age", "seen0", "seen150", "seen300", "unresolved",
            "past200", "possible", "uncertain_size", "optimistic")
    print(name, *keys)
    total = sum(daily.values(), Counter())
    for d, v in sorted(daily.items())+[("total", total)]:
        print(d, *(v[k] for k in keys))
        assert v["long"]+v["short"]+v["tied"] == v["n"]
    for k in ("age", "seen0", "seen150", "seen300", "past200", "optimistic"):
        base = "possible" if k == "optimistic" else "long"
        shares = [v[k]/v[base] for v in daily.values() if v[base]]
        drop = [(total[k]-v[k])/(total[base]-v[base]) for v in daily.values()]
        print(k, "n dates pooled mean deletion min max", len(shares),
              *(f"{x:.7f}" for x in (total[k]/total[base], mean(shares), min(drop), max(drop))))
    if extra:
        print("upper including all missing", total["optimistic"]+extra, total["possible"]+extra)
        print("robust below half", 2*total["optimistic"] < total["possible"] and max(drop) < .5)


def main(code, path):
    src, data = load(code, path)
    profiles, flow = classify(src, data)
    report("full", profiles["full"], 0)
    report("past", profiles["past"], flow["no-prior"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
