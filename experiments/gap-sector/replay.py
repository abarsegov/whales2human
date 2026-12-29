"""Independent 4-channel replay for the pinned #4683 probes. Python 3.12."""
import sys
import csv
import hashlib
import io
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile

REV = "3bcacc3479e4e21beee8538427e4ddcfea54d2d9"
ROOT = Path(__file__).resolve().parents[2]
FS = 16000
SOS = butter(4, [2000, 7600], fs=FS, btype="bandpass", output="sos")
# AMAR705 order in the #4683 plan. Channel three is the reference.
XYZ = np.array([[0., 0., .504], [.487, 0., 0.], [0., 0., 0.], [0., .488, 0.]])
LEFT, RIGHT = np.triu_indices(4, 1)
M = (XYZ[LEFT] - XYZ[RIGHT]) * (FS / 1500.)
FREQ = np.fft.rfftfreq(256, 1/FS)
BAND = (FREQ >= 2000) & (FREQ <= 7600)


def read(name):
    return subprocess.check_output(
        ["git", "show", REV + ":experiments/gap-sound/" + name], cwd=ROOT
    ).decode()


def rows(name):
    return list(csv.DictReader(io.StringIO(read(name + ".csv"))))


def axis(c):
    inc, az, b, h = np.radians([1.7, 125., float(c["bearing"]), float(c["height"])])
    up = np.array([np.sin(inc)*np.cos(az), np.sin(inc)*np.sin(az), np.cos(inc)])
    east = np.array([0., up[2], -up[1]])
    east /= np.linalg.norm(east)
    # cos(b-90) = sin(b), sin(b-90) = -cos(b)
    horizontal = np.sin(b)*east - np.cos(b)*np.cross(up, east)
    return horizontal*np.cos(h) + up*np.sin(h)


def filtered(path, needed):
    """Filter continuously from sample 0. Only keep selected 1 s blocks in memory."""
    with soundfile.SoundFile(path) as f:
        if (f.format, f.samplerate, f.channels) != ("FLAC", FS, 4):
            raise ValueError(path.name)
        if not needed:
            return {}
        want = {t // FS + k for t in needed for k in (-1, 0, 1)}
        assert min(want) >= 0 and (1 + max(want)) * FS <= len(f)
        z = np.zeros((SOS.shape[0], 2, 4))
        sections = {}
        for start in range(0, max(want) + 1, 12):
            a = f.read(FS * 12, dtype="int32").astype(np.float64) * 2.**-31
            y, z = sosfilt(SOS, a, axis=0, zi=z)
            for t in range(start, start + 12):
                if t in want:
                    s = slice(FS*(t-start), FS*(t-start+1))
                    sections[t] = a[s].copy(), y[s].copy()
        return sections


def input_files(folders):
    pins = {name: digest for digest, name in (x.split() for x in read("audio.sha256").splitlines())}
    metadata = {r["case"]: r for r in rows("cases")}
    probes = rows("probes")
    scores = {(int(r["prediction"]), r["method"]): r for r in rows("scores")}
    angles = {int(r["prediction"]): r for r in rows("angles")}
    assert len(pins) == 35 and len(metadata) == 40 and len(probes) == len(angles) == 372
    assert set(pins) == {"AMAR705." + c["file705"] + ".flac" for c in metadata.values()}
    groups = defaultdict(list)
    for i, p in enumerate(probes, 1):
        c = metadata[p["case"]]
        assert angles[i]["case"] == p["case"] and angles[i]["kind"] == p["kind"]
        assert p["listed"] == angles[i]["listed"]
        for method, offset in (("transfer", 0), ("early", -1920), ("late", 1920)):
            centre = int(p["sample"]) + offset
            expected = scores[i, method]
            assert centre == int(expected["centre"])
            groups["AMAR705." + c["file705"] + ".flac"].append(
                (centre, i, method, p, c, expected, angles[i]))
    for name, digest in sorted(pins.items()):
        source = next((Path(folder)/name for folder in folders if (Path(folder)/name).is_file()), None)
        if source is None:
            raise FileNotFoundError(name)
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError("bad SHA256: " + name)
        group = groups[name]
        yield name, group, filtered(source, [t[0] for t in group])


def detect(y, raw, ref, at, g):
    """Reconstruct energies in all 481 candidate windows."""
    delay = (XYZ @ g) * (-FS / 1500.)
    delay -= delay.mean()
    ix = np.arange(at-252, at+260)[:, None]
    low = np.floor(delay).astype(int)
    alpha = delay-low
    a = y[ix + low, np.arange(4)]
    b = y[ix + low + 1, np.arange(4)]
    steer = a * (1-alpha) + b * alpha
    power = (steer[:, :3].sum(1)**2)/3
    j = int(np.argmax(np.convolve(power[8:496], np.ones(8)/8, mode="valid")))
    centre = at + j - 240
    ratio = np.mean(power[8+j:16+j])/ref if ref else 0.
    clips = np.abs(raw[centre-32:centre+32]).max() >= .999
    v = steer[j:j+32].T
    norm = np.linalg.norm(v, axis=1)
    if min(norm) <= 0:
        raise ValueError("silent channel")
    u = v/norm[:, None]
    tri = u[:3] @ u[:3].T
    weakest = min(tri[0, 1], tri[0, 2], tri[1, 2])
    total = v[:3].sum(0)
    fourth = float(u[3] @ total / np.linalg.norm(total))
    tests = [ratio >= 4., weakest >= .35, fourth >= .50, not clips]
    return centre, ratio, weakest, fourth, int(clips), int(np.cumprod(tests).sum())


def fit(y, centre, g):
    """Independent interpolation by a 16x padded inverse transform."""
    wave = y[centre-24:centre+72].T * np.hanning(96)
    spec = np.fft.rfft(wave, n=256, axis=1)
    cross = np.conj(spec[LEFT]) * spec[RIGHT]
    # Split the real Nyquist term into a conjugate pair before zero padding.
    cross[:, -1] /= 2
    corr = np.fft.irfft(cross, n=4096, axis=1) * 16
    coarse = corr[:, 16*np.arange(-9, 10)].argmax(1) - 9
    ids = np.arange(6)
    offsets = np.arange(-16, 17)
    near = corr[ids[:, None], coarse[:, None]*16 + offsets]
    k = near.argmax(1)
    h = np.clip(k, 1, 31)
    l, m, r = (near[ids, h+shift] for shift in (-1, 0, 1))
    den = l + r - 2*m
    step = np.divide((l-r)/2, den, out=np.zeros_like(den), where=den!=0)
    tau = coarse + (offsets[h] + np.clip(step, -.5, .5))/16
    size = np.linalg.norm(wave, axis=1)
    coh = np.min(near[ids, k] / (size[LEFT]*size[RIGHT]))
    direction = np.linalg.lstsq(M, tau, rcond=None)[0]
    norm = np.linalg.norm(direction)
    rms = np.linalg.norm(tau-M@direction) / np.sqrt(6)
    dot = np.dot(g, direction) / norm if norm else -1.
    angle = np.degrees(np.arccos(np.clip(dot, -1., 1.)))
    weights = (np.abs(spec[:, BAND])**2).sum(0)
    khz = np.average(FREQ[BAND], weights=weights)/1000
    tests = [rms < .5, coh > .4, .88 < norm < 1.12, khz < 4.6,
             dot > np.cos(np.radians(3)) + 1e-9]
    return np.array([rms, coh, norm, khz, angle]), int(np.cumprod(tests).sum())


def replay(folders, consume=None):
    methods = {"transfer": 0, "early": 0, "late": 0}
    worst = np.zeros(5)
    files = abstain = 0
    decisions = defaultdict(lambda: [0, 0, 0])
    for name, queries, blocks in input_files(folders):
        files += 1
        abstain += int(not queries)
        for centre, i, method, p, c, expected, checked in queries:
            sec, pos = divmod(centre, FS)
            raw, y = [np.vstack([blocks[t][j] for t in (sec-1, sec, sec+1)]) for j in (0, 1)]
            ref = np.median(np.mean(blocks[sec][1][:,:3].reshape(-1,8,3)**2, axis=(1,2)))
            g = axis(c)
            at = FS + pos
            peak, ratio, pair, fourth, clip, level = detect(y, raw, ref, at, g)
            absolute = centre + peak - at
            if (absolute, clip, level) != tuple(int(expected[k]) for k in ("peak", "clipped", "stage")):
                raise AssertionError((i, method, absolute, level, expected["peak"], expected["stage"]))
            np.testing.assert_allclose([ratio, pair, fourth],
                [float(expected[k]) for k in ("ratio", "weakest_pair", "fourth")], atol=1e-6, rtol=1e-9)
            hit = level == 4
            methods[method] += 1
            if method == "transfer":
                metrics, stage = fit(y, peak, g)
                truth = np.array([float(checked[k]) for k in ("rms","min_corr","norm","khz","angle")])
                worst = np.maximum(worst, abs(metrics-truth))
                if (absolute, int(hit), stage) != tuple(int(checked[k]) for k in ("peak","hit","stage")):
                    raise AssertionError((i, absolute, stage))
                assert np.all(worst <= 1e-5), (i, worst)
                tally = decisions[p["kind"]]
                tally[0] += 1
                tally[1] += int(hit)
                tally[2] += int(hit and stage == 5)
            if consume is not None and (method == "transfer" or p["kind"] == "gap"):
                consume(i, p, c, method, hit, absolute, at, peak, g, y, checked)
    assert files == 35 and all(n == 372 for n in methods.values())
    assert decisions == {"visible": [307,297,285], "gap": [65,56,4]}
    print("Verified FLAC files", files, "without probes", abstain)
    print("Matched centres, peaks and detection stages", sum(methods.values()))
    print("Matched direction stages", methods["transfer"])
    print("Maximum absolute discrepancy (RMS, correlation, norm, kHz, angle)",
          " ".join(f"{v:.2g}" for v in worst))
    for group in ("visible","gap"):
        print(group, "probes, hits, hits passing direction", *decisions[group])


if __name__ == "__main__":
    replay(sys.argv[1:])
