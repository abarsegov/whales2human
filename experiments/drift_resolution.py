"""PDR-01. Shared angular trends before and after clamping to a track's support."""
import contextlib
import hashlib
import io
import math
import runpy
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import fmean

ROLES = "BCAD"
PINS = {
    "score.py": "d3abfa18c7afb021ac0e610b51ce7562ba2cf0a8912d74d217121375f3e07db0",
    "inputs.sha256": "8bafcb73cff214c048bf299bc3da1f0b2c0c893c4a26e918e1b0345b27745840",
}


def sign(x):
    return int(x > 0) - int(x < 0)


def wrap(x):
    return (x + 1800) % 3600 - 1800


def restore(root):
    parent = Path(root) / "experiments/pair-drift"
    for name, digest in PINS.items():
        assert hashlib.sha256((parent / name).read_text().strip().encode()).hexdigest() == digest
    assert len((parent / "inputs.sha256").read_text().splitlines()) == 98
    reader = runpy.run_path(str(parent / "score.py"))
    with contextlib.redirect_stdout(io.StringIO()):
        data = reader["collect"]()
    valid = [r for r in data if r["later"] is not None]
    dates = reader["group_dates"](valid)
    for r in valid:
        r["block"] = dates[r["date"]]
    blocks = reader["blocks"](valid)
    assert (len(data), len(valid), len(dates), len(blocks)) == (2825, 1050, 23, 15)
    assert round(fmean(blocks.values()), 5) == -.00686 and sum(x > 1e-12 for x in blocks.values()) == 8
    return reader, data, valid


def inputs(reader, data):
    spans, angles = {}, {}
    for rec in sorted({r["rec"] for r in data}):
        for line in reader["table"]("whales", rec):
            key = rec, line["recording"], int(line["whale"])
            assert key not in spans
            spans[key] = int(line["first"]), int(line["last"])
        for line in reader["table"]("minutes", rec):
            if int(line["clicks"]) >= 15:
                key = rec, line["recording"], int(line["whale"]), int(line["minute"])
                assert key not in angles
                angles[key] = round(float(line["bearing"])*10)
    for r in data:
        r["angles"], r["offsets"] = {}, {}
        for minute in ([0, 1] if r["later"] is None else [0, 1, 3, 4]):
            t = 60*(r["m"]+minute) + 30
            for role in ROLES if minute < 2 else "BC":
                key = r["rec"], r["file"], r[role]
                start, end = spans[key]
                diff = min(max(t, start), end) - t
                assert diff == 0 or (minute == 0 and diff == 30)
                r["offsets"][minute, role] = diff
                r["angles"][minute, role] = angles[key + (r["m"]+minute,)]


def synthetic():
    # Interpolation at 30 s, first knot at 60 s on track B and 0 s on C.
    def interp(first, angle, t, rate):
        last = 180
        q = max(0, min(1, (t-first)/(last-first)))
        return (1-q)*(angle+rate*first) + q*(angle+3+rate*last)
    for t in (30, 90, 150):
        for first in (0, 60):
            for rate in (-1/60, .2/60, 1/60):
                shift = interp(first, 50, t, rate) - interp(first, 50, t, 0)
                assert abs(shift - rate * max(t, first)) < 1e-12


def recalc(r, rate, before):
    # rate in integer tenths of a degree per minute, always even here.
    u = {}
    for k, a in r["angles"].items():
        s = 60*(r["m"]+k[0])+30 + (r["offsets"][k] if before else 0)
        assert (rate*s) % 60 == 0
        u[k] = wrap(a + rate*s//60)

    def drift(j, x, y):
        return wrap(u[j+1, x] - u[j+1, y] - u[j, x] + u[j, y])

    def cosine(x, y):
        return math.cos(math.radians((u[1, x]-u[1, y])/10))

    g = round(cosine("B", "A") - cosine("B", "D") - cosine("C", "A") + cosine("C", "D"), 10)
    assert sign(g) == sign(r["g"])
    later = None if r["later"] is None else drift(3, "B", "C")
    eligible = all(abs(wrap(u[0, a]-u[0, b])) >= 150 for a, b in combinations(ROLES, 2))
    return drift(0, "B", "C"), drift(0, "A", "D"), later, eligible


def evaluate(reader, rows, rate):
    scores = []
    counts = Counter()
    for r in rows:
        original = r["early"], r["cue"], r["later"], True
        assert recalc(r, rate, False) == original
        early, cue, later, eligible = recalc(r, rate, True)
        assert later == r["later"]
        vote = sign(r["g"])*sign(cue)
        p20 = 10 + 2*sign(early)
        counts["outside"] += int(not eligible)
        counts["inputs"] += int((early, cue) != original[:2])
        counts["own"] += int(sign(early) != sign(r["early"]))
        counts["vote"] += int(vote != r["vote"])
        counts["full"] += int(p20 + vote != round(20*r["full"]))
        if later is not None:
            e20 = 10 + 10*sign(later) - p20
            scores.append(dict(block=r["block"], date=r["date"], gain=(2*e20*vote-vote*vote)/400))
    if not scores:
        return counts, ""
    values = list(reader["blocks"](scores).values())
    dropped = [(sum(values) - v)/(len(values)-1) for v in values]
    return counts, (f"gain={fmean(values):.8f} wins={sum(x > 1e-12 for x in values)}/{len(values)} "
                    f"omit=[{min(dropped):.8f},{max(dropped):.8f}]")


def report(reader, rows, label):
    print(label, len(rows))
    for j in sorted({k[0] for r in rows for k in r["offsets"]}):
        times = [{k: v for (i, k), v in r["offsets"].items() if i == j} for r in rows]
        times = [d for d in times if d]
        print("minute", j, "n", len(times), "held by role",
              [sum(d[role] != 0 for d in times) for role in times[0]],
              "unequal", sum(len(set(d.values())) > 1 for d in times),
              "max spread seconds", max(max(d.values()) - min(d.values()) for d in times))
    print("rate, changed inputs/own sign/vote/full/failed separation, gain on same measured rows")
    for rate in (0, -2, 2, -10, 10):
        counts, score = evaluate(reader, rows, rate)
        print(f"{rate/10:+.1f}", *(counts[k] for k in ("inputs", "own", "vote", "full", "outside")), score or "-")


if __name__ == "__main__":
    assert __debug__
    synthetic()
    reader, data, valid = restore(sys.argv[1])
    inputs(reader, data)
    report(reader, data, "issued")
    report(reader, valid, "measured")
    supported = [r for r in valid if not any(r["offsets"].values())]
    print("all centers supported", len(supported), evaluate(reader, supported, 0)[1])
    print("PASS 98 digests, parent scores, common printed shifts, synthetic interpolation, unchanged targets")
