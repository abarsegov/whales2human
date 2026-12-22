"""61d290cd. python -I hawaii_repeat.py UPSTREAM DATA AUDIO [--tracks UPSTREAM]"""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_sensors as hs

TIED = {759228, 818510, 1498090, 1563456, 1628076, 1686026}  # ticks within target file
MS = hs.MS


def original_match(wave, y, p, radius):
    # Same interpolated peak as array_codas.match, with centers in samples.
    view = y[p-radius-40:p+radius+40]
    ss = np.r_[0., np.cumsum(view.astype(float)**2)]
    r = np.correlate(view, wave, mode="valid")/np.sqrt((ss[80:]-ss[:-80])*float(wave@wave)+1e-9)
    i = int(r.argmax())
    peak = float(i)
    if 0 < i < len(r)-1:
        second = r[i+1]+r[i-1]-2*r[i]
        if second < 0:
            peak += .5*(r[i-1]-r[i+1])/second
    return p+(peak-radius), float(r[i])


def lag_curve(y, i):
    snippets = np.lib.stride_tricks.sliding_window_view(y[i-40:i+40+300].astype(float), 80)
    u, v = snippets[0], snippets[80:]
    return (v@u)/np.sqrt((u@u)*np.sum(v*v, axis=1)+1e-9)


def local(zero, one, p):
    j, r1 = original_match(zero[p-40:p+40], one, p, 38)
    corr = np.stack([lag_curve(zero, p), lag_curve(one, round(j))])
    best = int(np.argmax(corr.mean(axis=0)))
    return best+80, corr[:, best], j-p, r1


def original(y, p, shift, r1, d, q):
    guess = round(44.79*shift)
    peak, r3 = original_match(y[0][p-40:p+40], y[3], p+guess, MS)
    err = abs((peak-p)/MS-d)
    center = abs(q-guess/MS)
    ok = (r1 >= .60 and r3 >= .50 and err <= .05)
    return ok, err, center <= 1, center <= 1.2, center-1.2


def gap25(y, power, t, d, q):
    p = round(t*hs.FS+.0455*d*MS)
    i = p-30+int(np.argmax(power[2][p-30:p+31]))
    wave = y[2][i-40:i+40].astype(float)
    picked = [hs.correlation(wave, y[5], i+(1.045-.0455)*z*MS, 10)[1] for z in (d, q)]
    passed = [hs.test_pick(y, power, [(2, .0455), (5, 1.045)], t, d, z) for z in (d, q)]
    return picked[1]-picked[0], all(passed)


def run(root, data, audio, tracks):
    hs.fw.source(root/"beat_pace.py")
    bp, days = hs.phase.source(tracks)
    x, starts, ok, _ = hs.fw.load(root/"beat_pace.py", data, hs.DATE)
    paths = hs.files(root, audio)
    changes, a, b = hs.targets(bp, days[hs.DATE], x)
    y = hs.audio_at(paths[155], [0, 1, 2, 3, 5])
    power = {k: uniform_filter1d(y[k].astype(float)**2, 25) for k in (2, 5)}
    groups = {"B-tied": [], "B-other": [], "A": []}
    print("tie seconds local-ms r0 r1 remote-ms hit gate-replayed direction-error-ms clearance-ms")
    for cols, other, is_b in [((2, 3, 4), a, True), ((0, 1), b, False)]:
        for idx in np.unique(changes[:, cols]):
            ticks = int(x[idx, 0])-155*hs.fw.MINUTE
            assert ticks % 2 == 0
            p = ticks//2
            lag, r, shift, r1 = local(y[0], y[1], p)
            # Neither long delay is used until the local lag has been frozen.
            d = x[idx, 1]/1e4
            rival = other[np.argmin(abs(x[other, 0]-x[idx, 0]))]
            q = x[rival, 1]/1e4
            remote, tied = gap25(y, power, x[idx, 0]/1e5-155*60, d, q)
            assert tied == (ticks in TIED)
            replay, err, inside, overlap, clear = original(y, p, shift, r1, d, q)
            passes = r.min() >= .5
            hits = [passes and abs(lag-remote-delta) <= 10 for delta in (0, -40, 40)]
            if tied:
                print(ticks/1e5, lag/MS, *np.round(r, 4), remote/MS, int(hits[0]),
                      int(replay), round(err, 6), round(clear, 4))
            label = "A" if not is_b else "B-tied" if tied else "B-other"
            groups[label].append([lag/MS, passes, *hits, replay, err, inside, overlap, clear])
    assert [len(g) for g in groups.values()] == [6, 15, 18]
    print("group n local-ms(min,median,max) local-pass hits control-minus/plus replay max-error centers overlaps min-clearance")
    for label, values in groups.items():
        z = np.array(values)
        n = z.sum(0).astype(int)
        print(label, len(z), *np.round(np.percentile(z[:, 0], [0, 50, 100]), 4), *n[1:6],
              round(max(z[:, 6]), 6), *n[7:9], round(min(z[:, 9]), 4))
        if label == "B-tied":
            print("local repeat supported", bool(n[2] >= 5 and max(n[3:5]) <= 1),
                  "all ties reproducible", bool(n[5] == len(z)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("data", type=Path)
    p.add_argument("audio", type=Path)
    p.add_argument("--tracks", type=Path)
    args = p.parse_args()
    run(args.upstream, args.data, args.audio, args.tracks or args.upstream)
