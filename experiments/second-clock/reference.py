"""Source audit and independent reference gate for #5076."""
from collections import defaultdict
import csv
from datetime import date
from hashlib import sha1, sha256
from math import fsum, isfinite, log, sqrt
from pathlib import Path
from statistics import fmean
import sys

ROOT = Path(__file__).resolve().parents[2]
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FLAGS = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"


def table(path, pin=None, blob=False):
    buf = path.read_bytes()
    if blob:
        b = buf.replace(b"\r\n", b"\n")
        assert sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() == pin
    elif pin:
        assert sha256(buf).hexdigest() == pin
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for i, r in enumerate(reader, 2):
            assert reader.line_num == i
            yield r


def day(s):
    a, b, c = s.replace("מרץ", "03").replace("מאי", "05").split("-")
    return date(int(c), int(b), int(a)).isoformat()


def load(args):
    raw, flags = map(Path, args)
    bad = {int(r["line"]) for r in table(flags, FLAGS)}
    reg = {v[5:]: r["date"] for r in table(ROOT / "tools/encounters.csv")
           for v in r["views"].split() if v.startswith("S19A:")}
    records = {}
    for i, r in enumerate(table(raw, S19A), 2):
        r["day"] = day(r["Date"])
        assert reg[r["Tag"][2:]] == r["day"]
        r["role"] = {"1":1, "1.0":1, "0":0, "0.0":0}.get(r["Focal"])
        records[i] = r
    edges = [r for r in table(ROOT / "tools/coda-pairs.csv",
                              "e53c56648399f475e24362a5442157bb6596e90f", True)
             if r["table"] == "S19A"]
    second = set()
    for r in edges:
        i, j = int(r["line"]), int(r["other_line"])
        assert records[i]["Tag"] == r["tag"] and records[j]["Tag"] == r["other_tag"]
        second.add(int(r["click_twice"] or max(i, j)))
    assert (len(records), len(edges), len(second), len(bad)) == (3933, 461, 454, 76)
    return records, edges, second, bad


def on(r):
    return r["Tag"] != "sw106a" or float(r["TsTo"]) < 30625


def caller(r, narrow):
    if r["role"] != 1 or not on(r):
        return None
    n = float(r["nClicks"])
    if not n.is_integer() or n < 3 or (narrow and not 4 <= n <= 10):
        return None
    n = int(n)
    gaps = [float(r.get(f"ICI{i}") or "nan") for i in range(1, n)]
    dur = float(r["Duration"])
    if not all(isfinite(g) and g >= .015 for g in gaps):
        return None
    if not (dur > 0 and abs(sum(gaps) - dur) <= .010):
        return None
    return (r["day"], n, log(gaps[0]), log(fsum(gaps[1:])))


def moments(rows, count):
    pool = defaultdict(list)
    for d, n, x, y in rows:
        pool[d, n if count else 0].append((x, y))
    dx, dy = [], []
    for v in pool.values():
        a, b = map(fmean, zip(*v))
        dx.extend(x - a for x, _ in v)
        dy.extend(y - b for _, y in v)
    xx = fsum(x*x for x in dx)
    yy = fsum(y*y for y in dy)
    xy = fsum(x*y for x, y in zip(dx, dy))
    return xy / xx, xy / sqrt(xx * yy)


def check(data, verbose=True):
    records, _, second, _ = data
    rows = [v for i, r in records.items() if i not in second and (v := caller(r, True))]
    dates = sorted({v[0] for v in rows})
    if verbose:
        print("Focal keep-one reference", len(rows), "dates", len(dates))
    assert (len(rows), len(dates)) == (1200, 13)
    for count, target in [(True, (.9529, .8811)), (False, (.8769, .7583))]:
        _, r = moments(rows, count)
        base, model = [], []
        for date_out in dates:
            train = [v for v in rows if v[0] != date_out]
            slope, _ = moments(train, count)
            means = defaultdict(list)
            for _, n, x, y in train:
                means[n if count else 0].append((x, y))
            for d, n, x, y in rows:
                if d != date_out:
                    continue
                group = means[n if count else 0]
                if len(group) < 2:
                    continue
                a, b = map(fmean, zip(*group))
                base.append((y - b)**2)
                model.append((y - b - slope*(x - a))**2)
        r2 = 1 - fsum(model) / fsum(base)
        if verbose:
            print("using final count", count, "scored", len(base), f"r={r:.7f} R2={r2:.7f}")
        assert (round(r, 4), round(r2, 4)) == target
    return rows


if __name__ == "__main__":
    check(load(sys.argv[1:]))
