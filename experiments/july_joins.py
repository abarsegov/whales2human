"""NJ-01. python -I july_joins.py PATH_TO_NEAR_JOIN_CALLS_CSV PATH_TO_RAW_FLAC"""
import csv
from hashlib import md5, sha256
import importlib.util
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

DAY = "2017-07-31"
MIN = 2400
FS = 50000
CONTROL = (2411.2878, 2411.6369)
DETECTOR = "e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f"
AUDIO = "a904d166948c50f6dbb2aaaa5239244ec586be6cd0402f0329c2798e6e91dfca"
CSV = "df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e"


def inputs(csv_path):
    assert sha256(csv_path.read_bytes()).hexdigest() == CSV
    calls = {}
    with csv_path.open(newline="") as f:
        for row in csv.DictReader(f):
            assert row["kind"] in ("three", "coda") and int(row["stray"]) <= 8
            t, d = float(row["start"]), float(row["delay_ms"])
            marks = t + np.cumsum([0.] + list(map(float, row["gaps_ms"].split()))) / 1000
            calls.setdefault(row["encounter"], []).append((t, d, marks))

    def copy(a, b):
        dt = b[2][:, None] - a[2]
        # Same pivot rule as near_join.same, including the unfiltered lookback.
        need = max(3, int(np.ceil(.75 * min(dt.shape))))
        return any(np.sum(np.min(abs(dt - p), axis=1) <= .0015) >= need for p in dt.flat)

    pairs = []
    for k, (day, seq) in enumerate(calls.items()):
        seq.sort(key=lambda q: (q[0], q[2][-1], q[1]))
        taken = [b for i, b in enumerate(seq)
                 if not any(copy(a, b) for a in seq[max(i-40, 0):i]
                            if b[0]-a[0] <= 8 and abs(b[1]-a[1]) >= 1)]
        for i, (s, d, _) in enumerate(taken):
            for t, e, _ in taken[i+1:]:
                if t-s >= 60:
                    break
                if abs(e-d) >= 1:
                    pairs.append((day, s, t, int(s//300) + 1000*k))
        if day == DAY:
            assert CONTROL[0] in [q[0] for q in taken] and CONTROL[1] not in [q[0] for q in taken]
    return pairs, {s: (d, marks) for s, d, marks in calls[DAY]}


def describe(label, pairs):
    gaps = np.array([t-s for _, s, t, _ in pairs])
    blocks = np.array([b for _, _, _, b in pairs])
    j = (.15 <= gaps) & (gaps < 1.)
    w = (1. <= gaps) & (gaps < 3.)
    def lograte(m):
        return np.log(((j & m).sum()+.5) / ((w & m).sum()+.5)*2/.85)
    center = lograte(True)
    folds = [lograte(blocks != b) for b in np.unique(blocks)]
    se = np.std(folds) * np.sqrt(len(folds)-1)
    estimate, lo, hi = np.exp(center + se * np.array([0., -1.96, 1.96]))
    print(label, j.sum(), w.sum(), len(folds), "blocks", "%.4f [%.4f, %.4f]" % (estimate, lo, hi))
    return int(j.sum()), int(w.sum())


def minute(path):
    detector = Path(__file__).resolve().with_name("array_codas.py")
    assert sha256(detector.read_bytes()).hexdigest() == DETECTOR
    spec = importlib.util.spec_from_file_location("array_codas", detector)
    ac = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ac)
    raw = path.read_bytes()
    assert md5(raw).hexdigest() == "26cc5cc81ac6c390f47073f034d860c5"
    assert sha256(raw).hexdigest() == AUDIO
    del raw
    data, sr = sf.read(str(path), dtype="int16", always_2d=True)
    print("NOAA", sr, data.shape, "detector", DETECTOR[:10])
    assert sr == 500000 and data.shape[1] == 6 and abs(len(data)/sr - 60) < .1
    x = np.stack([np.clip(np.rint(resample_poly(col.astype(np.float32), 1, 10)), -32768, 32767)
                  for col in data.T])
    del data
    x = np.pad(x, ((0, 0), (int(FS*ac.MARGIN),)*2))
    c, _ = ac.clicks(x, ((3, 4), 1, -38.70))
    c[:, 0] -= ac.MARGIN
    c = c[(c[:, 0] >= .5) & (c[:, 0] < 59.5)]
    y = ac.bandpass(x[3:4])[0, int(FS*ac.MARGIN):]
    return c, c[c[:, 3] < ac.HIGH], y


def fit(c, marks, d, tol=1.5, offset=355, reverse=False, anchor=False):
    # Exact search in ms. A pulse cannot match two partners in a window
    # of width <=3 ms (peak separation 6 ms), nor can one partner be reused.
    sign = 1 if d < -20.5 else -1
    low, high = offset-35, offset+35
    direction = sign * (c[:, 2]-d)
    ii = np.flatnonzero((direction >= 1) & (direction <= 3.5))
    diff = 1000*(c[ii, 0] - marks[:, None]) * (-sign if reverse else sign)
    src, col = np.where((diff >= low-tol) & (diff <= high+tol))
    lags, ids = diff[src, col], ii[col]
    best, result = (0,), (0, np.nan, np.nan, [], [])
    for left in np.unique(lags):
        active = np.flatnonzero((lags >= left) & (lags <= left+2*tol+1e-8))
        for bottom in np.unique(c[ids[active], 2]):
            delays = c[ids[active], 2]
            take = active[(delays >= bottom) & (delays <= bottom+.6+1e-9)]
            if anchor and 0 not in src[take]:
                continue
            n = len(take)
            assert len(set(src[take])) == len(set(ids[take])) == n
            r = lags[take]
            lag = np.clip((r.min()+r.max())/2, low, high)
            errors = abs(r-lag)
            key = (-n, errors.max(), errors.sum(), lag)
            if errors.max() <= tol+1e-8 and key < best:
                best, result = key, (n, lag, errors.max(), src[take], ids[take])
    return result

def cross(y, a, b):
    i, j = round(a*FS), round(b*FS)
    u = y[i-40:i+40].astype(float)
    v = np.lib.stride_tricks.sliding_window_view(y[j-70:j+70].astype(float), 80)
    return np.max(abs(v @ u) / (np.linalg.norm(u)*np.linalg.norm(v, axis=1)+1e-9))


def audit(s, row, other, c, full, y):
    d, absolute = row
    marks = absolute-MIN
    n, lag, err, src, ids = fit(c, marks, d)
    tight = fit(c, marks, d, .75)[0]
    all_freq = fit(full, marks, d)[0]
    rev = fit(c, marks, d, reverse=True)[0]
    anchor = fit(c, marks, d, anchor=True)[0]
    controls = [fit(c, marks, d, offset=355+80*k)[0] for k in range(-4, 61) if k]
    ge = int(np.sum(np.array(controls) >= n))
    passed = n >= max(3, .75*len(marks)) and ge <= 3 and n > rev
    partner = c[ids, 0] if n else np.empty(0)
    inside = np.min(abs(partner[:, None] - (other[1]-MIN)), axis=1) <= .0006
    inside &= abs(c[ids, 2]-other[0]) <= .3
    print(f"{s:.4f} {d:.3f} {n}/{len(marks)} {lag:.3f} {err:.3f}",
          tight, all_freq, anchor, rev, ge, max(controls), int(inside.sum()), passed)
    if n:
        print("  source-index>partner-s/delay-ms",
              " ".join(f"{j+1}>{MIN+c[i,0]:.5f}/{c[i,2]:.3f}" for j, i in zip(src, ids)))
    if n >= 2:
        scores = [np.median([cross(y, start, end) for start, end in zip(marks[src], np.roll(partner, k))])
                  for k in range(n)]
        print("  waveform true then cyclic", " ".join(f"{v:.3f}" for v in scores))
    return passed


def main(csv_path, audio):
    pairs, calls = inputs(csv_path)
    assert describe("all", pairs) == (20, 40)
    july = [p for p in pairs if p[0] == DAY]
    assert describe("July31", july) == (6, 2)
    target = [(s, t) for _, s, t, _ in july if 2410 <= s < 2430 and .15 <= t-s < 1]
    endpoints = {s for pair in target for s in pair}
    print("selected", target)
    describe("remove joins", [p for p in pairs if p[0] != DAY or p[1:3] not in target])
    describe("remove endpoints", [p for p in pairs if p[0] != DAY or not endpoints.intersection(p[1:3])])
    full, c, y = minute(audio)
    print("interior detections before/after high-frequency veto", len(full), len(c))
    aligned, possible = 0, 0
    for s in sorted(endpoints.union(CONTROL)):
        d, a = calls[s]
        present = (abs(c[:, 0] - (a[:, None]-MIN)) <= .0006) & (abs(c[:, 2]-d) <= .3)
        aligned += np.any(present, axis=1).sum()
        possible += len(a)
        print("clock", s, np.any(present, axis=1).sum(), "/", len(a))
    print("clock total", aligned, possible)
    assert aligned >= .9*possible
    print("start delay matches lag max-error tight all-freq anchored reversed controls>= max-control in-pair flag")
    for i, (a, b) in enumerate([CONTROL]+target):
        print("positive-control" if not i else "pair", a, b)
        for start, other in ((a, b), (b, a)):
            audit(start, calls[start], calls[other], c, full, y)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
