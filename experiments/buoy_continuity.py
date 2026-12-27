"""File-persistent channel omissions in T-4242. No locations or event IDs printed."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bco_verify

PINS = {
    "artificial": "5afad1603909f3dd4872fc57a84144d741160fe6a7251fcf0b0e9b300ff51b0f",
    "assignment": "f748669e7c023c689cda44c9f5b4e92aa8d5abfd85690bbe66cfca60cba860bc",
    "directions": "07aa715a760df6d9dfc4981370cb3e64ae5a5b26d7cf71ef984c00aafa555611",
    "independent": "fd5c2187944fbc992e94f323f163bc96959ae25766c421fe30c4917cbddb8d1e",
    "reading": "4d5bac5a8f5a4780899f9c15019288d15c66c27e5980607117cc35e0119954f3",
}
ALL = (0, 1, 2, 3)
DROP = [tuple(j for j in ALL if i != j) for i in ALL]


def masks(v):
    return sum(1 << i for i, bit in enumerate(v) if bit)


def rebuild(opts):
    parent = opts.parent / "experiments/arrival-order"
    for name, pin in PINS.items():
        raw = (parent/(name+".py")).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(raw).hexdigest() == pin
    sys.path.insert(0, str(parent.resolve()))
    import reading
    from assignment import screen, COMBINED
    from independent import verify
    from directions import SETTINGS, evaluate

    # Accept several local navigation directories and verify the complete set.
    fetch = reading.navigation
    digests = set()

    def packed(_, name):
        for location in opts.tracks:
            data = fetch(location, name)
            if data is not None:
                digests.add(sha256(data).hexdigest())
                return data
        raise ValueError("Missing navigation")

    reading.navigation = packed
    capture = io.StringIO()
    with redirect_stdout(capture):
        rows = list(reading.records(opts.old, opts.tracks[0]))
    assert "Navigation files and matched snapshots 7 273" in capture.getvalue()
    assert "Missing navigation 0" in capture.getvalue()
    assert digests == reading.PINS and len(rows) == 336
    print(capture.getvalue().strip())
    days = sorted({r[0].group[2] for r in rows})
    files = sorted({r[0].group[3] for r in rows})
    times = sorted({Q(r[0].group[4]) for r in rows})
    assert (len(days), len(files)) == (6, 7)
    def direct(stations, motion, arrivals, keep):
        settings = SETTINGS["direct"]
        result, strict = evaluate(stations, motion, arrivals, settings, keep)
        verify(stations, motion, arrivals, settings, keep, result, strict)
        assert "inconsistent" not in result
        return strict, strict and result[0].startswith("direction")

    used, obs = set(), []
    fit_n = strict_n = inconsistent = 0
    for pair, stations, motion, arrivals, fit, _ in rows:
        keys = {(pair.group[0], i) for i in pair.lines}
        distinct = not bool(keys & used)
        if distinct:
            used |= keys
        dm = wm = directional = -1
        if fit is not None:
            fit_n += 1
            strict, is_hit = direct(stations, motion, arrivals, ALL)
            strict_n += int(strict)
            if is_hit:
                dm = masks(direct(stations, motion, arrivals, r)[1] for r in DROP)
            wide = screen(stations, motion, arrivals, COMBINED)[0]
            if wide != "open":
                assert not any(fit)
                statuses = [screen(stations, motion, arrivals, COMBINED, r)[0] for r in DROP]
                wm = masks(s != "open" for s in statuses)
                if wide == "direction":
                    directional = masks(s == "direction" for s in statuses)
                else:
                    assert wide == "inconsistent"
                    inconsistent += 1
        obs.append([days.index(pair.group[2]), files.index(pair.group[3]), times.index(Q(pair.group[4])),
                    int(distinct), dm, wm, directional])
    direct_count = sum(r[4] >= 0 for r in obs)
    wide_count = sum(r[5] >= 0 for r in obs)
    shared = sum(r[4] >= 0 and r[5] >= 0 for r in obs)
    kept = sum(r[3] for r in obs)
    assert (fit_n, strict_n, direct_count, wide_count, shared, inconsistent) == (267, 158, 47, 22, 13, 1)
    assert (kept, sum(r[3] for r in obs if r[4] >= 0)) == (316, 45)
    assert [sum(r[j] == 15 for r in obs) for j in (4, 5)] == [4, 0]
    print("fits", fit_n, "strict fits", strict_n, "direct", direct_count, "wide", wide_count,
          "both sets", shared, "wide inconsistency", inconsistent)
    print("Survive every omission: direct 4 wide 0. Greedy non-reused panel 316, direct 45.")
    raw = json.dumps(obs, separators=(",", ":")).encode()
    print("Local omission table SHA256", sha256(raw).hexdigest())
    opts.rows.write_bytes(raw)


def read(opts):
    raw = opts.rows.read_bytes()
    digest = sha256(raw).hexdigest()
    assert digest == "02f7acf15c9dc66335f51dcc69548ef575f07745c88f255ef35394dba0312615"
    print("Local omission table SHA256", digest)
    data = json.loads(raw)
    assert len(data) == 336 and len({r[0] for r in data}) == 6
    return data


def analyze(data, label, column, separated=False, allow_switch=False):
    selected = [(d, f, s, r[column]) for r in data for d, f, s, distinct in [r[:4]]
                if r[column] >= 0 and (not separated or distinct)]
    days = sorted({r[0] for r in data})
    groups = defaultdict(lambda: defaultdict(Counter))
    for d, f, seg, mask in selected:
        groups[d, f][seg].update(k for k in ALL if mask & (1 << k))

    totals, change, values = Counter(), Counter(), []
    for (d, f), segs in groups.items():
        fixed_cost = [0]*4
        switched = [0]*4
        for seg in sorted(segs):
            counts = segs[seg]
            # Stay with the current channel or switch from any unswitched path.
            switched = [min(switched[k], min(fixed_cost))+counts[k] for k in ALL]
            fixed_cost = [fixed_cost[k]+counts[k] for k in ALL]
        values.append(fixed_cost)
        totals[d] += min(fixed_cost)
        change[d] += min(switched)
    # Brute force the joint assignment of one channel to each represented file.
    best = min(sum(row[k] for row, k in zip(values, channels))
               for channels in product(ALL, repeat=len(values)))
    assert best == sum(totals.values())
    one_channel = min(sum(row[k] for row in values) for k in ALL)
    rowwise = sum(all(m & (1 << k) for k in ALL) for d, f, s, m in selected)
    assert rowwise <= sum(change.values()) <= best <= one_channel
    positive = lambda counts: sum(counts[d] > 0 for d in days)
    assert bco_verify.verify(selected) == (rowwise, best, positive(totals), one_channel,
                                            sum(change.values()), positive(change))
    print(label, "pairs", len(selected), "files", len(groups), "pairwise", rowwise,
          "same-index", one_channel)
    for name, byday in [("fixed", totals), ("one change", change)]:
        if byday is change and not allow_switch:
            continue
        count = sum(byday.values())
        deleted = [count-byday[d] for d in days]
        print(" ", name, "minimum", count, "forced dates", positive(byday),
              "delete-one-date %d..%d" % (min(deleted), max(deleted)))


def fixed(opts):
    data = read(opts)
    analyze(data, "wide", 5)
    analyze(data, "direct", 4)
    print("Joint enumeration and independent minima agree.")


def switch(opts):
    data = read(opts)
    for distinct in (False, True):
        print("greedy distinct lines" if distinct else "all lines")
        for name, col in [("wide", 5), ("wide direction only", 6), ("direct", 4)]:
            analyze(data, name, col, distinct, True)
    print("All switch paths agree with explicit split-point and channel enumeration.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("rebuild", "fixed", "switch"))
    p.add_argument("--old", type=Path)
    p.add_argument("--parent", type=Path)
    p.add_argument("--tracks", nargs="+", type=Path)
    p.add_argument("--rows", type=Path, default=Path("local-masks.json"))
    opt = p.parse_args()
    globals()[opt.mode](opt)
