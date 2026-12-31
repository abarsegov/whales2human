"""FL230. Independent Pacific roster implementing the rules in #5395."""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess

BASE = "78a081996c67239df27178f3bed317eab64bed8d:experiments/pacific-clock/"
S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
TIMES = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
DAYS = "d750019439c6c0617c155c906fe07f11bde06934f6fae860fbdaaf7577ad6fe6"


@dataclass
class Case:
    day: str
    block: int
    rows: tuple
    a: int
    b: int
    c: int
    h: Counter


def read(raw, digest):
    assert sha256(raw).hexdigest() == digest
    return [{k: v.strip() for k, v in r.items()}
            for r in csv.DictReader(StringIO(raw.decode("utf-8-sig"), newline=""))]


def present(s):
    return s.casefold() not in ("na", "nan", "unk", "", "#n/a")


def integer(value):
    try:
        return int(value)
    except ValueError:
        return None


def groups(source):
    years = defaultdict(set)
    for r in source:
        y, g = integer(r["year"]), r["grpvar"]
        if y in range(1985, 2001) and present(g):
            years[g].add(y)
    links = {i: {i} for i in range(1985, 2001)}
    for ys in years.values():
        for y in ys:
            links[y].update(ys)
    for i in links:
        active = links[i]
        while True:
            extended = set.union(*(links[y] for y in active))
            if active == extended:
                break
            active = extended
        links[i] = active
    return {k: min(v) for k, v in links.items()}


def same(x, y):
    return x == y or (x.isascii() and y.isascii() and x.isdigit() and y.isdigit()
                      and int(x) == int(y))


def mark(i, r, clock, freq, labels):
    key, form, m = r["coda_number"], r["coda_type"], integer(r["nclicks"])
    if (not present(key) or freq[key] > 1 or form not in labels or m not in range(3, 11)
            or clock["note"] or clock["gaps"] != "same" or integer(clock["step_s"]) != 1):
        return None
    seq = [r["ICI"+str(j)] for j in range(1, 31)]
    try:
        gaps = tuple(map(Decimal, seq[:m-1]))
        if not all(x.is_finite() and x >= Decimal("0.015") for x in gaps):
            return None
        if any(Decimal(x) != 0 for x in seq[m-1:] if present(x)):
            return None
    except InvalidOperation:
        return None
    return i, labels[form], gaps


def archive(path):
    source = read(Path(path).read_bytes(), S02)
    times = read(subprocess.check_output(["git", "cat-file", "blob", BASE+"times.csv"]), TIMES)
    dates = read(subprocess.check_output(["git", "cat-file", "blob", BASE+"days.csv"]), DAYS)
    assert (len(source), len(times), len(dates), len({r["day"] for r in dates})) == (
        24237, 16219, 150, 150)
    labels = sorted({r["coda_type"] for r in source if present(r["coda_type"])})
    assert len(labels) == 100
    label = {s: j for j, s in enumerate(labels)}
    raw = defaultdict(set)
    for i, r in enumerate(source, 1):
        raw[r["date"]].add(i)
    slots, seen = defaultdict(dict), set()
    for r in times:
        i = int(r["row"])
        assert 0 < i <= len(source) and i not in seen
        seen.add(i)
        t = datetime.strptime(r["time"], "%Y-%m-%d %H:%M:%S")
        assert t.isoformat(" ") == r["time"]
        slots[t.date().isoformat()][i] = (t.hour*3600+t.minute*60+t.second, r)
    out = {}
    for d in dates:
        day = d["day"]
        assert datetime.strptime(day, "%Y-%m-%d").date().isoformat() == day
        year, n = int(day[:4]), int(d["matched"])
        if year not in range(1985, 2001) or "1992-06-01" <= day <= "1993-04-30":
            continue
        if int(d["doubled"]) or not n or not n == int(d["ours"]) == int(d["etp"]):
            continue
        rows = slots[day]
        if (rows.keys() != raw[day] or len(rows) != n or
                any(integer(source[i-1]["year"]) != year or r["gaps"] == "doubled"
                    or not same(source[i-1]["coda_number"], r["coda_number"])
                    for i, (_, r) in rows.items())):
            continue
        counts = Counter(source[i-1]["coda_number"] for i in rows)
        buckets = defaultdict(list)
        for i, (t, r) in rows.items():
            buckets[t].append(mark(i, source[i-1], r, counts, label))
        out[day] = dict(sorted(buckets.items()))
    assert len(out) == 56
    return out, groups(source)


def conflicts(buckets):
    first = {}
    for t, marks in buckets.items():
        for x in marks:
            if not x:
                continue
            for u in range(t, t+3):
                for y in buckets.get(u, ()):
                    if not y or (u == t and x[0] >= y[0]) or len(x[2]) != len(y[2]):
                        continue
                    if max(abs(a-b) for a, b in zip(x[2], y[2])) <= Decimal("0.001"):
                        for i in (x[0], y[0]):
                            first[i] = min(first.get(i, u), u)
    return first


def select(data, disjoint=False):
    days, links = data
    results = []
    for day, buckets in sorted(days.items()):
        bad = conflicts(buckets)
        single = {t: marks[0] for t, marks in buckets.items() if len(marks) == 1 and marks[0]}
        stamps = list(buckets)
        used, cases = -1, []
        for x, y, z in zip(stamps, stamps[1:], stamps[2:]):
            if not (2 <= y-x <= 10 and 2 <= z-y <= 10):
                continue
            if any(t not in single or single[t][0] in bad for t in (x, y, z)):
                continue
            a, b, c = (single[t] for t in (x, y, z))
            if a[1] == b[1] or sum(a[2]) >= y-x-1 or sum(b[2]) >= z-y-1:
                continue
            # Neither this 60 s history nor the triple can cross a >300 s gap.
            h = Counter(single[t][1] for t in range(y-60, y)
                        if t in single and bad.get(single[t][0], 86401) > y)
            if sum(h.values()) < 4 or len(set(h)-{b[1]}) < 2 or (disjoint and x <= used):
                continue
            assert h[a[1]]
            used = z
            cases.append(Case(day, links[int(day[:4])], (a[0], b[0], c[0]), a[1], b[1], c[1], h))
        if len(cases) >= 5:
            results.extend(cases)
    return results
