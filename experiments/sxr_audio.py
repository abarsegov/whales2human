"""SXR-03. Native multichannel early snapshots at SAV and WIL."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import bpf_audio as b
from sxp_input import check
from sxq_audio import depth, move, screened
from sxr_input import verified, schedule, roster


def settings(cfg):
    depth(cfg)
    assert b.FS == b.lander.FS == 16000
    assert cfg["station"].endswith(".1-2-3-4.16")
    assert "snr" not in cfg and "loose" not in cfg
    for key, pin in b.PINS.items():
        if key.endswith(".py"):
            check(ROOT/key, pin)
    return dict(cfg, T=np.array(cfg["T"]), up=np.array(cfg["up"]))


def detect(data):
    assert data.shape[1] <= 540*b.FS
    return b.detect(data), (data.shape[1]+b.FS-1)//b.FS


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


def run(cal, audio, cache, folder, part, total):
    b.boundary_test()
    dest = Path(folder)
    dest.mkdir(exist_ok=True)
    assert 0 <= int(part) < int(total)
    _, data = roster(cal)
    done = cuts = 0
    for f in sorted(data)[int(part)::int(total)]:
        _, cfg, _, n = data[f]
        if not any((Path(root)/f).is_file() for root in (audio, cache)):
            continue
        path = verified(data, f, audio, cache)
        fit = settings(cfg)
        times = schedule(n)
        snapshots = sorted(set(times) | {t-120 for t in times})
        for t in snapshots:
            x = b.read_prefix(path, (t-6)*b.FS)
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
        from sxq_verify import bottom
        from sxp_verify import links
        b.boundary_test()
        bottom()
        links()
        _, data = roster(sys.argv[2])
        configs = {cfg["station"]: cfg for _, cfg, _, _ in data.values()}
        assert len(configs) == 3
        for cfg in configs.values():
            settings(cfg)
        print("Native cutoff, station depth, track linkage and three calibration checks passed")
    else:
        run(*sys.argv[1:])
