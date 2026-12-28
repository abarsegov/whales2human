"""PBR-01. Match prior bearings without using movement outcomes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import GRID, pinned, roster, save
from bpf_forecast import opportunities
from bpf_outcome import SEALED
import depth_witness as dwi

COVERAGE = "d5fe0e42c5189973cbe956b2336502910a41867b99747385fb2699b9f1f01d2c"


def read_seal(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == SEALED
    cases = {}
    for v in json.loads(raw):
        q = v["name"], v["focal"], v["second"]
        assert q not in cases
        cases[q] = v
    assert len(cases) == 268
    return cases


def inputs(prefix, angle, seal):
    a, b, bearings = sha256(), sha256(), {}
    for t in GRID:
        for f in roster():
            file = f"{f}.{t}.json"
            full = (prefix/file).read_bytes()
            a.update(full)
            if t not in GRID[2:]:
                continue
            raw = (angle/file).read_bytes()
            b.update(raw)
            items = json.loads(raw)
            assert len(items) == len(json.loads(full)["tracks"])
            series = {i: {k: float(v) for k, v in z} for i, z in enumerate(items)}
            assert all(30*(k+1) <= t-6 for z in series.values() for k in z)
            bearings[f, t] = series
    assert a.hexdigest() == COVERAGE and len(bearings) == 153
    cases = read_seal(seal)
    _, rebuilt = opportunities(prefix)
    assert rebuilt == list(cases.values())
    print("Verified BPF decisions and raw snapshots", len(cases), len(bearings))
    print("Bearing SHA256", b.hexdigest())
    return cases, bearings


def main(prefix, angle, seal, out):
    for key, expected in dwi.PINS.items():
        if key != dwi.FORECAST:
            pinned(ROOT/key, expected)
    cases, bearings = inputs(prefix, angle, seal)
    original = dwi.angles("original")
    dated = sorted({dwi.day(q) for q in cases})
    assert len(dated) == 12
    output = []
    print("Geometry rotation missing no-match ambiguous unique both-single")
    for geometry in dwi.GEOS:
        second = dwi.angles(geometry)
        training = dwi.offsets(original, second)
        settings = {d: dwi.frame(training, d) for d in dated}
        for shift in dwi.TURNS:
            status = Counter()
            assignments = {}
            for (f, t), a in sorted(bearings.items()):
                _, sign, yaw = settings[dwi.day((f,))]
                assignments[f, t] = dwi.link(a, second.get(f, {}), t, sign, yaw+shift)
            for q, r in sorted(cases.items()):
                f, i, t = q
                match, degree = assignments[f, t]
                j = match.get(i)
                if j is not None:
                    state = "unique"
                elif f not in second:
                    state = "missing"
                elif degree[i]:
                    state = "ambiguous"
                else:
                    state = "absent"
                status[state] += 1
                peer = None
                if r["single"] and j is not None:
                    k, = r["new_set"]
                    peer = match.get(k)
                    assert j != peer
                    status["both"] += int(peer is not None)
                output.append([geometry, shift, q, state, j, peer])
            labels = ("missing", "absent", "ambiguous", "unique", "both")
            assert sum(status[k] for k in labels[:-1]) == len(cases)
            print(geometry, shift, *(status[k] for k in labels))
    assert len(output) == 8*len(cases)
    save(out, output)
    print("Assignment SHA256", sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*(Path(p) for p in sys.argv[1:]))
