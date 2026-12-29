"""SECT29-03. Rebuild the AMAR705 gaps, including the original repeat screen."""
import csv
from datetime import datetime
from collections import Counter, defaultdict
import hashlib
import sys
from pathlib import Path

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import FS, rows

PINS = {"BLE2019-705.parquet": "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
        "rows.csv": "73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b"}


def times(row, calls):
    if row["panel"] == "coda":
        r = calls[int(row["index"])-2]
        assert r["recording"] == row["file705"]
        return float(r["first"]), float(r["last"])
    t, s = [datetime.strptime(row[k], "%Y%m%dT%H%M%SZ") for k in ("file384", "file705")]
    start = (t-s).total_seconds() - 51 + 60*int(row["index"])
    return start+36., start+37.


def mask(q, a, z, period):
    # Parent discards a mark within 120 ms of its immediate raw predecessor,
    # even when that predecessor was itself dropped.
    t = np.asarray(sorted(q))
    keep = t[np.r_[True, np.diff(t) > .12]]
    cuts = keep[max(0, np.searchsorted(keep, a)-1):]
    width = max(4., 3*period)
    split = cuts[(np.diff(cuts, append=np.inf) >= width) & (cuts <= z+4)]
    return (float(split[0]) if len(split) else None), keep


def stream_flag(q, a, z, m):
    """Second calculation, visiting each raw mark in time order."""
    prev = last = None
    for t in sorted(q):
        take = prev is None or t-prev > .12
        prev = t
        if not take:
            continue
        if t >= a and last is not None and last <= z+4 and t - last >= max(4., 3*m):
            return last
        last = t
    return last if last <= z+4 else None


def sector(db, file, r):
    data = db.execute("SELECT second::DOUBLE AS t, bearing::DOUBLE AS b, height::DOUBLE AS h, "
                      "khz::DOUBLE AS f, echo AS e FROM read_parquet(?) "
                      "WHERE recording=? ORDER BY second", [str(file), r["file705"]]).fetchnumpy()
    t, b, h, f, e = (data[k] for k in ("t", "b", "h", "f", "e"))
    assert len(t) > 0 and not any(np.ma.is_masked(x) for x in data.values())
    inc = np.radians(float(r["height"]))
    elev = np.radians(h)
    cos = (np.sin(inc)*np.sin(elev) + np.cos(inc)*np.cos(elev)
           *np.cos(np.radians(b-float(r["bearing"]))))
    return t, t[(e == 0) & (f < 4.6) & (cos > np.cos(np.radians(3))+1e-9)]


def audit(folder):
    for f, pin in PINS.items():
        with open(folder/f, "rb") as src:
            if hashlib.file_digest(src, "sha256").hexdigest() != pin:
                raise ValueError(f)
    with open(folder/"rows.csv", newline="") as f:
        calls = list(csv.DictReader(f))
    probes = rows("probes")
    bycase = defaultdict(list)
    for ref in rows("angles"):
        p = probes[int(ref["prediction"])-1]
        assert p["case"] == ref["case"]
        bycase[ref["case"]].append((p, ref))
    expect = {r["case"]: r for r in rows("insert")}
    orig, qualified, tight = [], [], []
    restored = set()
    hist = Counter()
    checks = listed = 0
    db = duckdb.connect(config={"threads": 1, "memory_limit": "300MB"})
    for r in rows("cases"):
        k = r["case"]
        a, z = times(r, calls)
        m = float(r["period"])
        t, sector_t = sector(db, folder/"BLE2019-705.parquet", r)
        raw = list(sector_t[(sector_t >= a-15) & (sector_t < z+17)])
        def run(extra):
            q = raw + list(extra)
            first, _ = mask(q, a, z, m)
            assert first == stream_flag(q, a, z, m)
            return first
        onset = run([])
        assert onset is not None and abs(onset - float(r["s"])) < 1e-8, (k, onset)
        hits, strong, strict = [], [], []
        for p, ref in bycase[k]:
            gap = np.min(np.abs(t - int(p["sample"])/FS))
            # Check the decision is invariant to rounding the predicted sample.
            assert abs(gap-.015) > .5/FS, (k, "ambiguous timing")
            assert (gap <= .015) == bool(int(p["listed"]))
            peak = int(ref["peak"])/FS
            near = np.min(abs(t-peak)) <= .001
            assert near == bool(ref["near_angle"])
            listed += 1
            if p["kind"] == "gap" and ref["hit"] == "1":
                assert a-15 <= peak < z+17
                hits.append(peak)
                if ref["stage"] == "5":
                    strong.append(peak)
                    if p["listed"] == "0" and not near:
                        strict.append(peak)
        assert len(hits) <= 12
        flags = {}
        for key in range(1 << len(hits)):
            extra = [x for j, x in enumerate(hits) if (key >> j) & 1]
            flags[key] = run(extra) is not None
        checks += len(flags)
        for before, has_gap in flags.items():
            if not has_gap:
                if any(flags[before | (1 << i)] for i in range(len(hits))):
                    restored.add(int(k))
        erased = [i.bit_count() for i, flag in flags.items() if not flag]
        if erased:
            hist[min(erased)] += 1
        b, s = run(hits) is not None, run(strict) is not None
        assert (len(hits),len(strict),int(b),int(s)) == tuple(
            int(expect[k][field]) for field in ("broad","strict","gap_broad","gap_strict")), k
        if not b:
            orig.append(int(k))
        if run(strong) is None:
            qualified.append(int(k))
        if not s:
            tight.append(int(k))
        if strict:
            peak, = strict
            offsets = [i for i in range(-240,241) if run([peak+i/FS]) is None]
            left = peak - max(x for x in raw if x < peak)
            right = min((x for x in raw if x > peak), default=np.inf) - peak
            print(f"case {k}: raw left {left:.6f} s, right {right:.6f} s, threshold {max(4,3*m):.6f} s")
            print("  placements erasing flag", len(offsets), "of 481")
            print("  minimum distance from 120 ms repeat boundary (s)", f"{min(left,right)-.015-.12:.6f}")
        if r["panel"] == "coda":
            print("coda", r["index"], "broad / directional / strict gap remains",
                  int(b), int(run(strong) is not None), int(s))
    db.close()
    assert listed == 372 and len(orig) == 14 and tight == [18,26]
    print("Reproduced all 40 gaps, 372 listing and proximity checks and all insert.csv decisions.")
    print("Case-specific insertion subsets including empty:", checks)
    print("All hits remove:", orig)
    print("Directional only remove:", qualified)
    print("Strict remove:", tight)
    print("Minimum insertion count -> affected cases", sorted(hist.items()))
    print("Cases where one more insertion could restore a gap", sorted(restored))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
