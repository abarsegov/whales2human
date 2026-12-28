"""SXP-03/04. Equal-date transfer scores and frozen challenges at 8 kHz."""
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_score import columns, nums
from olm_verify import check_pair
from sxp_forecast import read_audit
from sxp_input import date
from sxp_audio import schedule

RESULT = "6245d871debfa9e6132609c4a69e174bffb789fb23daacfb7367d0da516288c6"


def groups(days):
    assigned = {}
    last, i = None, 0
    for day in sorted(days):
        t = datetime.strptime(day, "%Y%m%d")
        if last is None or (t-last).days > 1:
            i += 1
        assigned[day] = i
        last = t
    return assigned


def table(label, sample, blocks, pooled=False):
    if not sample:
        print(label, "no cases")
        return {}
    days = defaultdict(list)
    observations = []
    for r in sample:
        d = date(r["key"][0])
        s, m, h, p, f = map(Q, r["predicted"])
        y = Q(r["y"])
        days[d].append(tuple((v-y)**2 for v in (s, m, h, p, f)))
        observations.append((d, y, s, m, h, p, f))
    daily = {d: columns(rows) for d, rows in sorted(days.items())}
    equal = columns(daily.values())
    for i, j in ((0, 1), (2, 1), (3, 4)):
        test = check_pair([(d, v, z[i], z[j]) for d, v, *z in observations])
        assert test == (equal[i]-equal[j], equal[i], equal[j])
    bins = defaultdict(list)
    for d, row in daily.items():
        bins[blocks[d]].append(row)
    s, m, h, p, f = columns([columns(g) for g in bins.values()]) if pooled else equal
    pct = f"{float(100*(s-m)/s):.6f}" if s else "undefined"
    print(label, len(sample), len({r["key"][0] for r in sample}), len(days), len(bins),
          nums([s, m, s-m]), pct, nums([h-m, p-f]))
    return daily


def primary(sample, blocks):
    daily = table("all", sample, blocks)
    if not daily:
        return
    print("Date n S-M")
    contributions = {}
    for d, (s, m, h, p, f) in daily.items():
        contributions[d] = s-m
        print(d, sum(date(r["key"][0]) == d for r in sample), nums([s-m]))
    total = sum(contributions.values())
    biggest = max(contributions, key=lambda d: abs(contributions[d]))
    share = float(100*contributions[biggest]/total) if total else float("nan")
    print("Largest absolute contribution, signed percent of net", biggest, f"{share:.6f}")
    print("Dates positive tied negative", sum(z > 0 for z in contributions.values()),
          sum(z == 0 for z in contributions.values()), sum(z < 0 for z in contributions.values()))
    if len(daily) < 2:
        print("Insufficient dates for uncertainty and deletions")
        return
    z = np.array(list(daily.values()), dtype=float)
    ix = np.random.default_rng(178980).integers(len(z), size=(20000, len(z)))
    boot = z[ix].mean(axis=1)
    print("Date bootstrap interval S-M", nums(np.percentile(boot[:, 0]-boot[:, 1], [2.5, 97.5])))
    if np.all(boot[:, 0] > 0):
        print("Date bootstrap percent interval",
              nums(np.percentile(100*(1-boot[:, 1]/boot[:, 0]), [2.5, 97.5])))
    else:
        print("Date bootstrap percent undefined")
    leave = [columns([v for d, v in daily.items() if d != omitted]) for omitted in daily]
    if all(q[0] > 0 for q in leave):
        percent = [100*(s-m)/s for s, m, *_ in leave]
        print("Leave-date percent range", nums([min(percent), max(percent)]))
    else:
        print("Leave-date percent undefined")


def challenge(sample, codes, rec):
    table("same-single", [r for r in sample if r["single"]], codes)
    table("high-overlap", [r for r in sample if r["strong"]], codes)
    table("equal-blocks", sample, codes, True)
    for site in sorted({v[0] for v in rec.values()}):
        table("omit-"+site, [r for r in sample if rec[r["key"][0]][0] != site], codes)
    first = {}
    for r in sample:
        f, _, t = r["key"]
        first[f] = min(first.get(f, t), t)
    table("first-only", [r for r in sample if first[r["key"][0]] == r["key"][2]], codes)


def main(mode, cal, audit, labels):
    raw = labels.read_bytes()
    assert sha256(raw).hexdigest() == RESULT
    sample = json.loads(raw)
    rec, frames = read_audit(cal, audit)
    days = {date(f) for f, n in frames.items() if schedule(n)}
    blocks = groups(days)
    assert len(sample) == len({tuple(row["key"]) for row in sample})
    assert all(r["key"][2] in schedule(frames[r["key"][0]]) for r in sample)
    print("Scored SHA256", RESULT)
    print("Scheduled dates and blocks", len(days), len(set(blocks.values())))
    print("Group cases files dates blocks S M S-M percent H-M P-F")
    if mode == "primary":
        primary(sample, blocks)
    elif mode == "challenge":
        challenge(sample, blocks, rec)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(sys.argv[1], *(Path(p) for p in sys.argv[2:]))
