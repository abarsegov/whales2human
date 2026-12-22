"""f8d65973. python -I hawaii_sensors.py UPSTREAM DATA AUDIO [--tracks UPSTREAM]"""
import argparse
from hashlib import md5, sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_forward as fw
import hawaii_phase as phase

DATE = "2017-09-18"
FS = 50000
MS = 50
WINDOW = 155
FILEHASH = {
    154: "0d828138db996c8131fc560b2099cec5e31c3c1361ecaef268228fcb6d32c155",
    155: "d8ee3bc128b48991142db164ce41fe3951d62b2ecfa139fe59c46ad63a56beea",
}


def files(root, audio):
    manifest = (root/"beat-clicks.md5").read_text().splitlines()
    names = [line.split()[:2] for line in manifest if line.endswith(DATE)]
    paths = {}
    for w, h in FILEHASH.items():
        checksum, obj = names[w]
        path = audio/Path(obj).name
        with path.open("rb") as file:
            digests = md5(), sha256()
            for block in iter(lambda: file.read(1024*1024), b""):
                for algo in digests:
                    algo.update(block)
        assert [d.hexdigest() for d in digests] == [checksum, h]
        info = sf.info(str(path))
        print(w, obj, checksum, info.samplerate, info.frames, info.channels, info.subtype, flush=True)
        assert (info.samplerate, info.channels, info.subtype) == (500000, 6, "PCM_16")
        assert abs(info.frames/500000-60) < .1
        paths[w] = path
    return paths


def audio_at(path, channels):
    # One channel at a time for resampling. Same low-pass and band-pass as the archived detector.
    x, rate = sf.read(str(path), dtype="int16", always_2d=True)
    filt = butter(4, (2500, 15000), "bandpass", fs=FS, output="sos")
    out = {}
    for k in channels:
        low = resample_poly(x[:, k].astype(np.float32), 1, 10)
        raw = np.clip(np.rint(low), -32768, 32767).astype(np.float32)
        out[k] = sosfiltfilt(filt, raw).astype(np.float32)
    return out


def correlation(wave, z, center, radius):
    # Lag decoded at a whole 50 kHz sample. A 20 us step is smaller than either tolerance.
    c = int(round(center))
    fragment = z[c-40-radius:c+40+radius].astype(float)
    assert len(wave) == 80 and len(fragment) == 80+2*radius
    ss = np.r_[0., np.cumsum(fragment**2)]
    denom = (ss[80:]-ss[:-80])*np.dot(wave, wave)
    scores = np.correlate(fragment, wave, "valid")/np.sqrt(np.maximum(0, denom)+1e-9)
    k = int(scores.argmax())
    return float(scores[k]), c-radius+k


def calibrate(path, table):
    signals = audio_at(path, (0, 2, 4, 5))
    slopes = np.arange(-500, 2501)/2000
    accepted = {}
    print("sensor retained inliers slope residual-median-ms qualifying")
    for k in [2, 4, 5]:
        points = []
        for t, d in table:
            if abs(d) < 1:
                continue
            p = round(t*FS)
            wave = signals[0][p-40:p+40].astype(float)
            r, m = max(correlation(wave, signals[k], p+lag*MS, 5*MS) for lag in (0., d))
            if r >= .5:
                points.append((d, (m-p)/MS))
        pts = np.array(points).reshape(-1, 2)
        err = abs(pts[:, 1, None]-pts[:, 0, None]*slopes)
        n = (err <= .1+1e-12).sum(0)
        best = np.flatnonzero(n == n.max())
        j = best[len(best)//2]
        passed = bool(n[j] >= 20 and 2*n[j] >= len(pts))
        med = round(float(np.median(err[:, j])), 5) if len(pts) else None
        print(k, len(pts), n[j], slopes[j], med, passed, flush=True)
        if passed:
            accepted[k] = slopes[j]
    if len(accepted) < 2:
        return None
    a, b = max(combinations(sorted(accepted), 2), key=lambda pair: abs(accepted[pair[0]]-accepted[pair[1]]))
    if abs(accepted[a]-accepted[b]) < .5:
        return None
    return sorted(((k, accepted[k]) for k in (a, b)), key=lambda row: row[1])


def targets(bp, trains, table):
    selected = {}
    chains = bp.follow(*(table/(1e5, 1e4)).T)
    for label in (333, 328):
        path = chains[label]
        times = table[path, 0]/1e5
        ix = path[np.r_[True, np.diff(times) > bp.REPEAT]]
        tr = next(track for track in trains if track.name == label)
        np.testing.assert_array_equal(table[ix, 0]/1e5, tr.t)
        selected[label] = (tr, ix)
    (A, a), (B, b) = selected.values()
    assert not bp.copy(A, B)
    window = next(k for w, k, _, _ in B.windows if w == WINDOW)
    times = B.t[window[:, None]+np.arange(-1, 2)]
    use = np.isfinite(A.phase(times[:, 1])) & (A.nearest(times) > bp.COINCIDE).all(1)
    centers = window[use]
    terms = bp.beat_terms(A, B, bp.memory(trains), 0)
    item = next(row for row in terms if row[-1] == WINDOW)
    assert item[3] == len(centers) >= bp.ENOUGH
    left = np.searchsorted(A.t, B.t[centers], side="right")-1
    changes = np.column_stack((a[left], a[left+1], b[centers-1], b[centers], b[centers+1]))
    print("original changes, original numerator, denominator", len(changes),
          round(item[0]-item[1], 7), round(item[2], 7))
    return changes, a, b


def test_pick(signals, powers, pair, t, d, alternative):
    (a, s0), (b, s1) = pair
    p = round(t*FS + s0*d*MS)
    i = int(np.argmax(powers[a][p-30:p+31]))+p-30
    if powers[a][i] < 6*np.median(powers[a][p-2500:p+2501]):
        return False
    pred = i + (s1-s0)*alternative*MS
    r, m = correlation(signals[a][i-40:i+40].astype(float), signals[b], pred, 10)
    if r < .5:
        return False
    return bool(powers[b][m-10:m+11].max() >= 6*np.median(powers[b][m-2500:m+2501]))


def audit(path, pair, table, changes, a, b):
    signals = audio_at(path, [k for k, _ in pair])
    powers = {k: uniform_filter1d(sig.astype(float)**2, 25) for k, sig in signals.items()}
    matched, exclusive, checks = set(), set(), []
    print("role required in-bounds own rival both own-only minus40 plus40 passes")
    for label, cols, other in [(333, (0, 1), b), (328, (2, 3, 4), a)]:
        need = np.unique(changes[:, cols])
        results = []
        for idx in need:
            t = table[idx, 0]/1e5-WINDOW*60
            if not .1 <= t <= 59.9:
                continue
            d = table[idx, 1]/1e4
            opp = other[np.argmin(abs(table[other, 0]-table[idx, 0]))]
            rival = table[opp, 1]/1e4
            scores = [test_pick(signals, powers, pair, t+dt, d, lag) for dt, lag in
                      ((0., d), (0., rival), (-.04, d), (.04, d))]
            results.append(scores)
            if scores[0]:
                matched.add(idx)
                if not scores[1]:
                    exclusive.add(idx)
        scores = np.array(results, bool).reshape(-1, 4)
        own, rival, early, late = scores.sum(axis=0)
        both = (scores[:, 0] & scores[:, 1]).sum()
        n = len(scores)
        gate = bool(n >= 15 and 5*own >= 4*n and 5*rival <= n and 5*(early+late) <= n)
        checks.append(gate)
        print(label, len(need), n, own, rival, both, own-both, early, late, gate)
    full, unique = [sum(all(i in mask for i in row) for row in changes)
                    for mask in (matched, exclusive)]
    print("five-pick sets own, exclusive, total", full, unique, len(changes))
    print("passes", all(checks) and 2*full >= len(changes))


def run(root, data, audio, tracks):
    fw.source(root/"beat_pace.py")
    bp, days = phase.source(tracks)
    x, starts, ok, _ = fw.load(root/"beat_pace.py", data, DATE)
    assert all(starts[w] == w*fw.MINUTE and ok[w] for w in FILEHASH)
    paths = files(root, audio)
    t = x[:, 0]/1e5-60*154
    cal = np.column_stack((t, x[:, 1]/1e4))
    pair = calibrate(paths[154], cal[(.1 <= t) & (t <= 59.9)])
    if not pair:
        print("unsupported calibration, no audit of minute 155")
        return
    print("reference and other", [(k, float(s)) for k, s in pair], flush=True)
    changes, a, b = targets(bp, days[DATE], x)
    audit(paths[155], pair, x, changes, a, b)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("audio", type=Path)
    p.add_argument("--tracks", type=Path)
    args = p.parse_args()
    run(args.upstream, args.data, args.audio, args.tracks or args.upstream)
