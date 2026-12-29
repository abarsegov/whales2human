"""Independent replication of #4919 at the nominal compass offsets.

Integer units are tenths of a second and tenths of a degree. Start in a
Git checkout containing the pinned #3847 file. No external packages.
"""
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal
import gzip
import hashlib
import io
from itertools import permutations
import math
from statistics import mean
import subprocess

PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
SOURCE = "experiments/tagged-course/norway/headings.csv.gz"
SHA = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
DATES = [
    ("2005-07-18", ("sw05_199a", "sw05_199b", "sw05_199c"), (), "20:14:00", 130),
    ("2019-09-12", ("sw19_255b", "sw19_255c"), ("sw19_255d",), "09:04:18", 130),
    ("2019-09-16", ("sw19_259a", "sw19_259b"), (), "10:58:47", 1500),
]


def tick(s):
    d = datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    length = d - datetime(1970, 1, 1, tzinfo=timezone.utc)
    assert length.microseconds % 100000 == 0
    return length.days * 864000 + length.seconds * 10 + length.microseconds // 100000


def data():
    stream = subprocess.check_output(["git", "show", f"{PIN}:{SOURCE}"])
    assert hashlib.sha256(stream).hexdigest() == SHA
    by = defaultdict(dict)
    for r in csv.DictReader(io.StringIO(gzip.decompress(stream).decode("utf-8"))):
        t = tick(r["start_utc"])
        table = by[r["tag"]]
        assert t not in table
        table[t] = r
    assert sum(map(len, by.values())) == 37301
    for _, tags, _, _, _ in DATES:
        for tag in tags:
            seq = sorted(by[tag])
            assert seq and all(q-p >= 600 for p, q in zip(seq, seq[1:]))
    return dict(by)


def valid(r):
    h, p, z = [float(r[k] or "nan") for k in ("heading_deg", "pitch_deg", "least_depth_m")]
    if (r["usable"] in ("yes", "care") and all(map(math.isfinite, (h, p, z)))
            and abs(p) <= 60 and z > 100):
        v = Decimal(r["heading_deg"]) * 10
        assert 0 <= v <= 3600 and int(v) == v
        return int(v) % 3600
    return None


def layout(rows, group):
    date, votes, extra, start, _ = group
    rec = [(t, r) for tag in votes + extra for t, r in rows[tag].items()]
    hi = min((t for t, r in rec if r["session"] != "Baseline"), default=10**18)
    blocked = sorted({t for t, r in rec if r["sonar"] == "yes"})
    allowed = {k: {t: u for t, r in rows[k].items() if (u := valid(r)) is not None}
               for k in votes}
    return allowed, (tick(date+"T"+start), hi, blocked)


def good(start, end, env):
    first, last, sonar = env
    return (first <= start and end <= last
            and all(end <= t or start >= t + 36600 for t in sonar))


def chain(series, end, n):
    return all(end-i*600 in series for i in range(n))


def vote(target, ref, actual=False):
    delta = (target - ref + 1800) % 3600 - 1800
    ok = 2 <= abs(delta) < 1798 if actual else 150 <= abs(delta) <= 1500
    return ((delta > 0) - (delta < 0)) if ok else 0


def opposed(donor, focal, a, t):
    x = vote(donor[a], focal[t-600])
    return x if x and x == -vote(focal[t-2400], focal[t-600]) else 0


def score(rows, group, shift=None):
    _, tags, _, _, g = group
    headings, env = layout(rows, group)
    wait, delta = (g, 0) if shift is None else (shift, shift)
    counts = Counter()
    cases = {}
    rep = defaultdict(list)
    for A, B in permutations(tags, 2):
        donor, focal = headings[A], headings[B]
        starts = sorted(rows[A])
        for t in rows[B]:
            counts["all"] += 1
            if not chain(focal, t, 5) or not good(t-2400, t+600, env):
                continue
            counts["B"] += 1
            cap = t-wait-600
            j = bisect_right(starts, cap)
            if not j or cap-starts[j-1] >= 600:
                continue
            a = starts[j-1]
            if not chain(donor, a, 4) or not good(a-1800+delta, a+600+delta, env):
                continue
            counts["both"] += 1
            s = opposed(donor, focal, a, t)
            if s:
                counts["opp"] += 1
                cases[A, B, t] = a
                response = vote(focal[t], focal[t-600], actual=True)
                rep[A, B].append((response*s, response*vote(donor[a-1800], focal[t-600])))
    nums = [counts[k] for k in ("all", "B", "both", "opp")]
    hist = [Counter(pair[i] for pairs in rep.values() for pair in pairs) for i in (0, 1)]
    means = [mean(mean(x[i] for x in v) for v in rep.values()) for i in (0, 1)]
    return cases, nums, hist, means


def main():
    rows = data()
    print("input", SHA, sum(map(len, rows.values())), "keys")
    print("day shift_s all B both opposed recent(+/-/0) old(+/-/0) recent old difference changed_keys changed_anchors")
    for idx, group in enumerate(DATES):
        g = group[-1]
        summary = []
        for d in (None, -g, 0, g):
            cases, counts, hist, (r, p) = score(rows, group, d)
            if d is None:
                nom = cases
            changed = len(nom.keys() ^ cases.keys())
            other = sum(nom[k] != cases[k] for k in nom.keys() & cases.keys())
            print(group[0], "guard" if d is None else d//10, *counts,
                  *("/".join(str(h[k]) for k in (1, -1, 0)) for h in hist),
                  f"{r:+.6f} {p:+.6f} {r-p:+.6f}", changed, other)
            if d is None:
                assert counts == [[5252,594,80,24], [1527,81,1,1], [1644,322,89,34]][idx]
                if idx == 0:
                    assert hist == [{1:12, -1:12}, {1:10, -1:5, 0:9}]
                    assert (round(r, 3), round(p, 3)) == (-.090, .210)
                elif idx == 1:
                    assert (r,p) == (-1,1)
                else:
                    assert round(r-p, 3) == .081
            summary.append((len(cases), round(r-p, 3)))
        if idx == 0:
            assert tuple((min(z), max(z)) for z in zip(*summary)) == ((23,25),(-.300,-.217))
        if idx == 1:
            assert all(x == 1 for x, _ in summary)


if __name__ == "__main__":
    main()
