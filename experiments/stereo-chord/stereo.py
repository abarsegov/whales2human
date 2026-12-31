"""FL244. Verify the four close contrasts before using the published slack."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import math
from pathlib import Path
import sys
import wave

import numpy as np

SOURCE = "62b3b2964da730c0529d15c319b76e39841d2985035aacc0e211f309e081831a"
CENTERS = (48386, 51617, 103106, 104455, 155869, 158344, 206869, 212190)
EXPECTED = [(13984, 24038510, 24041908), (70470, 9942361, 10088709),
            (19852, 24700265, 25190570), (12936, 10200158, 10379752),
            (33280, 24082655, 24431086), (4500, 10846110, 11154929),
            (39716, 24183421, 24353525), (3077, 11536083, 11645782)]


def lag(z, center, half):
    u = z[center-half:center+half+1, 0]
    w = z[center-half-15:center+half+16, 1]
    v = np.lib.stride_tricks.sliding_window_view(w, len(u))
    r = (v@u)/np.sqrt((u@u)*np.sum(v*v, axis=1))
    i = int(np.argmax(r))
    assert 0 < i < len(r)-1 and r[i] > .8 and sum(r == r[i]) == 1
    a, b, c = r[i-1:i+2]
    return (i-15+(a-c)/(2*(a+c-2*b)))*1e12/120000


def read(path):
    assert sha256(Path(path).read_bytes()).hexdigest() == SOURCE
    with wave.open(str(path), "rb") as stream:
        assert (stream.getnchannels(), stream.getsampwidth(), stream.getframerate(),
                stream.getnframes()) == (2, 2, 120000, 216695)
        z = np.frombuffer(stream.readframes(216695), "<i2").reshape(-1, 2).astype(float)
    dif = np.diff(z, axis=0, prepend=z[:1])
    power = np.convolve(np.sum(dif*dif, axis=1), np.ones(61), "same")
    n = np.arange(-120, 121)
    kernel = np.hanning(241)*(.5*np.sinc(n/2)-np.sinc(n/15)/15)
    filt = np.stack([np.convolve(m, kernel, "same") for m in z.T], axis=1)
    hull = {}
    for pick, expected in zip(CENTERS, EXPECTED):
        assert power[pick-1] < power[pick] >= power[pick+1]
        a, b = sorted([lag(dif, pick, 60), lag(filt, pick, 120)])
        low, high = math.floor(a)-1, math.ceil(b)+1
        got = int(power[pick]), low, high
        assert got == expected, (pick, got)
        hull[pick] = Q(low, 1000000), Q(high, 1000000)
    return hull


def parameters(frames):
    C, V, W, h = 1400, 10, 15, 240
    B, D = Q(1, 20), Q(1, 1000)
    T = Q(frames, 120000)+Q(8, 1000)
    P = C*B/(C-W)
    G = ((C+V)*T+2*P)/h
    distance = (V*T+D/2)/h
    M = D+B*(Q(591, 1000)*G+distance)
    assert M/(C-W) < B/(C-W)
    return G, distance, 10**6*(M+2*W*B/(C-W))/(C+W)


def verify(path):
    spans = read(path)
    eligible = []
    for i, j in combinations(CENTERS, 2):
        if (j-i-966)*1390 > 120000*550:
            continue
        cap = parameters(j-i)[2]
        contrast = spans[i][0]-spans[j][1]
        eligible.append((i, j, contrast, cap))
    assert len(eligible) == 4
    assert eligible[-1][2] == Q(12537639, 1000000)
    for (_, _, d, bound), target in zip(eligible, [5.817344, 3.870066, 5.035121, 7.979836]):
        assert abs(float(bound)-target) < 1e-6 and d > bound+4
    return eligible


if __name__ == "__main__":
    pairs = verify(sys.argv[1])
    print("8 stereo intervals match, 24 of 28 pairs excluded on time")
    for i, j, d, cap in pairs:
        print(i, j, "contrast cap margin_at_2.5_us", *(f"{float(x):.7f}" for x in (d, cap, d-5-cap)))
