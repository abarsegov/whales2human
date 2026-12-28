"""DSC. Replay the two strict ADEON updates from the original four-channel FLACs."""
import csv
from hashlib import sha1, sha256
import json
from pathlib import Path
import pickle
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
DATA = HERE / "adeon"
sys.path[:0] = [str(DATA), str(HERE)]
PINS = {
    "adeon/calibration.json": "6519aebe4bd7adb5685e15fcd88fbf88392a85ef",
    "adeon/corrected/vertical-forecasts.csv": "0599dcf3f82261d59ea4ca84c8390833a647dc83",
    "adeon/depth_checks.py": "69ed8d1661597a365d36e8b59167925e96e57a49",
    "adeon/earlier.py": "070197f24533adea5441aeed03e1c9a3d509ba45",
    "adeon/formation.py": "7308e41abf78a2f4804fcee17e7e22042c8e5f96",
    "adeon/heading-pairs.csv": "005a23a981c3627c53d7ec464b07e7dbd4d7c541",
    "adeon/heading.py": "9cc8dc413014efb44db135b961b558a938ef3ee6",
    "adeon/lander.py": "6ad2a8028f27278e81b8277195685e7857de9a3b",
    "adeon/neighbours.py": "33434fb83ec48d9387b327f2112d252d7cf7dff2",
    "adeon/scan.py": "327c4e1fd8506c9cbfbf9be70f092cdf0d987ad5",
    "adeon/strict.py": "98d7c3afdefada48b9ab650b3072b987cabd770e",
    "adeon/test-files.csv": "79462a9c3fbdcf90aa913ee648c6447fda8c65cd",
    "adeon/vertical.py": "7ce814eb412fe00f2acaba32ec40e1cea5495792",
    "depth-refresh/score.py": "4c2d6e5a913d5ff0c43c67dc240266076a4c754b"
}
FILES = {
    "AMAR705.20200503T153956Z.flac":
        (19045493, "9a83d71d134144e3bc760243de3f13207b18132fba44bb43f898a86f59df79e4", 240),
    "AMAR705.20200503T155956Z.flac":
        (20480261, "d1c6317c9211ce2f3a3b856f02a7e7cc2d228bd323834654703bc8f524fee7d2", 300),
}
SITE = "ble/adeon_ble_amar705.1-2-3-4.16"


def table(name):
    with open(DATA/name, newline="") as stream:
        return list(csv.DictReader(stream))


def sources(folder, show):
    for path, pin in PINS.items():
        b = (HERE/path).read_bytes()
        assert sha1(b"blob %d\0" % len(b)+b).hexdigest() == pin, path
    manifest = table("test-files.csv")
    for name, (size, pin, t) in FILES.items():
        row, = [r for r in manifest if r["file"] == SITE+"/audio/"+name]
        path = folder/name
        assert path.stat().st_size == int(row["bytes"]) == size
        assert pin == row["sha256"] == sha256(path.read_bytes()).hexdigest()
        info = sf.info(str(path))
        assert info.format == "FLAC" and info.channels == 4 and info.samplerate == 16000
        assert t+120 <= info.frames/16000 < 1200
        if show:
            print(name, "SHA256 OK", size, "bytes", info.frames, "frames", info.frames/16000, "s")
    config = json.loads((DATA/"calibration.json").read_text())["bleAMAR705"]
    cal = {key: np.array(config[key], float) for key in ("T", "up")}
    assert cal["T"].shape == (3,3) and cal["up"].shape == (3,)
    assert abs(np.linalg.norm(cal["up"])-1) < 1e-9
    if show:
        print(len(PINS), "Git pins matched; bleAMAR705 T, up; 4 channels, 16 kHz, one spent date")
    return cal


def tracks(root, calibration, show):
    import lander
    import scan
    import vertical

    # Only the transport changes. Feed pinned local FLAC bytes to lander.load.
    def local(name, last=None):
        assert name in FILES and last is None
        return (root/name).read_bytes()

    assert lander.DEPTH["ble"] == 868
    with TemporaryDirectory() as scratch:
        tmp = Path(scratch)
        original = lander.fetch
        detected = {}
        try:
            lander.fetch = local
            for name in FILES:
                dest = tmp/(Path(name).stem+".npz")
                assert scan.detect((name, dest)) == 1
                if show:
                    with np.load(dest) as cache:
                        d = cache["d"]
                        print(name, "d shape", d.shape, "SHA256 little-endian float32 C-order",
                              sha256(d.astype("<f4").tobytes()).hexdigest())
                k, result = scan.track((dest, calibration, 868.0))
                assert result is not None and k+".flac" == name
                detected[name] = result
        finally:
            lander.fetch = original
        # Only read back the temporary object created in this process.
        path = tmp/"ours.pkl"
        with path.open("wb") as out:
            pickle.dump(dict(station=SITE, depth=868.0, cal=calibration, files=detected), out)
        files = vertical.load([path])
    assert {f["name"] for f in files} == set(FILES)
    linked = True
    listed = table("heading-pairs.csv")
    for f in files:
        name = f["name"]
        graph = {(int(i), int(j)) for i,j in np.argwhere(np.triu(f["apart"]))}
        saved = {(int(r["whale_a"]), int(r["whale_b"])) for r in listed if r["recording"] == name}
        if show:
            print(name, "usable detections", detected[name][1], "screened tracks", len(f["whales"]),
                  "edges reconstructed/listed", len(graph), len(saved), flush=True)
        if graph != saved:
            linked = False
            if show:
                print("  missing pairs", sorted(saved-graph), "extra pairs", sorted(graph-saved))
    return files, linked


def match(files, show):
    import depth_checks as checks
    saved = {(r["recording"], int(r["whale"]), int(r["second"])): r
             for r in table("corrected/vertical-forecasts.csv") if r["recording"] in FILES}
    days, rows = checks.forecasts(files, True)
    current = {(files[int(x[0])]["name"], int(x[2]), int(x[1])): x for x in rows}
    assert len(current) == len(rows)
    if show:
        print("Published rows", len(saved), "rebuilt", len(current))
        print("Missing keys", sorted(saved.keys()-current.keys()))
        print("Extra keys", sorted(current.keys()-saved.keys()))
    mismatches = []
    for day, x in zip(days, rows):
        q = files[int(x[0])]["name"], int(x[2]), int(x[1])
        if q not in saved:
            continue
        r = saved[q]
        assert r["station_day"] == day
        fields = dict(last_rate=f"{x[4]:.4f}", rate_before=f"{x[5]:.4f}", depth_m=f"{500*x[6]:.1f}",
                      next_rate=f"{x[10]:.4f}", neighbours_rate=f"{x[11]:.4f}",
                      neighbours_depth_m=f"{500*x[12]:.1f}")
        mismatches.extend((q, k, v, r[k]) for k, v in fields.items() if r[k] != v)
    if show:
        print("Rebuilt rows by file", [sum(q[0]==n for q in current) for n in FILES],
              "values", 6*len(saved.keys() & current.keys()), "differences", len(mismatches))
    endpoints = {(name, 0, t-j) for name, (_, _, t) in FILES.items() for j in (0,120)}
    for key in sorted(saved):
        bad = [col for q, col, a, b in mismatches if q == key]
        state = "absent" if key not in current else ("differs " + ",".join(bad) if bad else "matches")
        if show:
            print(key[0].split('.')[1][9:15], key[1], key[2], "endpoint" if key in endpoints else "other", state)
    passed = saved.keys()==current.keys() and not mismatches and endpoints <= saved.keys()
    return saved, current, passed


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode, root = sys.argv[1], Path(sys.argv[2])
    calibration = sources(root, mode == "inputs")
    if mode in ("match", "trace"):
        files, linked = tracks(root, calibration, mode == "match")
        saved, current, passed = match(files, mode == "match")
        print("Attribution gate", "PASS" if linked and passed else "FAIL")
        if mode == "trace":
            if not (linked and passed):
                raise SystemExit("Stopped before contributor attribution")
            from dsc_verify import trace
            import depth_checks
            targets = [(k, 0, t-j) for k, (_, _, t) in FILES.items() for j in (120, 0)]
            print(trace(depth_checks, files, targets))
    elif mode != "inputs":
        raise ValueError(mode)
