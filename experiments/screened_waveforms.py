"""Separate ordered waveform similarity from the T-1647 interval check."""
from itertools import permutations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

FS = 60000
SHIFTS = np.arange(-45, 46)
TOL = 1e-10
HERE = Path(__file__).resolve().parent


def pair(parent, data, bank):
    src = runpy.run_path(str(HERE/"return_search.py"))
    trace = runpy.run_path(str(HERE/"return_screen.py"))["observed"]
    fn, book, weights = src["setup"](parent, data, bank)
    path = data/"S04"/"sw143a_Coda_5.flac"
    result, checks, raw = trace(fn, (str(path), False, book, weights["143"]))
    case, = [q for q in result[4] if q["score"] >= 0]
    (_, start, end, closed), = src["intervals"](path.with_suffix(".xls"), [(8, None)])
    assert src["inside"]([case["t0"]], start, end, closed) == 1
    ix = tuple(case["clicks"])
    assert len(ix) == 5 and checks[ix][1] and case["screened"]
    t, lv = raw["t"], raw["lv"]
    y = t[list(ix)]
    earlier = []
    for j in raw["top"]:
        k = list(raw["C"][j])
        x = t[k]
        if (len(k) == 5 and .005 < y[0]-x[0] < 4
                and np.max(np.abs(np.diff(x)-np.diff(y))) < .003
                and np.median(lv[k]) > np.median(lv[list(ix)])):
            earlier.append(x)
    print("PU-01 eligible earlier sequences", len(earlier), flush=True)
    if len(earlier) != 1:
        raise SystemExit("STOP ambiguous earlier sequence")
    loc = np.rint(FS*np.stack((earlier[0], y))).astype(int)
    raw_audio, fs = sf.read(path, always_2d=True, dtype="float32")
    assert fs == FS and raw_audio.shape[1] == 1
    if loc.min() < 150 or loc.max()+150 > len(raw_audio) or np.min(np.diff(np.sort(loc.ravel()))) < 300:
        raise SystemExit("STOP overlap or file edge")
    near = raw_audio[loc[:, :, None]+np.arange(-150, 150), 0]
    print("distinct disjoint peaks 10, near full scale of 3000", int((abs(near) >= .999).sum()), flush=True)
    sos = butter(4, (2000, 24000), fs=FS, btype="band", output="sos")
    filtered = sosfiltfilt(sos, raw_audio[:, 0]).astype("float32")
    return filtered, loc


def normalized(x):
    z = x.astype(float)-x.mean(axis=1, dtype=float, keepdims=True)
    scale = np.linalg.norm(z, axis=1, keepdims=True)
    assert np.min(scale) > 0
    return z/scale


def snippets(x, loc, half):
    return [normalized(x[indices[:, None]+np.arange(-half, half)]) for indices in loc]


def compare(a, b):
    n = a.shape[1]
    direct = np.array([[np.correlate(x, y, mode="full")[n-1+SHIFTS]
                        for y in b] for x in a])
    # At least 2n-1 points of padding avoid wraparound in linear correlation.
    z = 2*n
    u = np.fft.rfft(a, n=z, axis=1)
    v = np.fft.rfft(b, n=z, axis=1)
    freq = np.fft.irfft(u[:, None, :]*v[None, :, :].conj(), n=z, axis=-1)
    assert np.max(np.abs(freq[:, :, SHIFTS % z]-direct)) < 1e-10
    best = np.argmax(abs(direct), axis=2, keepdims=True)
    return np.take_along_axis(direct, best, axis=2)[:, :, 0]


def rank(matrix):
    n = len(matrix)
    orders = np.array(list(permutations(range(n))))
    scores = np.abs(matrix[np.arange(n), orders]).mean(axis=1)
    assert tuple(orders[0]) == tuple(range(n))
    tied = np.count_nonzero(np.abs(scores-scores[0]) <= TOL)
    above = np.count_nonzero(scores > scores[0]+TOL)
    return int(above)+1, int(tied), scores[0], scores[0]-max(scores[1:]), orders[scores.argmax()]


def screen(m):
    place, tied, _, margin, _ = rank(m)
    v = m.diagonal()
    return bool(place == tied == 1 and margin >= .02 and np.median(abs(v)) >= .70
                and (abs(v) >= .60).sum() >= 4 and (np.sign(v) == np.sign(v[0])).all())


def controls(a):
    for sign in (1, -1):
        m = compare(a, sign*a)
        assert np.max(abs(m.diagonal()-sign)) <= TOL
        assert rank(m)[:2] == (1, 1)
    cyclic = compare(a, np.roll(a, 1, axis=0))
    assert np.array_equal(rank(cyclic)[-1], (np.arange(5)+1) % 5)
    rng = np.random.default_rng(143508)
    hits = full = 0
    for _ in range(100):
        spectrum = np.fft.rfft(a, axis=1)
        phase = rng.uniform(-np.pi, np.pi, spectrum[:, 1:-1].shape)
        spectrum[:, 1:-1] *= np.exp(1j*phase)
        noise = np.fft.irfft(spectrum, n=a.shape[1], axis=1)
        assert np.allclose(np.linalg.norm(noise, axis=1), 1.)
        m = compare(a, normalized(a+noise/np.sqrt(10)))
        hits += rank(m)[:2] == (1, 1)
        full += screen(m)
    print("PU-02 exact, inverted, cyclic pass. 10dB unique, full of 100", hits, full)
    return hits >= 95


def show(name, m):
    r, ties, avg, margin, _ = rank(m)
    print(name, "rank ties mean margin median positives pass", r, ties, f"{avg:.6f}",
          f"{margin:+.6f}", f"{np.median(abs(m.diagonal())):.6f}",
          int((m.diagonal() > 0).sum()), screen(m))
    print("signed chronological", *(f"{x:+.6f}" for x in m.diagonal()))


def run():
    x, loc = pair(*map(Path, sys.argv[1:4]))
    a, b = snippets(x, loc, 90)
    control = controls(a)
    m = compare(a, b)
    show("3ms", m)
    print("PU-03 omissions")
    omit = []
    for j in range(5):
        k = np.delete(np.arange(5), j)
        omit.append(rank(m[np.ix_(k, k)])[:2])
    print("rank/ties of 24", *(f"{r}/{ties}" for r, ties in omit))
    longer = compare(*snippets(x, loc, 150))
    show("5ms", longer)
    passed = control and screen(m) and all(q == (1, 1) for q in omit) and screen(longer)
    print("direct vs FFT pass, combined screen", passed)


if __name__ == "__main__":
    run()
