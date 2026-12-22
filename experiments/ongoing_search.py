"""History-only support. See ongoing-search-plan.md. Standard library, Python 3.11+."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import file_digest
from itertools import accumulate, pairwise
from pathlib import Path
import random
import sys

S = 10**9
MAX = 3*S//2
MIN = S//4
# On the coda axis, then the increase to reach the regular mark axis.
CUTS = {"sw15_091a": (6432*S, 1123*S//100), "sw15_078c": (1634625*S//100, 0)}
ROLES = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def checked(path, expected):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(path)


def ns(s):
    return round(S * Decimal(s))


def cues(path):
    checked(path, ROLES)
    by_tag, flow = defaultdict(list), Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"]
            assert tag == r["REC"][:6]
            d, m, y = r["Date"].split("-")
            m = {"מרץ": "3", "מאי": "5"}.get(m, m)
            assert date(int(y), int(m), int(d)).timetuple().tm_yday == int(tag[2:5])
            name = "sw" + y[-2:] + "_" + tag[2:]
            rows = by_tag[name]
            if int(r["Whale"]) <= 1 or not r["Focal"] or float(r["Focal"]) != 0:
                flow["wearer-or-unclear"] += 1
                continue
            n = int(r["nClicks"])
            gaps = [ns(r[f"ICI{i}"]) for i in range(1, n)]
            if n < 3 or min(gaps) <= 0:
                flow["short-or-invalid"] += 1
                continue
            t = ns(r["TsTo"])
            end = t + sum(gaps)
            if name in CUTS:
                cut, shift = CUTS[name]
                if t < cut <= end:
                    flow["crossing"] += 1
                    continue
                if t >= cut:
                    t, end = t + shift, end + shift
            rows.append((t, end))
            flow["cue"] += 1
    print("coda flow", flow)
    return by_tag


def trains(path, tags):
    checked(path, CLICKS)
    want = {('"'+tag+'"').encode(): tag for tag in tags}
    marks = {tag: [] for tag in tags}
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, t, tag, _ = line.split()
            if tag in want:
                marks[want[tag]].append(ns(t.decode()))
    for seq in marks.values():
        seq.sort()
    return marks


def segment(tag, a, b):
    if tag not in CUTS:
        return True
    cut, shift = CUTS[tag]
    return b < cut or a >= cut + shift


def direct(seq, tag, t):
    j = bisect_left(seq, t)
    recent = j > 0 and t - seq[j-1] <= MAX and segment(tag, seq[j-1], t)
    active = (recent and j >= 6 and segment(tag, seq[j-6], t)
              and all(MIN <= b-a <= MAX for a, b in pairwise(seq[j-6:j])))
    return recent, active


def intervals(seq, tag):
    # Closed integer-nanosecond intervals. The decision at a mark uses
    # only strictly earlier marks, so the previous state includes that tick.
    spans, run = [], 0
    for i, t in enumerate(seq):
        run = run + 1 if i and MIN <= t - seq[i-1] <= MAX else 0
        if run < 5:
            continue
        a, b = t + 1, min(t + MAX, seq[i+1] if i+1 < len(seq) else t + MAX)
        if tag in CUTS:
            cut, shift = CUTS[tag]
            if seq[i-5] < cut + shift:
                b = min(b, cut-1)
        if a <= b:
            if spans and spans[-1][1] + 1 == a:
                spans[-1] = spans[-1][0], b
            else:
                spans.append((a, b))
    return [a for a, _ in spans], [b for _, b in spans]


def intersects(spans, a, b):
    left, right = spans
    j = bisect_left(right, a)
    return j < len(left) and left[j] <= b


def boundary_check():
    gen = random.Random(429)
    for tag in ("test", *CUTS):
        offset = CUTS.get(tag, (0, 0))[0] - 20*S
        seq = list(accumulate([gen.choice((0, MIN-1, MIN, S//2, S, MAX, MAX+1))
                               for _ in range(500)], initial=offset))
        spans = intervals(seq, tag)
        assert spans[0]
        for tick in seq + spans[0] + spans[1]:
            for t in (tick-1, tick, tick+1, tick+MAX, tick+MAX+1):
                assert direct(seq, tag, t)[1] == intersects(spans, t, t)
    print("synthetic boundaries passed")


def score(tag, rows, seq):
    c = Counter(cues=len(rows), listed=len(rows) if seq else 0)
    spans = intervals(seq, tag)
    last = -10**20
    for t, end in sorted(rows, key=lambda ab: ab[1]):
        recent, active = direct(seq, tag, end)
        assert active == intersects(spans, end, end)
        c["recent"] += recent
        c["end"] += active
        if active and end - last >= 10*S:
            c["thinned"] += 1
            last = end
        for width, key in ((0, "within"), (2*S, "wide2"), (12*S, "wide12")):
            c[key] += intersects(spans, t-width, end+width)
    assert c["thinned"] <= c["end"] <= c["within"] <= c["wide2"] <= c["wide12"]
    assert c["end"] <= c["recent"] <= c["listed"]
    return c


def main(coda_path, click_path):
    by_tag = cues(coda_path)
    marks = trains(click_path, by_tag)
    keys = ("cues", "listed", "recent", "end", "thinned", "within", "wide2", "wide12")
    print("columns", *keys)
    stats = {}
    for tag, rows in sorted(by_tag.items()):
        c = stats[tag] = score(tag, rows, marks[tag])
        print("tag", tag, bool(marks[tag]), *(c[k] for k in keys))
    for drop in (False, True):
        days = defaultdict(Counter)
        for tag, c in stats.items():
            if drop and tag in CUTS:
                continue
            days[tag[:-1]].update(c)
        print("summary", "without-both" if drop else "all", "rows days days>=5")
        for key in keys:
            values = [v[key] for v in days.values()]
            print(key, sum(values), sum(n > 0 for n in values), sum(n >= 5 for n in values))


if __name__ == "__main__":
    boundary_check()
    if len(sys.argv) > 1:
        main(*map(Path, sys.argv[1:]))
