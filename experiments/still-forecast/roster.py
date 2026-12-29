"""FL65. Build the issued decisions, then check only endpoint availability."""
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from typing import NamedTuple

import numpy as np

from fl65_prefix import prefix
from inputs import data, pressure, s06

BREAK = {"sw091a": 6432, "sw078c": 16346}


class Row(NamedTuple):
    tag: str
    date: str
    block: str
    uid: int
    t: int
    x: tuple
    other: int
    clean: bool
    y: float


def groups(rows, dates):
    blocks = {date: date for date in set(dates.values())}
    animals = defaultdict(set)
    for tag, stream in rows.items():
        for v in stream:
            if v.name not in ("", "UNID"):
                animals[v.name].add(dates[tag])
    for linked in animals.values():
        ids = {blocks[d] for d in linked}
        blocks = {d: min(ids) if b in ids else b for d, b in blocks.items()}
    return blocks


def track(path):
    p, fs, end = pressure(path)
    p = p.copy()
    for a, b in s06.FAULTS.get(s06.tag_of(path), []):
        pad = round(fs)
        p[max(0, round(a * fs) - pad):round(b * fs) + pad + 1] = np.nan
    return p, fs, end


def sample(p, fs, sec):
    j = math.floor(sec * fs)
    return float(p[j]) if 0 <= j < len(p) else math.nan


def make(stream, bad, p, fs, end, step):
    # Only grid points with a new completion can qualify.
    calls = sorted(stream, key=lambda c: (c.end, c.uid))
    ends = [c.end for c in calls]
    grid = sorted(set(5 * math.ceil(e / 5) for e in ends))
    last = -math.inf
    ready = []
    for t in grid:
        if t < 30 or t > end or t - last < 30 or t - 30 < step <= t:
            continue
        i = bisect_right(ends, t) - 1
        c = calls[i]
        e = c.end
        assert t - 5 < e <= t
        if bisect_left(ends, e) != i or c.role < 0 or c.uid in bad or c.n < 3:
            continue
        h = calls[bisect_right(ends, e - 30):i]
        if not h:
            continue
        d = [sample(p, fs, u) for u in range(t - 30, t + 1)]
        if not all(10 <= v <= 400 for v in d) or max(d) - min(d) > 2:
            continue
        x = (d[-1], d[-1] - d[-6], d[-1] - d[-16], d[-1] - d[0], max(d) - min(d),
             sum(abs(a - b) for a, b in zip(d, d[1:])), t - e, c.duration,
             c.n, e - h[-1].end, sum(v.end > e - 5 for v in h), len(h),
             sum(v.role == 1 for v in h), sum(v.role == 0 for v in h), int(h[-1].role == 0))
        ready.append((c.uid, t, x, int(c.role == 0), all(v.uid not in bad for v in h)))
        last = t
    return ready


def build(args, outcomes=False, verbose=False):
    paths, dates, calls, bad = data(args)
    block = groups(calls, dates)
    obs = []
    issued, missing = Counter(), Counter()
    for tag in sorted(calls):
        date = dates[tag]
        step = BREAK.get(tag, -math.inf)
        p, fs, end = track(paths[tag])
        if tag == "sw106a":
            end = min(end, 30625)
        ready = make(calls[tag], bad, p, fs, end, step)
        assert [(uid, t) for uid, t, *_ in ready] == prefix(calls[tag], bad, p, fs, end, step)
        for uid, t, x, z, clean in ready:
            issued[z] += 1
            if t + 30 > end or t < step <= t + 30 or not math.isfinite(sample(p, fs, t + 30)):
                missing[z] += 1
                continue
            y = sample(p, fs, t + 30) - x[0] if outcomes else math.nan
            obs.append(Row(tag, date, block[date], uid, t, x, z, clean, y))
        del p
    if verbose:
        print("verified S19A, #4592, 22 S06 tags, 14 dates and all prefix IDs")
        print("issued own other", issued[0], issued[1], "missing own other", missing[0], missing[1])
        print("scored", len(obs), "tags", len({r.tag for r in obs}),
              "dates", len({r.date for r in obs}), "blocks", len({r.block for r in obs}))
        print("date | block | own other | clean")
        for d in sorted(set(dates.values())):
            rows = [r for r in obs if r.date == d]
            a = sum(r.other for r in rows)
            print(d, block[d], len(rows) - a, a, sum(r.clean for r in rows))
        print("design support", support(obs))
    return obs


def support(obs):
    dates = {r.date for r in obs}
    both = sum(len({r.other for r in obs if r.date == d}) == 2 for d in dates)
    return (len(obs) >= 20 and len(dates) >= 4 and len({r.block for r in obs}) >= 3
            and min(sum(r.other == k for r in obs) for k in (0, 1)) >= 5 and both >= 2)


if __name__ == "__main__":
    build(sys.argv[1:], verbose=True)
