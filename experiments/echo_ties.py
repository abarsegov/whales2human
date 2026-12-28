"""Replicate the printed tracks using an explicit secondary key for equal support."""
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
from types import FunctionType
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from dia_gate import checks, digest, lander, load_inputs, minus, printed, recover, scan, signature
from depth_identity import daily, score

FIELDS = "recording whale clicks with_echo first_s last_s middle_depth_m".split()


class Priority:
    def __init__(self, direction):
        self.direction = direction
        self.calls = 0

    def __getattr__(self, key):
        return getattr(np, key)

    def argsort(self, values):
        assert values.ndim == 1 and np.all(np.isfinite(values))
        self.calls += 1
        indices = np.arange(len(values))
        result = np.lexsort((self.direction*indices, values))
        order = indices[::self.direction]
        assert np.array_equal(result, order[np.argsort(values[order], kind="stable")])
        return result


def summary(name, trains):
    for n, x in enumerate(trains):
        yield (name, str(n), str(len(x["t"])), str(int(x["paired"].sum())),
               format(x["t"][0], ".3f"), format(x["t"][-1], ".3f"),
               format(np.nanmedian(x["dep"]), ".1f"))


def serialize(lines):
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(FIELDS)
    w.writerows(lines)
    return out.getvalue().encode()


def compare(reference, current):
    def read(raw):
        data = list(csv.reader(StringIO(raw.decode())))
        assert data[0] == FIELDS and all(len(r) == 7 for r in data)
        out = {tuple(row[:2]): row[2:] for row in data[1:]}
        assert len(out) == len(data)-1
        return out
    a, b = read(reference), read(current)
    diff = Counter()
    changed = set(a.keys() ^ b.keys())
    for q in sorted(a.keys() & b.keys()):
        if a[q] != b[q]:
            changed.add(q)
            diff.update(k for k, x, y in zip(FIELDS[2:], a[q], b[q]) if x != y)
    print("Tracks first/second, missing, extra", len(a), len(b),
          len(a.keys()-b.keys()), len(b.keys()-a.keys()))
    print("Changed or unmatched track keys, affected files", len(changed), len({k[0] for k in changed}))
    print("Changed fields on common keys", sorted(diff.items()))
    print("Output SHA256", sha256(current).hexdigest())
    print("Identical CSV bytes", reference == current)


def generate(cal, cache, gate, direction):
    info, _, _ = load_inputs(cal)
    with gate.open(newline="", encoding="utf-8-sig") as fp:
        audit = {row["recording"]: row for row in csv.DictReader(fp)}
    names = sorted(k for k in info if k.startswith("AMAR705."))
    assert len(names) == 51
    order = Priority(direction)
    tracks, tab = [], {}
    original = scan.track
    # Localise the two top-level sorts. JIT helpers keep their NumPy globals.
    original_whales = lander.whales
    stable = FunctionType(original_whales.__code__, dict(original_whales.__globals__, np=order),
                          original_whales.__name__, original_whales.__defaults__, original_whales.__closure__)

    def inspected(args):
        k, found = original(args)
        assert found is not None
        tracks.extend(summary(k, found[0]))
        return k, found

    try:
        lander.whales, scan.track = stable, inspected
        for name in names:
            fit, depth, _ = info[name]
            path = cache/(Path(name).stem+".npz")
            assert signature(path) == (int(audit[name]["clicks"]), audit[name]["sha256_d_noise"])
            f = recover(path, fit, depth)
            if f is None:
                continue
            days, z = checks.forecasts([f], True)
            for d, row in zip(days, z):
                q = name, int(row[2]), int(row[1])
                assert q not in tab
                tab[q] = dict(printed(row), station_day=str(d))
    finally:
        lander.whales, scan.track = original_whales, original
    assert len({t[0] for t in tracks}) == 51 and order.calls >= 51
    print("BLE files", len(names), "priority", direction, "lexical/stable checks", order.calls)
    return serialize(tracks), tab


def forward(cal, cache, gate, reference, target):
    ref = reference.read_bytes()
    assert digest(ref) == "5464a185ed91228601301b9adf69020b2d96fc91"
    track, tab = generate(cal, cache, gate, 1)
    compare(ref, track)
    target.mkdir(exist_ok=False)
    (target/"forward.csv").write_bytes(track)
    raw = json.dumps([[q, tab[q]] for q in sorted(tab)], separators=(",", ":")).encode()
    (target/"forecast.json").write_bytes(raw)
    print("Forecast fingerprint", sha256(raw).hexdigest())



def summarize(a, b, left, right, draws):
    print(left, "vs", right)
    for j, rival in ((1, "P"), (3, "M"), (2, "H")):
        r = a[:, j]-a[:, 0]
        s = b[:, j]-b[:, 0]
        delta = s-r
        interval = np.percentile(delta[draws].mean(axis=1), [2.5, 97.5])
        drop = (delta.sum()-delta)/(len(delta)-1)
        shift = delta.mean()/a[:, j].mean()
        print(rival+"-F first/second/shift", *(f"{v.mean():+.9f}" for v in (r, s, delta)),
              "relative to rival %", f"{100*shift:+.5f}",
              "material", bool(np.sign(r.mean()) != np.sign(s.mean()) or abs(shift) >= .01))
        print("  paired shift 95%", *(f"{z:+.9f}" for z in interval),
              "drop range", f"{min(drop):+.9f}", f"{max(drop):+.9f}",
              "date sign changes", int(sum(np.sign(r) != np.sign(s))))


def reverse(cal, cache, gate, target):
    _, a, pairs = load_inputs(cal)
    raw = (target/"forecast.json").read_bytes()
    print("Using forward forecast fingerprint", sha256(raw).hexdigest())
    b = {tuple(k): v for k, v in json.loads(raw)}
    rev, c = generate(cal, cache, gate, -1)
    compare((target/"forward.csv").read_bytes(), rev)
    expected = [q for q in pairs if q[0].startswith("AMAR705.")]
    assert len(expected) == 254
    keys = [q for q in expected if all(k in z for z in (b,c) for k in (q,minus(q)))]
    print("Original updates, forward eligible, reverse eligible, shared", len(expected),
          *(sum(q in z and minus(q) in z for q in expected) for z in (b, c)), len(keys))
    print("Excluded", sorted(set(expected)-set(keys)))
    if not keys:
        return
    dates = {q: a[q]["station_day"][3:] for q in keys}
    for q in keys:
        for k in (q, minus(q)):
            assert a[k]["station_day"] == b[k]["station_day"] == c[k]["station_day"]
    days = sorted(set(dates.values()))
    print("Files and calendar dates", len({q[0] for q in keys}), len(days))
    assert len(days) > 1
    series = {}
    for tag, table in (("printed", a), ("forward", b), ("reverse", c)):
        view = daily({q: score(table[q], table[minus(q)]) for q in keys}, dates)
        series[tag] = np.array([view[day] for day in days], float)
        print(tag, "MSE F P H M", *(f"{x:.9f}" for x in series[tag].mean(axis=0)))
    boot = np.random.default_rng(4314254).integers(len(days), size=(20000, len(days)))
    for left, right in (("printed", "forward"), ("printed", "reverse"), ("forward", "reverse")):
        summarize(series[left], series[right], left, right, boot)
    print("By date, projected minus fresh")
    for k, day in enumerate(days):
        print(day, *(f"{e[k,1]-e[k,0]:+.9f}" for e in series.values()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1] == "forward":
        forward(*(Path(s) for s in sys.argv[2:]))
    elif sys.argv[1] == "reverse":
        reverse(*(Path(s) for s in sys.argv[2:]))
    else:
        raise ValueError(sys.argv[1])
