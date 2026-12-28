"""BPF-03. Only this process may link frozen decisions to full recording tracks."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import FS, GRID, DATA, PINS, pinned, indices, load, save, settings, roster, trains
from bpf_forecast import match, models, overlaps
from bpf_verify import links
from dia_gate import checks, heading, vertical, printed, signature, minus
from echo_ties import summary, serialize

SEALED = "bf1b6c0574be86e4eff918fb4cc251fcab683efa4a541f270ad5a9b22b8b905f"
STABLE = "748bf0ddec83a8e0b301f1aba6e7a85d96622002e096bba5d12384338eae16f3"
REFERENCE = "68fd26d526df0633a53cc1500754fb66a7dbf53d3690912d130e0ca8422c071a"


def full_tracks(cache, calibration, gate):
    names = roster()
    with gate.open(newline="", encoding="utf-8-sig") as fp:
        audit = {r["recording"]: r for r in csv.DictReader(fp)}
    seen, files, table = [], {}, {}
    for name in names:
        p = cache/(Path(name).stem+".npz")
        assert signature(p) == (int(audit[name]["clicks"]), audit[name]["sha256_d_noise"])
        with np.load(p, allow_pickle=False) as source:
            d, noise = source["d"], source["noise"].astype(float)
        found = trains(d, calibration)
        seen.extend(summary(p.stem, found))
        data = dict(station=calibration["station"], depth=868., cal=calibration,
                    files={name: (found, len(d), noise)})
        before = heading.tracks
        try:
            heading.tracks = lambda _: data
            f, = vertical.load([None])
        finally:
            heading.tracks = before
        files[name] = f["whales"]
        days, z = checks.forecasts([f], True)
        for day, row in zip(days, z):
            q = name, int(row[2]), int(row[1])
            assert q not in table
            table[q] = dict(printed(row), station_day=str(day))
    assert len(seen) == 447 and sha256(serialize(seen)).hexdigest() == STABLE
    raw = json.dumps([[q, table[q]] for q in sorted(table)], separators=(",", ":")).encode()
    assert sha256(raw).hexdigest() == REFERENCE
    return files, table


def historic():
    key = "adeon/corrected/vertical-forecasts.csv"
    pinned(ROOT/key, PINS[key])
    with (ROOT/key).open(newline="") as fp:
        qs = {(r["recording"], int(r["whale"]), int(r["second"]))
              for r in csv.DictReader(fp) if r["recording"].startswith("AMAR705.")}
    keep = {q for q in qs if minus(q) in qs}
    assert len(keep) == 254
    return keep


def measure(x, t, frozen):
    def constant(q):
        return np.full(np.shape(q), frozen, dtype=float)
    # The extrapolation is constant at t. No sample from the later track
    # changes this value, including the median range in the 3500 m guard.
    after = checks.move(x, 868., t+6, t+120, constant)[0]
    conventional = checks.range_before(x, t, True)
    other = None
    if conventional is not None:
        z = checks.move(x, 868., t+6, t+120, conventional)[0]
        if np.isfinite(z):
            other = f"{z:.4f}"
    return (f"{after:.4f}" if np.isfinite(after) else None), other


def align(folder, files):
    mapping = {}
    for name in roster():
        b = [indices(x) for x in files[name]]
        for t in GRID[2:]:
            a = [x["ids"] for x in load(folder, name, t)["tracks"]]
            limit = (t-6)*FS
            paired, ambiguous = match(a, b, limit)
            strict = links(a, b, limit, 80)
            for i in range(len(a)):
                j = paired.get(i)
                if j is None:
                    mapping[name, i, t] = ("ambiguous" if i in ambiguous else "unlinked", None, False)
                    continue
                shared, max_n = overlaps(a[i], b[j], limit)
                strong = 5*shared >= 4*max_n
                assert strong == (strict.get(i) == j)
                mapping[name, i, t] = ("linked", j, strong)
    return mapping


def main(folder, seal, calibration, cache, gate, dest):
    raw = seal.read_bytes()
    assert sha256(raw).hexdigest() == SEALED, "unexpected decisions"
    calls = json.loads(raw)
    assert all(x["predictions"] == models(x["current"], x["prior"]) for x in calls)
    files, full = full_tracks(cache, settings(calibration), gate)
    print("Verified sealed forecasts and 447 reference tracks, including the TIX forecast digest")
    assignments = align(folder, files)
    historical = historic()
    status, results, used = Counter(), [], set()
    for call in calls:
        n, k, t = call["name"], call["focal"], call["second"]
        state, j, strong = assignments[n, k, t]
        status[state] += 1
        if state != "linked":
            continue
        q = n, j, t
        assert q not in used
        used.add(q)
        x = files[n][j]
        target, usual = measure(x, t, call["range_m"])
        if target is None:
            status["no target"] += 1
            continue
        status["scored"] += 1
        status["high overlap"] += int(strong)
        status["one linked neighbour"] += int(call["single"])
        status["conventional target"] += int(usual is not None)
        status["in 254"] += int(q in historical)
        retrospective = None
        if q in full and minus(q) in full:
            assert usual == full[q]["next_rate"]
            retrospective = models(full[q], full[minus(q)])
            status["full predictor available"] += 1
        results.append(dict(key=q, single=call["single"], strong=strong, historic=q in historical,
                            predicted=call["predictions"], offline=retrospective,
                            y=target, conventional=usual))
    assert len(calls) == status["unlinked"] + status["ambiguous"] + status["linked"]
    assert len(used) == len(results) + status["no target"]
    assert len(used & historical) >= status["in 254"]
    print("Decisions", len(calls))
    for label in ("unlinked", "ambiguous", "linked", "no target", "scored", "high overlap",
                  "one linked neighbour", "conventional target", "in 254", "full predictor available"):
        print(label, status[label])
    print("Original 254 with forecast link", len(used & historical), "with measurable label", status["in 254"])
    print("New scored coordinates", len(results)-status["in 254"])
    print("Scored by file count and date count", len({r["key"][0] for r in results}),
          len({r["key"][0].split(".")[1][:8] for r in results}))
    save(dest, results)
    print("Outcome SHA256", sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*(Path(p) for p in sys.argv[1:]))
