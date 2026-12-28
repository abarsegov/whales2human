"""SXQ-03. Read and screen 8 kHz prefixes without samples beyond the boundary."""
from hashlib import sha256
from pathlib import Path
import sys
from types import FunctionType

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sxq_input import channels, length, roster, check
import bpf_audio as b

from sxp_audio import RATE, schedule, read, fixture, detect


def settings(cfg):
    depth(cfg)
    assert b.FS == b.lander.FS == 2*RATE
    assert all(cfg[k] == v for k, v in b.lander.LOW_TRACK.items())
    for key, pin in b.PINS.items():
        if key.endswith(".py"):
            check(ROOT/key, pin)
    return dict(cfg, T=np.array(cfg["T"]), up=np.array(cfg["up"]))


def depth(fit):
    site = fit["station"].split("/")[0]
    assert b.lander.DEPTH[site] == {"sav": 790., "wil": 460.}[site]
    return b.lander.DEPTH[site]


def move(x, t, bottom):
    fn = b.checks.range_before(x, t, True)
    record = {"ids": b.indices(x)}
    if fn is None:
        return record
    val = b.checks.move(x, bottom, t-66, t-6, fn)
    if not np.isfinite(val[0]):
        return record
    record.update(v=float(val[0]), depth=float(val[1]), distance=float(fn(float(t))))
    before = b.checks.move(x, bottom, t-126, t-66, fn)
    if np.isfinite(before[0]):
        record["previous"] = float(before[0])
    return record


def screened(d, seconds, fit):
    if not 100 <= len(d) <= 75*max(seconds, 540):
        return []
    fn = b.lander.whales
    ordered = FunctionType(fn.__code__, dict(fn.__globals__, np=b.Priority(1)),
                           fn.__name__, fn.__defaults__, fn.__closure__)
    tracks, _ = ordered(d, fit, depth(fit))
    return [x for x in tracks if b.neighbours.sperm(x)]


def extract(data, t, fit):
    end = (t-6)*b.FS
    assert data.shape == (4, end)
    d, seconds = detect(data)
    assert np.all((d[:, 0] >= 0) & (d[:, 0] < t-6))
    tracks = screened(d, seconds, fit)
    graph = [[i, j] for i, x in enumerate(tracks) for j in range(i) if b.apart(x, tracks[j])]
    z = [move(x, t, depth(fit)) for x in tracks]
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
