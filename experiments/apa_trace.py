"""APA. A post hoc arithmetic trace of the known 15 April comparison."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import GRID, roster
from bpf_score import date, mean, nums
from olm_forecast import make
from olm_score import PRED
from pbr_links import read_seal, COVERAGE
from pbr_score import read_links, measure
from olm_verify import check_pair

DATE = "20200415"


def selected(q):
    return date(q[0]) == DATE


def data(seal, prefix, fixed, assignment):
    cases = read_seal(seal)
    check = sha256()
    for t in GRID:
        for f in roster():
            check.update((prefix/f"{f}.{t}.json").read_bytes())
    assert check.hexdigest() == COVERAGE
    raw = fixed.read_bytes()
    assert sha256(raw).hexdigest() == PRED
    assert json.loads(raw) == json.loads(json.dumps(make(cases)))
    pred = {tuple(q): {k: Q(v) for k, v in z.items()} for q, z in json.loads(raw)}
    links, both = read_links(assignment, cases)
    return cases, pred, links["base", 0], both


def inspect(cases, pred, links, both):
    keys = sorted(q for q in cases if selected(q))
    assert len(keys) == 2
    print("April decisions, recordings, times", len(keys), len({q[0] for q in keys}),
          len({(q[0], q[2]) for q in keys}))
    for n, q in enumerate(keys, 1):
        f, i, t = q
        r = cases[q]
        old = r["prior"]
        assert r["focal"] == i and all(j != i for j in r["new_set"])
        print(n, f, t, "prior focal and peers", r["earlier"], r["old_set"],
              "current", i, r["new_set"], "single matched", r["single"])
        print("Second focal and current peers", links.get(q),
              [links.get((f, j, t)) for j in r["new_set"]], "verified singleton", q in both)
        print("Old depths focal, neighbour", old["depth_m"], old["neighbours_depth_m"],
              "old rates", old["last_rate"], old["neighbours_rate"])
        print("Predicted S M", nums([pred[q]["S"], pred[q]["M"]]))
    a, b = keys
    same_file = a[0] == b[0]
    same = same_file and a[2] == b[2]
    overlap = max(0, 114-abs(a[2]-b[2])) if same_file else 0
    x, z = cases[a], cases[b]
    swap = (same and x["old_set"] == [z["earlier"]] and z["old_set"] == [x["earlier"]]
            and x["new_set"] == [b[1]] and z["new_set"] == [a[1]])
    print("Same file", same_file, "same issue", same, "within-file overlap seconds", overlap,
          "reciprocal", swap)
    if swap:
        for k in ("current", "prior"):
            for u, v in ((x, z), (z, x)):
                assert u[k]["depth_m"] == v[k]["neighbours_depth_m"]
                assert u[k]["last_rate"] == v[k]["neighbours_rate"]


def pieces(r, pred, y):
    s, m = pred["S"], pred["M"]
    old = r["prior"]
    dz = Q("0.000256")*(Q(old["neighbours_depth_m"])-Q(old["depth_m"]))
    dv = Q("0.010")*(Q(old["neighbours_rate"])-Q(old["last_rate"]))
    assert s+dz+dv == m
    factor = 2*y-s-m
    depth, speed = dz*factor, dv*factor

    def loss(offset):
        return (y-s-offset)**2
    for step, other, part in ((dz, dv, depth), (dv, dz, speed)):
        assert part == ((loss(0)-loss(step)) + (loss(other)-loss(other+step)))/2
    gain = (y-s)**2-(y-m)**2
    assert depth+speed == gain
    return gain, depth, speed


def trace(cases, pred, original, links):
    raw = original.read_bytes()
    pin, = [line.split()[-1] for line in (ROOT/"olm-primary.txt").read_text().splitlines()
            if line.startswith("Linked label SHA256 ")]
    assert sha256(raw).hexdigest() == pin
    primary = {tuple(q): Q(v) for q, v in json.loads(raw)}
    second = measure("base", links)
    for label, y, n, expected in (("BPF", primary, 232, "0.007504282"),
                                  ("PBR", second, 117, "0.011963386")):
        assert len(y) == n and set(y) <= set(cases)
        rows = [(date(q[0]), y[q], pred[q]["S"], pred[q]["M"]) for q in sorted(y)]
        total, s, m = check_pair(rows)
        assert nums([total]) == expected
        other, control, _ = check_pair([r for r in rows if r[0] != DATE])
        daily = defaultdict(list)
        for q in sorted(y):
            daily[date(q[0])].append(pieces(cases[q], pred[q], y[q]))
        assert len(daily[DATE]) == 2
        assert mean(mean(a for a, b, c in vals) for vals in daily.values()) == total
        print(label, "case y S-M-loss depth speed")
        for n, q in enumerate(sorted(q for q in y if selected(q)), 1):
            print(n, nums([y[q], *pieces(cases[q], pred[q], y[q])]))
        delta = [mean(z) for z in zip(*daily[DATE])]
        k = len(daily)
        assert k*total-(k-1)*other == delta[0]
        print("April mean gain, depth, speed", nums(delta))
        print("All dates gain, percent, April net share percent, percent excluding April 15",
              nums([total, 100*total/s, 100*delta[0]/(k*total), 100*other/control]))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    mode, seal, prefix, fixed, assignment, *tail = sys.argv[1:]
    cases, pred, links, both = data(*(Path(p) for p in (seal, prefix, fixed, assignment)))
    if mode == "inspect":
        inspect(cases, pred, links, both)
    elif mode == "trace":
        trace(cases, pred, Path(tail[0]), links)
    else:
        raise ValueError(mode)
