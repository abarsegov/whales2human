"""FL272. Do both directions survive together in the recorded brackets?"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
import io
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive as a
import inject as p
import window as w

COS = np.cos(np.deg2rad(6))
CHORD = 2*np.sin(np.deg2rad(3))


def readouts(x, cal, origin, wanted, m, links, center):
    # Full waveform, full filter and noise history, full spacing competition.
    # Omit expensive direction fits only AFTER selection has finished.
    save = m._band, m._energy, m._pick
    want = np.zeros(x.shape[1], dtype=bool)
    for r in wanted:
        t, y = int(r["at_q"])-origin, int(r["a"])-origin
        assert 128 < y < t < len(want)-128
        want[t-64:t+65] = True
        want[y] = True

    def select(power, nf, threshold, mind):
        t = links.pick(power, nf, threshold, mind)
        pad = len(power)-len(want)
        return t[(t >= pad) & want[np.maximum(0, t-pad)]]

    try:
        m._band, m._energy, m._pick = links.band, links.energy, select
        center.__globals__["_pick"] = select
        y = np.stack([links.band(row, m.SOS) for row in x])
        energy = links.energy(y, 8)
        # Compute the full-length waveform once. Shifted replay prepends zeros.
        rows = iter([*y])
        m._band = lambda row, sos: next(rows)
        m._energy = lambda data, width: energy
        ordinary, floor = m.detect(x)
        rows = iter([*y])
        short, noise = m.detect(x, mind=32)
        assert np.array_equal(floor, noise)
        rows = iter([*y])
        center.__globals__.update(_band=m._band, _energy=m._energy)
        aligned, nf = center(x, mind=32)
        assert np.array_equal(nf, noise)
        assert np.array_equal(short[:, :2], aligned[:, :2])
        # Do the shift with its own filter and energy, including the prefix.
        m._band, m._energy = links.band, links.energy
        shifted, _ = m.detect(np.pad(x, ((0, 0), (8000, 0))))
    finally:
        m._band, m._energy, m._pick = save

    def unpack(raw, pad=0):
        d, u = m.directions(m.usable(raw).astype("f4"), cal, 11.8)
        keep = d[:, 8] < 4.6
        ts = np.rint(d[keep, 0].astype(float)*16000).astype(int)+origin-pad
        return list(zip(map(int, ts), u[keep]))
    return unpack(ordinary), unpack(short), unpack(shifted, 8000), unpack(aligned)


def score(marks, q, anchor, far):
    inside = [(t, u) for t, u in marks if abs(t-q) <= 64]
    new = [(t, u) for t, u in inside if u @ anchor >= COS]
    answer = []
    for threshold in (16, 0):
        same = [(z, v) for z, v in inside
                if any(abs(z-s) <= threshold and v @ w >= COS for s, w in far)]
        offsets = sorted(set(z-t for z, _ in same for t, _ in new if z != t))
        alternate = set()
        for t, u in marks:
            if not q-64 <= t <= q+64 or np.linalg.norm(u-anchor) > CHORD:
                continue
            for former, source in far:
                for k, v in marks:
                    if (t != k and q-64 <= k <= q+64 and former-threshold <= k <= former+threshold
                            and np.linalg.norm(source-v) <= CHORD):
                        alternate.add(k-t)
        assert offsets == sorted(alternate)
        answer.append(tuple(offsets))
    return int(bool(new)), answer[0], answer[1]


def evaluate(path):
    meta = {r["recorder"][-3:]:r for r in csv.DictReader(io.StringIO(p.src(p.GEOMETRY)))
            if r["recorder"] in ("BLE2018-384", "BLE2019-705")}
    m, links = p.imports()
    center = w.fitters(m, links)[1]
    out = []
    for name, (record, rows) in sorted(a.roster().items()):
        src = a.decode(name, (path/(name+".clip")).read_bytes())
        x = src.T.astype("f4") / np.float32(2**31)
        target = name[4:7]
        cal = links.calibration(meta[target])
        origin = 0 if target == "384" else (325-int(record["delta"]))*16000
        ordinary, short, shift, aligned = readouts(x, cal, origin, rows, m, links, center)
        for r in rows:
            prior, = [u for t, u in ordinary if t == int(r["a"])]
            q = int(r["at_q"])
            far = [(s, v) for s, v in ordinary if abs(s-q) <= 64]
            angle = min((np.rad2deg(np.arccos(np.clip(v @ prior, -1, 1))) for s, v in far),
                        default=None)
            assert (angle is None) == (not r["angle"])
            if far:
                assert round(angle, 3) == float(r["angle"]) >= 20
                assert r["arm"] == "far"
            raw, kept, exact = score(short, q, prior, far)
            noise, _, _ = score(shift, q, prior, far)
            assert raw == int(r["short"]) and noise == int(r["shift"])
            alt, both, fixed = score(aligned, q, prior, far)
            out.append(dict(date=record["file384"][:8], key=(r["pair"], r["target"]),
                            far=bool(far), raw=raw, kept=int(bool(kept)), exact=int(bool(exact)),
                            delta=kept, shift=noise, center=alt, paired=int(bool(both)),
                            fixed=int(bool(fixed)), centered_delta=both))
    assert len(out) == 229
    return out


def contrast(records, key, strict):
    pairs = defaultdict(lambda: {True:[], False:[]})
    for r in records:
        combined = r[key] if r["far"] or not strict else r["raw" if key == "kept" else "center"]
        pairs[(r["date"], r["key"])][r["far"]].append(F(combined-r["shift"]))
    bydate = defaultdict(list)
    for (date, _), arms in pairs.items():
        bydate[date].append(mean(arms[True])-mean(arms[False]))
    days = {d:mean(z) for d, z in bydate.items()}
    assert len(days) == 8 and len(pairs) == 32
    pooled = mean(days.values())
    omit = [mean([z for k, z in days.items() if k != day]) for day in days]
    print(key, "excess minimum maximum omission, points",
          *(f"{float(100*z):.5f}" for z in (pooled, min(omit), max(omit))))
    if key == "raw":
        assert round(float(100*pooled), 2) == 4.45
        assert round(float(100*min(omit)), 2) == -5.62


def report(rows):
    far = [r for r in rows if r["far"]]
    blank = [r for r in rows if not r["far"]]
    assert len(far) == 40 and len(blank) == 189
    print("days  n shift short dual same-peak centered dual same-peak")
    def show(name, sub):
        print(name, len(sub), *(sum(r[k] for r in sub)
              for k in ("shift", "raw", "kept", "exact", "center", "paired", "fixed")))
    for group, part in (("far", far), ("blank", blank)):
        show(group, part)
        print("short vs center", sorted(Counter((r["raw"], r["center"]) for r in part).items()))
    for key in ("raw", "kept", "center", "paired"):
        contrast(rows, key, key in ("kept", "paired"))
    recovered = [r for r in far if r["raw"]]
    assert len(recovered) == 12
    dates = sorted({r["date"] for r in far})
    drop = []
    for d in dates:
        show(d, [r for r in far if r["date"] == d])
        other = [F(r["kept"]) for r in recovered if r["date"] != d]
        if other:
            drop.append(mean(other))
    for key in ("delta", "centered_delta"):
        print("far minus near at coexisting peaks, samples", key,
              sorted(v[key] for v in far if v[key]))
    use = [r for r in recovered if r["kept"]]
    n = len(use)
    support = len({r["date"] for r in use})
    print("retained fraction", F(n, len(recovered)), "dates", support,
          "worst defined omission", min(drop))
    print("coexistence gate", 4*n >= 3*len(recovered) and support >= 3 and min(drop) >= F(2, 3))


if __name__ == "__main__":
    assert __debug__
    report(evaluate(Path(sys.argv[1])))
