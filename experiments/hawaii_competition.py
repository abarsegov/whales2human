"""bd71e923. python -I hawaii_competition.py UPSTREAM DATA AUDIO [--tracks UPSTREAM]"""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_sensors as hs

S = {2: .0455, 4: 1.023, 5: 1.045}


def compare(signals, power, t, d, q):
    p = round(t*hs.FS+S[2]*d*hs.MS)
    i = p-30+int(np.argmax(power[2][p-30:p+31]))
    wave = signals[2][i-40:i+40].astype(float)
    correlations, gates, clearance = [], [], []
    for k in (5, 4):
        pair = [(2, S[2]), (k, S[k])]
        lag = np.array([d, q, 2*d-q])
        pred = i+(S[k]-S[2])*hs.MS*lag
        correlations.append([hs.correlation(wave, signals[k], loc, 10)[0] for loc in pred])
        gates.append([hs.test_pick(signals, power, pair, t, d, z) for z in lag])
        clearance.extend((abs(np.rint(pred[1:])-round(pred[0]))-20)/hs.MS)
    return np.array(correlations), np.array(gates), min(clearance), i


def contributions(bp, trains, changes, b):
    A, B = (next(tr for tr in trains if tr.name == k) for k in [333, 328])
    k, e, unit = next((k, e, u) for w, k, e, u in B.windows if w == hs.WINDOW)
    at = np.flatnonzero(np.isin(b[k], changes[:, 3]))
    k, e = k[at], e[at]
    np.testing.assert_array_equal(b[k], changes[:, 3])
    angle = A.phase(B.t[k])
    X = np.column_stack((np.cos(angle), np.sin(angle)))
    X -= np.mean(X, axis=0)
    lag = abs(k[:, None]-k)
    mem = bp.memory(trains)
    baseline = np.where(lag <= 6, mem[np.minimum(lag, 6)], 0.)
    matrix = (X@X.T)*(np.outer(e, e)-baseline)/unit**2
    original = next(term for term in bp.beat_terms(A, B, mem, 0) if term[-1] == hs.WINDOW)
    np.testing.assert_allclose(matrix.sum(), original[0]-original[1], rtol=1e-12)
    return matrix.sum(1)


def audit(path, table, changes, a, b, weights):
    signals = hs.audio_at(path, [2, 4, 5])
    power = {k: uniform_filter1d(v.astype(float)**2, 25) for k, v in signals.items()}
    accepted, clean, better, both_controls = set(), set(), set(), set()
    gaps, arrivals = [], []
    for tr, cols, other in [(333, (0, 1), b), (328, (2, 3, 4), a)]:
        marks = np.unique(changes[:, cols])
        records = []
        for index in marks:
            t = table[index, 0]/1e5-hs.WINDOW*60
            assert .1 <= t <= 59.9
            d = table[index, 1]/1e4
            opp = other[np.argmin(abs(table[other, 0]-table[index, 0]))]
            q = table[opp, 1]/1e4
            r, g, gap, i = compare(signals, power, t, d, q)
            records.append((t, d, q, index, r, g))
            gaps.append(gap)
            arrivals.append(i)
        rr = np.stack([z[4] for z in records])
        gg = np.stack([z[5] for z in records])
        print("track", tr, "n", len(marks), "columns own/rival/reflected")
        for j, receiver in enumerate((5, 4)):
            print("receiver", receiver, "pass", *gg[:, j].sum(0), "median r", *np.round(np.median(rr[:, j], axis=0), 4))
        np.testing.assert_array_equal(gg[:, 0, :2].sum(0), (18, 0) if tr == 333 else (20, 6))
        own = gg[:, :, 0].all(1) & ((rr[:, :, 0]-rr[:, :, 1]) >= .10).all(1)
        rival = gg[:, :, 1].all(1) & ((rr[:, :, 1]-rr[:, :, 0]) >= .10).all(1)
        strong = own & ((rr[:, :, 0]-rr[:, :, 2]) >= .10).all(1)
        print("own/rival/unresolved, own also above reflection", own.sum(), rival.sum(), (~(own|rival)).sum(), strong.sum())
        ambiguity = gg[:, 0, 0] & gg[:, 0, 1]
        if tr == 328:
            assert ambiguity.sum() == 6
            print("ambiguous seconds d q r5(own/rival/mirror) r4(own/rival/mirror) decision")
        for j, (t, d, q, idx, r, g) in enumerate(records):
            if g[0, 0]:
                accepted.add(idx)
                if not g[0, 1]:
                    clean.add(idx)
            if own[j]:
                better.add(idx)
            if strong[j]:
                both_controls.add(idx)
            if ambiguity[j]:
                decision = "own" if own[j] else "rival" if rival[j] else "unclear"
                print(round(t, 5), d, q, *np.round(r.ravel(), 4), decision)
        if tr == 328:
            n, m = own[ambiguity].sum(), rival[ambiguity].sum()
            print("six ties own, rival, unresolved", n, m, 6-n-m)
            print("decision", "own stronger" if n >= 5 and m == 0 else "direction concern" if m >= 2 else "unresolved")
    print("minimum gap between own and alternative search intervals (ms)", min(gaps))
    print("minimum separation of distinct reference picks (ms)", np.diff(sorted(arrivals)).min()/hs.MS)
    def all_five(mask):
        return np.array([all(i in mask for i in row) for row in changes])
    done, exclusive = all_five(accepted), all_five(clean)
    assert len(changes) == 15 and done.sum() == 12 and exclusive.sum() == 6
    print("category n numerator share")
    for name, subset in [("exclusive", exclusive), ("complete-ambiguous", done & ~exclusive),
                         ("incomplete", ~done), ("both-receivers", all_five(better)),
                         ("also-reflection", all_five(both_controls))]:
        print(name, subset.sum(), round(weights[subset].sum(), 7), round(weights[subset].sum()/weights.sum(), 6))


def run(root, data, audio, tracks):
    hs.fw.source(root/"beat_pace.py")
    bp, days = hs.phase.source(tracks)
    x, starts, valid, _ = hs.fw.load(root/"beat_pace.py", data, hs.DATE)
    paths = hs.files(root, audio)
    trains = days[hs.DATE]
    changes, a, b = hs.targets(bp, trains, x)
    weights = contributions(bp, trains, changes, b)
    audit(paths[155], x, changes, a, b, weights)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("audio", type=Path)
    p.add_argument("--tracks", type=Path)
    args = p.parse_args()
    run(args.upstream, args.data, args.audio, args.tracks or args.upstream)
