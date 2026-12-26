"""W3 coordinator check. Convert only the already cut and bandpassed W2 input."""
from fractions import Fraction
from functools import lru_cache
import sys

import numpy as np

UP, DOWN = 441, 160
OUT_HZ, IN_HZ = 44100, 16000
HOP = 768
RADIUS = 64
MID = RADIUS * UP


@lru_cache(maxsize=1)
def kernel():
    u = np.arange(-MID, MID + 1, dtype=np.float64)
    h = np.sinc(u / UP) * np.kaiser(len(u), 8.6)
    h *= UP / h.sum()
    h.flags.writeable = False
    return h


def resample(x, sr=IN_HZ):
    """Ten seconds mono, indexed from the common 16 kHz clock, centered and zero extended."""
    x = np.asarray(x)
    if (sr != IN_HZ or x.shape != (10 * IN_HZ,) or x.dtype.kind not in "fiu"
            or not np.isfinite(x).all()):
        raise ValueError("Expected a finite, real, ten-second 16 kHz mono vector")
    windows = np.lib.stride_tricks.sliding_window_view(
        np.pad(x.astype(np.float64), RADIUS), 2 * RADIUS + 1)
    taps = kernel()
    y = np.empty(10 * OUT_HZ)
    offsets = np.arange(-RADIUS, RADIUS+1) * UP
    # Consecutive outputs in one phase advance exactly DOWN input samples.
    for phase in range(UP):
        first, residue = divmod(phase * DOWN, UP)
        index = MID + residue - offsets
        valid = (index >= 0) & (index < len(taps))
        coeff = np.zeros(len(index))
        coeff[valid] = taps[index[valid]]
        y[phase::UP] = np.einsum("ij,j->i", windows[first::DOWN], coeff)
    if not np.isfinite(y).all():
        raise ValueError("Nonfinite resampled vector")
    return y


def codec_input(x, sr=IN_HZ):
    """RMS normalization is codec-only, once, after conversion and before FP32."""
    y = resample(x, sr)
    if np.ptp(x) == 0:
        raise ValueError("Constant source window")
    y -= y.mean()
    rms = np.sqrt(np.mean(y*y))
    if rms <= 0 or not np.isfinite(rms):
        raise ValueError("Degenerate signal")
    y *= .05 / rms
    y *= min(1., .99 / np.max(np.abs(y)))
    return y.astype(np.float32)


def bins(frames, sample_rate, hop):
    if (frames, sample_rate, hop) != (575, OUT_HZ, HOP):
        raise ValueError("Release metadata or frame count mismatch")
    # 10 * center in [50,90). This excludes the partial right padding.
    tenth = ((2*np.arange(frames) + 1) * hop * 10) // (2*sample_rate)
    return [np.flatnonzero(tenth == i) for i in range(50, 90)]


def smoke():
    x = np.sin((2*np.pi*3500 / IN_HZ)*np.arange(10*IN_HZ))
    y = codec_input(x)
    assert y.dtype == np.float32 and y.shape == (441000,) and np.isfinite(y).all()
    assert abs(y.mean()) < 1e-7 and abs(np.std(y)-.05) < 1e-7
    peak = np.zeros_like(x)
    peak[len(x)//2] = 1.
    assert abs(abs(codec_input(peak)).max()-.99) < 1e-7
    bad = [lambda: codec_input(x,44100), lambda: codec_input(x[:-1]), lambda: codec_input(x[:,None]),
           lambda: codec_input(np.zeros_like(x)), lambda: codec_input(np.ones_like(x)),
           lambda: codec_input(x*np.nan), lambda: bins(575,16000,768),
           lambda: bins(574,44100,768), lambda: bins(575,44100,512)]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("Did not reject invalid input")
    print("source, converted, dtype, RMS, peak cap, rejections", len(x), len(y),
          y.dtype, f"{np.std(y):.8f}", f"{abs(codec_input(peak)).max():.7f}", len(bad))


def fidelity():
    rng = np.random.default_rng(26122644)
    impulses = 1600 + np.arange(DOWN)*961
    assert set(impulses % DOWN) == set(range(DOWN))
    src = np.zeros(10*IN_HZ)
    src[impulses] = 1.
    y = resample(src)
    worst = 0
    for j in impulses:
        exact = int(j)*UP
        center = exact//DOWN
        offset = int(np.argmax(abs(y[center-192:center+193]))) - 192
        worst = max(worst, abs((center+offset)*DOWN-exact))
    print("input phases, max sample offset, max microseconds", len(impulses), worst/DOWN,
          f"{1e6*worst/DOWN/OUT_HZ:.6f}")
    assert 2*worst <= DOWN

    # Independent scalar reference. y[j] is the centered convolution at j*DOWN.
    x = rng.normal(size=10*IN_HZ)
    y = resample(x)
    h = kernel()
    def literal(j):
        center = j*DOWN
        start = max(0, (center-MID+UP-1)//UP)
        end = min(len(x), (center+MID)//UP+1)
        return sum(x[i]*h[center-i*UP+MID] for i in range(start, end))
    positions = [j+base for base in (0, 500*UP, len(y)-UP) for j in range(UP)]
    diff = max(abs(literal(j)-y[j]) for j in positions)
    print("scalar positions and max absolute difference", len(positions), f"{diff:.3e}")
    assert diff <= 1e-10
    a = np.r_[x, rng.normal(size=IN_HZ)]
    b = np.r_[x, 100*rng.normal(size=IN_HZ)]
    def cut(signal):
        return codec_input(signal[:10*IN_HZ])
    np.testing.assert_array_equal(cut(a),cut(b))
    b[10*IN_HZ-1] += 1.
    assert not np.array_equal(cut(a),cut(b))
    print("cut suffix invariant, last retained sample matters")

    print("tone Hz, gain, first image amplitude")
    for f in (2000,4000,7000,7500):
        src = np.sin(2*np.pi*f*np.arange(10*IN_HZ)/IN_HZ)
        v = resample(src)[OUT_HZ:-OUT_HZ]
        spectrum = 2*abs(np.fft.rfft(v))/len(v)
        gain = spectrum[f*8]
        image = spectrum[(IN_HZ-f)*8]
        print(f, f"{gain:.9f}", f"{image:.3e}")
        assert abs(gain-1)<=.001 and image<=.001


def clocks():
    n = OUT_HZ*10
    pad = (-n) % HOP
    frames = (n + pad) // HOP
    selected = bins(frames, OUT_HZ, HOP)
    assert pad == 600 and frames == 575
    def rational(rate):
        centers = [Fraction((2*j+1)*HOP, 2*rate) for j in range(frames)]
        return [[j for j,t in enumerate(centers) if Fraction(i,10) <= t < Fraction(i+1,10)]
                for i in range(50,90)]
    exact = rational(OUT_HZ)
    assert [r.tolist() for r in selected] == exact
    kept = np.concatenate(selected)
    assert len(set(kept)) == len(kept)
    assert all(len(r) in (5,6) for r in exact)
    assert np.all(np.diff(kept)==1)
    wrong = np.array(sum(rational(IN_HZ), []))
    def extent(js):
        first, last = int(js[0]), int(js[-1])
        return first, last, f"{(first+.5)*HOP/OUT_HZ:.6f}", f"{(last+.5)*HOP/OUT_HZ:.6f}"
    print("padding samples, frames, last center s", pad, frames, f"{(frames-.5)*HOP/OUT_HZ:.6f}")
    print("bins with 5 and 6 centers", *(sum(len(g)==k for g in exact) for k in (5,6)))
    print("native count, indices, true times",len(kept),*extent(kept))
    print("wrong clock count, indices, true times",len(wrong),*extent(wrong))
    print("shared frame count",len(set(wrong).intersection(kept)))


if __name__ == "__main__":
    {"smoke": smoke, "fidelity": fidelity, "clocks": clocks}[sys.argv[1]]()
