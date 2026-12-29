"""Exact support of tag-pair closure summaries without shared depth samples."""

from bisect import bisect_left
from collections import namedtuple
import csv
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import hashlib
import math
from pathlib import Path
from statistics import mean
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from oracle import oracle

# #4662 plan and settings, @SeiOkami. Source pins and credits in plan.md.
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06_READER = "0a6fc0e2dd61b680d58764960fd4912506855804"
DEPLOYMENTS = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
PAIRS = (
    ("2014-04-16", "sw14_106a", "sw14_106b", 12898, 2),
    ("2014-04-24", "sw14_114a", "sw14_114b", 4286, 2),
    ("2015-04-10", "sw15_100a", "sw15_100b", 2751, 5),
)
WEAR = {
    "sw14_106a": (9925, 30598),
    "sw14_106b": (0, 32117),
    "sw14_114a": (3050, 27988),
    "sw14_114b": (0, 23339),
    "sw15_100a": (0, 20510),
    "sw15_100b": (0, 33917),
}
DIGESTS = {
    "sw14_106a": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106b": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114a": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114b": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw15_100a": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100b": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
}
FLAGS = frozenset((
    106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465,
    550, 552, 555, 558, 644, 779, 781, 859, 860, 883, 892, 896, 1013,
    1038, 1072, 1194, 1198, 1206, 1237, 1238, 1340, 1347, 1376,
    1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657,
    1695, 1699, 1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254,
    2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773, 2774, 2838,
    2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462, 3641,
))
csv_tag = {f"sw{tag[5:]}": tag for tag in WEAR}

UNIT = 10**24
TICK = UNIT // 10
Cue = namedtuple("Cue", "row tag start end ici")
Window = namedtuple("Window", "row ia ib closed share both caller before")
Panel = namedtuple("Panel", "size ways lo hi min_sum max_sum")


def units(s):
    value = Decimal(s)
    if not value.is_finite():
        raise ValueError("nonfinite")
    a, b = value.as_integer_ratio()
    if UNIT % b:
        raise ArithmeticError("precision")
    return a * (UNIT // b)


def sample(t):
    q, r = divmod(t, TICK)
    return q + int(2*r > TICK or (2*r == TICK and q % 2 != 0))


def verify(path, digest):
    content = path.read_bytes()
    if len(digest) == 40:
        raw = content.replace(b"\r\n", b"\n")
        got = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    else:
        got = hashlib.sha256(content).hexdigest()
    if got != digest:
        raise ValueError(f"unexpected version of {path.name}")


def codas(path):
    verify(path, S19A)
    by_tag = {tag: [] for tag in WEAR}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            tag = csv_tag.get(r["Tag"])
            if tag is None:
                continue
            try:
                amount = units(r["nClicks"])
                if units(r["Focal"]) != UNIT or amount % UNIT or not 2 <= amount//UNIT <= 41:
                    continue
                start = units(r["TsTo"])
                ici = tuple(units(r[f"ICI{k}"]) for k in range(1, amount//UNIT))
                if min(ici) <= 0:
                    continue
            except (ValueError, InvalidOperation, TypeError, KeyError):
                continue
            try:
                duration = units(r["Duration"])
            except (ValueError, InvalidOperation, TypeError, KeyError):
                duration = 0
            by_tag[tag].append(Cue(n, tag, start, start+(duration if duration > 0 else sum(ici)), ici))
    grouped = {}
    for date, a, b, _, _ in PAIRS:
        for x in by_tag[a]:
            for y in by_tag[b]:
                if len(x.ici) == len(y.ici) and all(abs(u-v) <= UNIT//500 for u, v in zip(x.ici, y.ici)):
                    raise ValueError("possible duplicate, check timing before use")
        grouped[date] = [c for c in by_tag[a]+by_tag[b] if c.row not in FLAGS]
    if sum(map(len, by_tag.values())) != 194 or sum(map(len, grouped.values())) != 192:
        raise ValueError("unexpected input counts")
    return grouped


class Trace:
    def __init__(self, tag, data):
        self.on, self.off = (v * UNIT for v in WEAR[tag])
        self.p = data["p"].ravel().astype(float)
        if data["fs"].item() != 10:
            raise ValueError("expected 10 Hz")
        self.last = (len(self.p)-1)*TICK
        self.bad = np.r_[0, np.cumsum(~np.isfinite(self.p))]

    def valid(self, t):
        return t-90*UNIT >= self.on and t+60*UNIT <= self.last and t+60*UNIT < self.off

    @lru_cache(maxsize=None)
    def triple(self, i):
        if self.bad[i+601] != self.bad[i-900]:
            return None
        return (float(self.p[i-600]), float(self.p[i]), float(self.p[i+600]))


def inputs(path, folder):
    verify(ROOT / "tools/s06.py", S06_READER)
    verify(ROOT / "experiments/behaviour-labels/deployments.csv", DEPLOYMENTS)
    sys.path.insert(0, str(ROOT / "tools"))
    import s06
    records = {}
    for tag, digest in DIGESTS.items():
        source = folder / (tag + "prh10.mat")
        verify(source, digest)
        data = s06.loadmat(str(source), variable_names=["p", "fs"],
                           repair=("faults", "end", "compass"), blame="acc")
        records[tag] = Trace(tag, data)
    return codas(path), records


def endpoint(c, r):
    gap = abs(c[1]-r[1])
    pc = max(0., 2*c[1]-c[0])
    pr = max(0., 2*r[1]-r[0])
    both = gap - abs(pc-pr)
    caller = gap - abs(c[2]-pr)
    other = gap - abs(pc-r[2])
    measured = gap - abs(c[2]-r[2])
    share = ((measured-caller)+(other-both))/2
    return (measured >= 10, share, both >= 10, caller >= 10, abs(c[0]-r[0])-gap >= 10)


def windows(pair, offset, cues, records):
    date, a, b, _, _ = pair
    rows = []
    for cue in cues[date]:
        ct = records[cue.tag]
        rt = records[b if cue.tag == a else a]
        delta = -offset if cue.tag == a else offset
        t = cue.end + delta
        if cue.start + delta < 0 or not ct.valid(cue.end) or not rt.valid(t):
            continue
        ic = sample(cue.end)
        ir = sample(t)
        c, r = ct.triple(ic), rt.triple(ir)
        if c is None or r is None or min(c[1], r[1]) < 5 or abs(c[1]-r[1]) < 10:
            continue
        ia, ib = (ic, ir) if cue.tag == a else (ir, ic)
        rows.append(Window(cue.row, ia, ib, *endpoint(c, r)))
    return sorted(rows, key=lambda w: (w.ia, w.ib, w.row))


def panel(rows, span, check=True):
    # Each decision is projected onto both clocks by a constant translation.
    # Compatible predecessors are a common prefix of the two sorted index lists.
    ia = [x.ia for x in rows]
    ib = [x.ib for x in rows]
    if ia != sorted(ia) or ib != sorted(ib):
        raise ValueError("inconsistent time order")
    dp = [Panel(0, 1, 0, 0, 0., 0.)]
    for x in rows:
        j = min(bisect_left(ia, x.ia-span), bisect_left(ib, x.ib-span))
        prev = dp[j]
        take = Panel(prev.size+1, prev.ways, prev.lo+x.closed, prev.hi+x.closed,
                     prev.min_sum+x.share, prev.max_sum+x.share)
        omit = dp[-1]
        if take.size == omit.size:
            best = Panel(take.size, take.ways+omit.ways, min(take.lo, omit.lo),
                         max(take.hi, omit.hi), min(take.min_sum, omit.min_sum),
                         max(take.max_sum, omit.max_sum))
        else:
            best = take if take.size > omit.size else omit
        dp.append(best)
    result = dp[-1]
    if check:
        ref = oracle(rows, span)
        if ref[:4] != result[:4] or max(abs(x-y) for x, y in zip(ref[4:], result[4:])) > 1e-8:
            raise ValueError("oracle mismatch")
    return result


def limits(p):
    if not p.size:
        raise ValueError("missing date")
    return p.min_sum/p.size, p.max_sum/p.size


def summary(groups):
    return tuple(mean(col) for col in zip(*(limits(x) for x in groups)))


def main():
    cues, records = inputs(*map(Path, sys.argv[1:]))
    nominal = []
    for s in (-1, 0, 1):
        rows = [windows(pair, (pair[3] + s*pair[4])*UNIT, cues, records) for pair in PAIRS]
        n = sum(map(len, rows))
        m = sum(x.closed for seq in rows for x in seq)
        if (n, m) != {-1: (57, 40), 0: (57, 41), 1: (59, 42)}[s]:
            raise ValueError(("edge margins", s, n, m))
        print("clock", s, "n closed", n, m)
        if s == 0:
            nominal = rows
    if [len(r) for r in nominal] != [1, 17, 39] or [
            sum(x.closed for x in r) for r in nominal] != [1, 8, 32]:
        raise ValueError("per-date margins")
    if any(x.closed and not (x.both and x.caller and x.before) for r in nominal for x in r):
        raise ValueError("continuation checks")
    print("all 41 nominal closers also close under both references and before the cue")
    for closers in (False, True):
        sets = [[x for x in r if x.closed or not closers] for r in nominal]
        base = mean(mean(x.share for x in r) for r in sets)
        if abs(base - (2.06 if closers else 7.72)) > .01:
            raise ValueError("share")
        print("sample", "closing" if closers else "all", "equal-date share", f"{base:+.6f}")
        print("span date size ways min_closed max_closed min_share max_share")
        for span in (600, 1200, 1500):
            panels = [panel(r, span) for r in sets]
            for pair, p in zip(PAIRS, panels):
                print(span//10, pair[0], *p[:4], *(f"{v:+.6f}" for v in limits(p)))
            print(span//10, "combined", sum(p.size for p in panels), math.prod(p.ways for p in panels),
                  sum(p.lo for p in panels), sum(p.hi for p in panels),
                  *(f"{v:+.6f}" for v in summary(panels)))
    print("all nominal panels checked by conflict graph")


if __name__ == "__main__":
    main()
