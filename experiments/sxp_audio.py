"""SXP-02. Read and screen 8 kHz prefixes without samples beyond the boundary."""
from hashlib import sha256
import io
from pathlib import Path
import sys
from types import FunctionType

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sxp_input import channels, length, roster, check
import bpf_audio as b

RATE = 8000
TIMES = (240, 300, 360)


def settings(cfg):
    assert cfg["station"].startswith("ble/") and b.lander.DEPTH["ble"] == 868.
    assert b.FS == b.lander.FS == 2*RATE
    assert all(cfg[k] == v for k, v in b.lander.LOW_TRACK.items())
    for key, pin in b.PINS.items():
        if key.endswith(".py"):
            check(ROOT/key, pin)
    return dict(cfg, T=np.array(cfg["T"]), up=np.array(cfg["up"]))


def schedule(n):
    return [t for t in TIMES if n >= RATE*(t+120)]


def read(paths, end):
    pieces = []
    for path in paths:
        with sf.SoundFile(path) as stream:
            assert stream.samplerate == RATE and stream.channels == 1 and stream.format == "FLAC"
            assert len(stream) >= end
            pieces.append(stream.read(end, dtype="float32"))
            assert stream.tell() == end
    native = np.stack(pieces)
    assert native.shape == (4, end)
    return resample_poly(native, 2, 1, axis=1).astype("float32")


def fixture():
    def render(data):
        paths = []
        for values in data:
            path = io.BytesIO()
            sf.write(path, values, RATE, format="FLAC", subtype="PCM_16")
            path.seek(0)
            paths.append(path)
        return read(paths, RATE)
    x = np.zeros((4, 2*RATE), dtype="float32")
    x[:, 300] = np.array([1, 2, 3, 4])/8
    base = render(x)
    assert np.array_equal(base, resample_poly(x[:, :RATE], 2, 1, axis=1).astype("float32"))
    x[:, RATE:] = .25
    assert np.array_equal(base, render(x))
    x[3, RATE-1] = .5
    z = render(x)
    assert np.array_equal(z[:3], base[:3]) and not np.array_equal(z[3], base[3])
    assert schedule(360*RATE-1) == [] and schedule(360*RATE) == [240]
    assert schedule(480*RATE-1) == [240, 300] and schedule(480*RATE) == list(TIMES)


def detect(data):
    how = b.lander.LOW_KHZ
    silent, noise = b.lander.quiet(data, how["sos"])
    if silent:
        return np.empty((0, 10), dtype="f4"), len(noise)
    d, noise = b.lander.detect(data, **how)
    return b.lander.usable(d).astype("f4"), len(noise)


def screened(d, seconds, fit):
    if not 100 <= len(d) <= 75*max(seconds, 540):
        return []
    fn = b.lander.whales
    ordered = FunctionType(fn.__code__, dict(fn.__globals__, np=b.Priority(1)),
                           fn.__name__, fn.__defaults__, fn.__closure__)
    tracks, _ = ordered(d, fit, 868.)
    return [x for x in tracks if b.neighbours.sperm(x)]


def extract(data, t, fit):
    end = (t-6)*b.FS
    assert data.shape == (4, end)
    d, seconds = detect(data)
    assert np.all((d[:, 0] >= 0) & (d[:, 0] < t-6))
    tracks = screened(d, seconds, fit)
    graph = [[i, j] for i, x in enumerate(tracks) for j in range(i) if b.apart(x, tracks[j])]
    z = [b.move(x, t) for x in tracks]
    assert all(row["ids"][-1] < end for row in z)
    return dict(frames=end, clicks=len(d), digest=sha256(d.tobytes()).hexdigest(),
                tracks=z, graph=graph)


def run(cal, audio, folder, part, total):
    fixture()
    dest = Path(folder)
    dest.mkdir(exist_ok=True)
    assert 0 <= int(part) < int(total)
    _, data = roster(cal)
    done = cuts = 0
    for f in sorted(data)[int(part)::int(total)]:
        site, cfg, items = data[f]
        if not all((Path(audio)/Path(x[0]).name).is_file() for x in items):
            continue
        paths = channels(audio, data, f)
        n = length(paths)
        fit = settings(cfg)
        times = schedule(n)
        snapshots = sorted(set(times) | {t-120 for t in times})
        for t in snapshots:
            x = read(paths, (t-6)*RATE)
            b.save(dest/f"{f}.{t}.json", extract(x, t, fit))
            del x
        b.save(dest/f"{f}.json", dict(native=n, times=times))
        done += 1
        cuts += len(snapshots)
    print("Files and snapshots", done, cuts, "partition", part)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1] == "fixture":
        fixture()
        print("Native cutoff, channel order and scheduling fixtures passed")
    else:
        run(*sys.argv[1:])
