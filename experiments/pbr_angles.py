"""PBR-01. Compute historical bearings only from verified BPF audio prefixes."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import bpf_audio as audio
import heading


def bearings(data, t, fit, expected):
    # Capture the actual track objects in the exact BPF run, before summary.
    original = audio.trains
    kept = []

    def collect(d, cal):
        tracks = original(d, cal)
        kept.extend(x for x in tracks if audio.neighbours.sperm(x))
        return tracks

    try:
        audio.trains = collect
        fresh = audio.extract(data, t, fit)
    finally:
        audio.trains = original
    assert fresh == expected and len(kept) == len(fresh["tracks"])
    result = []
    for x, record in zip(kept, fresh["tracks"]):
        assert record["ids"] == audio.indices(x)
        assert np.max(x["t"]) < t-6
        v = heading.sideways(x, 868., t-6)
        assert len(v) == (t-6)//30
        result.append([[k, f"{row[2]:.5f}"] for k, row in enumerate(v) if np.isfinite(row[2])])
    return result


def extract(cal, folder, dest, part, count, *roots):
    assert 0 <= int(part) < int(count)
    info = audio.manifest()
    fit = audio.settings(cal)
    dest = Path(dest)
    dest.mkdir(exist_ok=True)
    n = 0
    for f in sorted(info)[int(part)::int(count)]:
        path, = [Path(r)/f for r in roots if (Path(r)/f).is_file()]
        assert path.stat().st_size == int(info[f]["bytes"])
        assert sha256(path.read_bytes()).hexdigest() == info[f]["sha256"]
        for t in audio.GRID[2:]:
            data = audio.read_prefix(path, (t-6)*audio.FS)
            val = bearings(data, t, fit, audio.load(folder, f, t))
            audio.save(dest/f"{f}.{t}.json", val)
            n += 1
            del data
    print("Verified BPF decision snapshots", n, "partition", part)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    extract(*sys.argv[1:])
