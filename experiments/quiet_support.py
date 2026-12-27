"""Which quiet comparison times could ever pass the #4057 gates?"""
from collections import Counter
from hashlib import sha256
import math
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE / "companion-coda-depth" / "score.py"
assert sha256(PARENT.read_bytes()).hexdigest() == (
    "f91f4ace3021e1a1672cb2332079480211e6adea4a21efa5d8f00751877b43c7")
p = runpy.run_path(str(PARENT))
matches = runpy.run_path(str(HERE / "qsp_verify.py"))["matches"]
assert [p[k] for k in ("DEPTH_GATE", "GAP_MIN", "MATCH_DEPTH", "MATCH_GAP",
                       "MATCH_V", "CTRL_AWAY", "MIN_CTRL")] == [5, 10, 20, 20, .1, 40, 8]


def valid(w, t):
    pc, pl, shift, _, _, c, l, *_ = w
    for a, tag, u in ((pc, c, t-shift), (pl, l, t)):
        if not (p["on_whale"](tag, u)
                and p["record_ok"](tag, u-90, u+60, len(a), 10)
                and p["depths_finite"](a, 10, u-30, u+60)):
            return False
    return True


def candidate(w, event, stats):
    pc, pl, shift, _, _, c, l, *_ = w
    tc, tl = event["e"], event["e"] + shift
    if not (p["on_whale"](c, tc) and p["on_whale"](l, tl)):
        stats["wear"] += 1
        return
    if not (p["record_ok"](c, tc-90, tc+60, len(pc), 10)
            and p["record_ok"](l, tl-90, tl+60, len(pl), 10)):
        stats["cover"] += 1
        return
    assert p["depths_finite"](pc, 10, tc-30, tc+60)
    assert p["depths_finite"](pl, 10, tl-30, tl+60)
    dc, dl = p["at"](pc, 10, tc), p["at"](pl, 10, tl)
    if min(dc, dl) < 5:
        stats["shallow"] += 1
        return
    if abs(dc-dl) < 10:
        stats["gap"] += 1
        return
    v = p["vspeed"](pl, 10, tl)
    assert math.isfinite(v) and math.isfinite(p["at"](pl, 10, tl-60))
    stats["kept"] += 1
    return tl, dl, abs(dc-dl), v


def recover(root):
    csv = root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv"
    assert sha256(csv.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    codas = p["load_codas"](csv)
    stats, cues = Counter(), []
    for a, b, ref, date in p["PAIRS"]:
        offset, _ = p["estimate_offset"](codas[a], codas[b])
        assert abs(offset-ref) <= .1
        depth = {k: p["load_depth"](root/"S06", k)[0] for k in (a, b)}
        for c, l, delta in ((a, b, offset), (b, a, -offset)):
            pc, pl = depth[c], depth[l]
            fc, fl = ([v for v in codas[k] if v["focal"]] for k in (c, l))
            sc, sl = ([v["s"] for v in f] for f in (fc, fl))
            lo, hi = p["overlap_window"](c, l, len(pc), len(pl), 10, 10, delta)
            first, last = math.ceil(lo+delta+90), math.floor(hi+delta-60+1e-9)
            w = (pc, pl, delta, sc, sl, c, l, first, last)
            for event in fc:
                stats["total"] += 1
                if p["double_credit"](event, fl, event["s"]+delta):
                    stats["double"] += 1
                    continue
                cue = candidate(w, event, stats)
                if cue is not None:
                    cues.append((date, w, cue))
    assert stats == Counter(total=497, double=102, wear=73, cover=14, shallow=103,
                            gap=193, kept=12), stats
    assert Counter(d for d, _, _ in cues) == {"2015-03-31": 1, "2015-04-01": 11}
    for _, w, cue in cues:
        first, last = w[-2:]
        grid = range(first+(-first)%10, last+1, 10)
        hits = matches(*w[:5], *cue, grid)
        assert not any(valid(w, t) for t in hits)
    print("calls 497, double 102, wear 73, cover 14, shallow 103, gap 193")
    print("retained 12 (31 March 1, 1 April 11), listener phase zero matches 0")
    return cues


def integer(cues):
    combined = Counter()
    by_date = Counter()
    for date, w, cue in cues:
        pc, pl, shift, sc, sl, c, l, first, last = w
        t0, dl, gap, v = cue
        ts = np.arange(first, last+1)
        tl = ts.astype(float)
        tc = tl-shift
        caller = pc[np.rint(tc*10).astype(int)]
        listener = pl[10*ts]
        delta = abs(caller-listener)
        vel = (listener-pl[10*ts-200])/20
        ok = (caller >= 5) & (listener >= 5) & (delta >= 10)
        ok &= (abs(listener-dl) <= 20) & (abs(delta-gap) <= 20)
        ok &= (abs(vel-v) <= .1) & (abs(tl-t0) > 40)
        ok &= ~p["near_mask"](np.array(sc), tc) & ~p["near_mask"](np.array(sl), tl)
        proposed = ts[ok].tolist()
        assert proposed == matches(*w[:5], *cue, ts.tolist())
        valid_times = [t for t in proposed if valid(w, t)]
        counts = Counter(t % 10 for t in valid_times)
        combined.update(counts)
        by_date[date, max(counts.values(), default=0)] += 1
    print("across all cues by phase 0..9", *[combined[i] for i in range(10)])
    for (date, best), size in sorted(by_date.items()):
        print(date, "best per cue", best, "number of cues", size)
    print("any hit", bool(combined), "any eight", any(n >= 8 for _, n in by_date))
    print("all integer static sets independently verified")


def outer(w, cue):
    pc, pl, shift, sc, sl, *_ = w
    t0, dl, gap, v = cue
    # This is a superset, with no clipping to the control calendar.
    # Include a one-nanosecond slack on necessary timing conditions.
    pad = 1e-9
    ix = np.flatnonzero(np.isfinite(pl) & (pl >= 5) & (abs(pl-dl) <= 20+pad))
    li = pl[ix]
    tl = ix/10
    tc = tl-shift
    possible = np.zeros(len(ix), bool)
    # Two rounding errors of at most 0.05 s each. Include ties.
    for k in (-1, 0, 1):
        j = np.rint(tc*10).astype(int)+k
        dc = pc[j.clip(0, len(pc)-1)]
        dist = abs(dc-li)
        ok = (j >= 0) & (j < len(pc)) & (abs(j/10-tc) <= .1+pad)
        possible |= ok & (dc >= 5) & (dist >= 10) & (abs(dist-gap) <= 20+pad)
    n_depth = int(possible.sum())
    speed = np.zeros(len(ix), bool)
    for k in (-1, 0, 1):
        j = ix-200+k
        old = pl[j.clip(0, len(pl)-1)]
        speed |= (j >= 0) & (abs((li-old)/20 - v) <= .1+pad)
    possible &= speed
    n_speed = int(possible.sum())
    possible &= abs(tl-t0) >= 39.95-pad
    n_apart = int(possible.sum())
    # Quiet windows are tested at the listener sample centre and
    # that same centre converted to the caller clock.
    for starts, times in ((sl, tl), (sc, tc)):
        possible &= ~p["near_mask"](np.array(starts), times, half=59.95-pad)
    ids = ix[possible]
    last, packed = -100, 0
    for i in ids:
        if i-last >= 99:
            packed += 1
            last = i
    return n_depth, n_speed, n_apart, len(ids), packed


def bound(cues):
    print("listener samples by successive gates, summed over cues (not independent)")
    print("date cues depth_gap speed away quiet largest_quiet largest_packing")
    for day in sorted({d for d, _, _ in cues}):
        table = np.array([outer(w, cue) for d, w, cue in cues if d == day])
        print(day, len(table), *table[:, :4].sum(axis=0), *table[:, 3:].max(axis=0))
        print("eight ruled out", bool(table[:, 4].max() < 8))


if __name__ == "__main__":
    root, mode = sys.argv[1:]
    assert mode in ("support", "primary", "bound")
    cues = recover(Path(root))
    if mode == "primary":
        integer(cues)
    elif mode == "bound":
        bound(cues)
