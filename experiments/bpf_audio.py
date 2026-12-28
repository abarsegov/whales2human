"""BPF-01. The prediction extractor never receives a track from a longer recording."""
from collections import Counter
import csv
from hashlib import sha1, sha256
import io
import json
from pathlib import Path
import sys
from types import FunctionType

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
DATA = ROOT/"adeon"
sys.path[:0] = [str(ROOT), str(DATA)]
import lander
import neighbours
import depth_checks as checks
from echo_ties import Priority
from depth_sound import PINS

FS = 16000
GRID = (120, 180, 240, 300, 360)
LOCK = "a89bca1fdadfdd5b02ebf77feac265e36b5bf357"


def pinned(path, pin):
    raw = path.read_bytes()
    assert sha1(b"blob %d\0" % len(raw)+raw).hexdigest() == pin, path.name
    return raw


def settings(path):
    for key, pin in PINS.items():
        # No full-file track tables, movement outcomes or pair lists here.
        if key.endswith(".py"):
            pinned(ROOT/key, pin)
    c = json.loads(pinned(Path(path), LOCK))["bleAMAR705"]
    assert c["station"] == "ble/adeon_ble_amar705.1-2-3-4.16"
    assert lander.DEPTH["ble"] == 868 and lander.FS == FS
    return dict(c, T=np.array(c["T"]), up=np.array(c["up"]))


def roster():
    with (ROOT/"dia-gate.csv").open(newline="") as fp:
        names = [r[0] for r in csv.reader(fp) if r[0].startswith("AMAR705.")]
    assert len(set(names)) == len(names) == 51
    return sorted(names)


def manifest():
    raw = pinned(DATA/"test-files.csv", PINS["adeon/test-files.csv"])
    records = {Path(r["file"]).name: r for r in csv.DictReader(io.StringIO(raw.decode()))}
    return {name: records[name] for name in roster()}


def save(path, obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    assert not path.exists()
    with path.open("xb") as fp:
        fp.write(raw)


def read_prefix(source, end):
    # Full source hash is checked separately and is never an input to the model.
    with sf.SoundFile(source) as f:
        assert f.format == "FLAC" and f.channels == 4 and f.samplerate == FS
        samples = f.read(frames=end, dtype="float32").T
        assert f.tell() == end and samples.shape == (4, end)
    return samples


def boundary_test():
    n = FS
    def read(s):
        buf = io.BytesIO()
        sf.write(buf, s, FS, format="FLAC", subtype="PCM_16")
        buf.seek(0)
        return read_prefix(buf, n)
    x = np.zeros((2*n, 4), dtype="float32")
    y = read(x)
    x[n:] = .25
    assert np.array_equal(y, read(x))
    x[n-1, -1] = .5
    assert not np.array_equal(y, read(x))


def detect(data):
    # Same quiet screen, feature extraction and float32 handoff as scan.detect.
    silent, noise = lander.quiet(data)
    if silent:
        return np.empty((0, 10), dtype="f4")
    clicks, noise = lander.detect(data)
    return lander.usable(clicks).astype("f4")


def trains(d, fit):
    if len(d) < 100 or len(d) > 75*540:
        return []
    fn = lander.whales
    priority = Priority(1)
    explicit = FunctionType(fn.__code__, dict(fn.__globals__, np=priority),
                            fn.__name__, fn.__defaults__, fn.__closure__)
    return explicit(d, fit, 868.)[0]


def apart(x, y):
    return (neighbours.separation(x, y) >= 5 and
            max(neighbours.copy_share(x["t"], y["t"]), neighbours.copy_share(y["t"], x["t"])) < .25)


def indices(x):
    ids = np.rint(x["t"].astype(float)*FS).astype(int)
    assert np.all(np.diff(ids) > 0)
    return ids.tolist()


def move(x, t):
    fn = checks.range_before(x, t, True)
    record = {"ids": indices(x)}
    if fn is None:
        return record
    val = checks.move(x, 868., t-66, t-6, fn)
    if not np.isfinite(val[0]):
        return record
    record.update(v=float(val[0]), depth=float(val[1]), distance=float(fn(float(t))))
    before = checks.move(x, 868., t-126, t-66, fn)
    if np.isfinite(before[0]):
        record["previous"] = float(before[0])
    return record


def extract(data, t, fit):
    end = (t-6)*FS
    assert data.shape == (4, end)
    d = detect(data)
    assert np.all((d[:, 0] >= 0) & (d[:, 0] < t-6))
    tracks = [x for x in trains(d, fit) if neighbours.sperm(x)]
    graph = [[i, j] for i, x in enumerate(tracks) for j in range(i) if apart(x, tracks[j])]
    features = [move(x, t) for x in tracks]
    assert all(z["ids"][-1] < end for z in features)
    return dict(frames=end, clicks=len(d), digest=sha256(d.tobytes()).hexdigest(),
                tracks=features, graph=graph)


def run(cal, dest, part, total, *roots):
    dest = Path(dest)
    dest.mkdir(exist_ok=True)
    boundary_test()
    fit = settings(cal)
    files = manifest()
    assert 0 <= int(part) < int(total)
    names = sorted(files)[int(part)::int(total)]
    for name in names:
        path, = [Path(root)/name for root in roots if (Path(root)/name).is_file()]
        row = files[name]
        assert row["file"] == fit["station"]+"/audio/"+name
        assert path.stat().st_size == int(row["bytes"])
        assert sha256(path.read_bytes()).hexdigest() == row["sha256"]
        for t in GRID:
            data = read_prefix(path, (t-6)*FS)
            save(dest/f"{name}.{t}.json", extract(data, t, fit))
            del data
    print("Verified", len(names), "files,", 5*len(names), "raw cutoffs, partition", part)


def load(folder, name, t):
    r = json.loads((Path(folder)/f"{name}.{t}.json").read_bytes())
    assert r["frames"] == (t-6)*FS
    assert all(x["ids"][-1] < r["frames"] for x in r["tracks"])
    return r


def coverage(folder):
    totals = Counter()
    pin = sha256()
    boundary_test()
    print("Synthetic FLAC boundary checks passed")
    print("Cutoff, files, silent or no usable clicks, no tracks, tracks, edges, valid last rates")
    for t in GRID:
        for name in roster():
            p = Path(folder)/f"{name}.{t}.json"
            pin.update(p.read_bytes())
            r = load(folder, name, t)
            z = r["tracks"]
            totals[t, 0] += 1
            totals[t, 1] += int(not r["clicks"])
            totals[t, 2] += int(not z)
            totals[t, 3] += len(z)
            totals[t, 4] += len(r["graph"])
            totals[t, 5] += sum("v" in x for x in z)
        print(t, *(totals[t, j] for j in range(6)))
    print("Prefix signature", pin.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1] == "extract":
        run(*sys.argv[2:])
    elif sys.argv[1] == "coverage":
        coverage(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])
