"""DIA-01. Repeat detection and verify a complete file before tracing membership."""
import json
from hashlib import sha1, sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import depth_sound as dsc
from depth_calibration import DEPTH_BLOB
import depth_checks as checks
import lander
import heading
import neighbours
import scan
import vertical


def digest(raw):
    return sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def minus(q):
    return q[0], q[1], q[2]-120


def load_inputs(cal):
    assert __debug__
    for path, pin in dsc.PINS.items():
        assert digest((ROOT/path).read_bytes()) == pin, path
    raw = Path(cal).read_bytes()
    assert digest(raw) == DEPTH_BLOB
    config = json.loads(raw)
    manifest = {Path(r["file"]).name: r for r in dsc.table("test-files.csv")}
    table = {(r["recording"], int(r["whale"]), int(r["second"])): r
             for r in dsc.table("corrected/vertical-forecasts.csv")}
    pairs = sorted(q for q in table if minus(q) in table)
    names = sorted({q[0] for q in pairs})
    assert (len(table), len(pairs), len(names)) == (629, 257, 52)
    assert len({table[q]["station_day"][3:] for q in pairs}) == 13
    info = {}
    for name in names:
        r = manifest[name]
        site = r["file"].split("/")[0]
        key = site + name.split(".")[0]
        c = config[key]
        assert c["station"]+"/audio/"+name == r["file"]
        fit = dict(c, T=np.array(c["T"]), up=np.array(c["up"]))
        assert fit["T"].shape == (3, 3) and abs(np.linalg.norm(fit["up"])-1) < 1e-9
        z = {"bleAMAR705": 868., "savAMAR679": 790.}[key]
        assert z == lander.DEPTH[site] == checks.DEPTH[site]
        info[name] = (fit, z, r)
    return info, table, pairs


def extract(path, manifest, dest):
    assert path.name == Path(manifest["file"]).name
    assert path.stat().st_size == int(manifest["bytes"])
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == manifest["sha256"]
    a = sf.info(str(path))
    assert a.format == "FLAC" and a.samplerate == 16000 and a.channels == 4
    original = lander.fetch

    def local(name, last=None):
        assert name == path.name and last is None
        return raw

    assert not dest.exists()
    try:
        lander.fetch = local
        assert scan.detect((path.name, dest)) == 1
    finally:
        lander.fetch = original


def recover(path, fit, depth):
    name = path.stem+".flac"
    key, result = scan.track((path, fit, depth))
    assert key == path.stem
    if result is None:
        return None
    # Use exactly the in-memory product of scan.track. Nothing is deserialised.
    data = dict(station=fit["station"], depth=depth, cal=fit, files={name: result})
    stamp = name.split(".")[-2][:8]
    assert neighbours.START.get(fit["station"], "") <= stamp <= neighbours.LAST.get(fit["station"], "9")
    original = heading.tracks
    try:
        heading.tracks = lambda _: data
        files = vertical.load([None])
    finally:
        heading.tracks = original
    assert len(files) <= 1
    if not files:
        return None
    f, = files
    assert f["name"] == name
    return f


def printed(x):
    return dict(last_rate=f"{x[4]:.4f}", rate_before=f"{x[5]:.4f}",
                depth_m=f"{500*x[6]:.1f}", next_rate=f"{x[10]:.4f}",
                neighbours_rate=f"{x[11]:.4f}", neighbours_depth_m=f"{500*x[12]:.1f}")


def compare(f, name, table, edges):
    graph = set() if f is None else {(int(a), int(b)) for a, b in np.argwhere(np.triu(f["apart"]))}
    saved = {q: row for q, row in table.items() if q[0] == name}
    rows = {}
    if f is not None:
        days, new = checks.forecasts([f], True)
        for day, x in zip(days, new):
            q = name, int(x[2]), int(x[1])
            assert q not in rows
            rows[q] = dict(station_day=day, **printed(x))
        assert len(rows) == len(new)
    mismatches = [(q, k) for q in rows.keys() & saved.keys() for k, v in rows[q].items()
                  if saved[q][k] != v]
    return (len(edges), len(saved), len(graph ^ edges), len(rows.keys() ^ saved.keys()),
            len(mismatches), len(rows.keys() & saved.keys())*6)


def signature(path):
    with np.load(path, allow_pickle=False) as z:
        d, noise = z["d"], z["noise"]
        assert d.dtype == noise.dtype == np.dtype("<f4")
        return len(d), sha256(d.tobytes()+noise.tobytes()).hexdigest()


def selected_edges(name):
    return {(int(r["whale_a"]), int(r["whale_b"])) for r in dsc.table("heading-pairs.csv")
            if r["recording"] == name}


def gate(cal, cache, folders):
    info, table, pairs = load_inputs(cal)
    cache.mkdir(exist_ok=False)
    print("recording,updates,clicks,sha256_d_noise,edges,rows,edge_delta,key_delta,field_errors,fields,status")
    for name, (fit, z, m) in info.items():
        n = sum(q[0] == name for q in pairs)
        paths = [p/name for p in folders if (p/name).is_file()]
        if not paths:
            print(name, n, 0, "-", 0, 0, 0, 0, 0, 0, "missing", sep=",", flush=True)
            continue
        path, = paths
        dest = cache/(path.stem+".npz")
        extract(path, m, dest)
        clicks, pin = signature(dest)
        f = recover(dest, fit, z)
        result = compare(f, name, table, selected_edges(name))
        ok = f is not None and not any(result[2:5])
        print(name, n, clicks, pin, *result, "pass" if ok else "fail", sep=",", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    gate(Path(sys.argv[1]), Path(sys.argv[2]), [Path(a) for a in sys.argv[3:]])
