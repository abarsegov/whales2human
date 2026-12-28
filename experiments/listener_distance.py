"""NFM. Sensitivity of raw listener contrasts to range selection and shared coda."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
from itertools import accumulate
import math
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfm_verify import binary_extrema, match

MANIFEST = "e0d4e89a3c0abd16d5a9a09c493a046eb482b3ae"
FILES = {
    "near.csv": "trees/caller-place/experiments/caller-place/near.csv",
    "rows.csv": "trees/coda-answer/experiments/coda-answer/rows.csv",
    "score-listeners.csv": "trees/coda-answer/experiments/coda-answer/score-listeners.csv",
    "split.txt": "split.txt",
}
LABELS = ("near", "far", "no_match", "unknown")
EPS = math.sqrt(2) * .05


def read(folder):
    src = (folder / "SHA256").read_bytes()
    if hashlib.sha1(b"blob %d\0" % len(src) + src).hexdigest() != MANIFEST:
        raise ValueError("Check the source manifest and line endings")
    pins = {line[66:]: line[:64] for line in src.decode().splitlines() if line}
    data = {}
    for name, path in FILES.items():
        payload = (folder / name).read_bytes()
        if hashlib.sha256(payload).hexdigest() != pins[path]:
            raise ValueError(f"Digest mismatch for {name}")
        if name.endswith(".csv"):
            data[name] = list(csv.DictReader(payload.decode().splitlines()))
    return data


def key(r):
    return (r["recorder"], r["recording"], Decimal(r["first"]))


def dates(table):
    asked = {key(r) for r in table if not r["out"]}
    out, prev, group = {}, None, 0
    for rec in sorted({k[1] for k in asked}):
        now = datetime.strptime(rec[:8], "%Y%m%d")
        if prev is not None and (now-prev).days > 2:
            group += 1
        out[rec] = group
        prev = now
    return asked, out


def vector(b, h):
    b, h = map(math.radians, (b, h))
    return (math.cos(b)*math.cos(h), math.sin(b)*math.cos(h), math.sin(h))


def nearest(b, h, candidates):
    v = vector(b, h)
    angles = []
    for i, x, y in candidates:
        dot = sum(a*c for a, c in zip(v, vector(x, y)))
        angles.append((math.degrees(math.acos(max(-1., min(1., dot)))), i))
    angles.sort()
    first, winner = angles[0] if angles else (math.inf, None)
    other = angles[1][0] if len(angles) > 1 else math.inf
    if first >= 6:
        winner = None
        ambiguous = first <= 6+EPS
    else:
        ambiguous = first+EPS >= 6 or other-first <= 2*EPS
    assert match(b, h, candidates) == winner, "Two angular implementations disagree"
    return winner, ambiguous


def assemble(data):
    asked, enc = dates(data["rows.csv"])
    lookup = defaultdict(list)
    groups = {}
    for r in data["near.csv"]:
        k, i = key(r), int(r["whale"])
        assert (k, i) not in groups
        lookup[k].append((i, float(r["bearing"]), float(r["height"])))
        groups[k, i] = 3 if not r["apart"] else int(float(r["apart"]) >= 2000)
    rows = []
    for r in data["score-listeners.csv"]:
        if r["window"] != "coda":
            continue
        k = key(r)
        assert k in asked
        winner, amb = nearest(float(r["bearing"]), float(r["height"]), lookup[k])
        group = 2 if winner is None else groups[k, winner]
        loud = abs(float(r["loudness"])) if r["loudness"] else None
        rows.append(dict(call=k, encounter=enc[k[1]], group=group, amb=amb,
                         gap=int(float(r["silence"]) > 0), loud=loud))
    return rows


def check(rows, show):
    if show:
        print("Manifest and four SHA256 checks pass. Dot product and haversine agree.")
        print("Order:", *LABELS)
    for q, ref, support in (("gap", [100,126,166,10], [11,10]),
                            ("loud", [93,118,144,9], [10,10])):
        obs = [r for r in rows if r[q] is not None]
        assert len(obs) == sum(ref)
        uncertain = [r for r in obs if r["amb"]]
        certain = [r for r in obs if not r["amb"]]
        counts = [sum(r["group"] == j for r in obs) for j in range(4)]
        active = lambda subset, j: {r["encounter"] for r in subset if r["group"] == j}
        occ = [len(active(obs, j)) for j in range(2)]
        if show:
            print(q, "n", len(obs), "calls", len({r["call"] for r in obs}),
                  "encounters", len({r["encounter"] for r in obs}))
            print("printed", counts, "source", ref, "encounters", occ, "source", support)
            print("angle flags by group", [sum(r["group"] == j for r in uncertain)
                                           for j in range(4)], "total", len(uncertain))
        for j in range(4):
            lower = sum(r["group"] == j for r in certain)
            assert lower <= ref[j] <= lower + len(uncertain)
        for j in range(2):
            firm = active(certain, j)
            assert len(firm) <= support[j] <= len(firm | {r["encounter"] for r in uncertain})
        if show:
            print("exact counts and encounter support", counts == ref and occ == support)


def by_group(rows, q, robust):
    values = [[] for _ in LABELS]
    for r in rows:
        if r[q] is not None:
            j = 2 if robust and r["amb"] else r["group"]
            values[j].append(r[q])
    return values

def bounds(rows, q, robust=False):
    near, far, unmatched, unknown = by_group(rows, q, robust)
    missing = unmatched + unknown
    a, b, n = map(len, (near, far, missing))
    k0 = (2*n*a + a+b) // (2*(a+b))
    scale = 100 if q == "gap" else 1
    print(q, "angle flags free" if robust else "nominal", "units", "pp" if scale == 100 else "dB")
    print("counts near far missing", a, b, n, "means",
          *(f"{scale*mean(x):.4f}" for x in (near, far, missing)))
    print(f"complete contrast {scale*(mean(near)-mean(far)):+.4f}")
    x, y, total = map(math.fsum, (near, far, missing))
    low = list(accumulate(sorted(missing), initial=0))
    high = list(accumulate(sorted(missing, reverse=True), initial=0))

    def delta(k, hits):
        return (x+hits)/(a+k) - (y+total-hits)/(b+n-k)

    ends = []
    for k in range(n+1):
        pair = delta(k, low[k]), delta(k, high[k])
        if q == "gap":
            exact = binary_extrema(near, far, missing, k)
            assert max(abs(i-j) for i,j in zip(pair, exact)) < 1e-12
        ends.append(pair)
    print(f"all assignments [{scale*min(v[0] for v in ends):+.4f}, "
          f"{scale*max(v[1] for v in ends):+.4f}]")
    print(f"fixed k {k0}/{n} [{scale*ends[k0][0]:+.4f}, {scale*ends[k0][1]:+.4f}]")
    if q == "gap":
        hits = range(int(low[k0]), int(high[k0])+1)
        first = next((j for j in hits if delta(k0,j) > 1e-12), None)
        last = next((j for j in reversed(hits) if delta(k0,j) < -1e-12), None)
        print("independent bounds agree for all k, gaps among missing", int(total))
        print("gaps assigned near feasible", hits[0], hits[-1],
              "last negative", last, "first positive", first)


def paired(rows, q, stable):
    pairs = defaultdict(lambda: [[], []])
    for r in rows:
        if r[q] is not None and r["group"] < 2 and not (stable and r["amb"]):
            pairs[(r["encounter"], r["call"])][r["group"]].append(r[q])
    scale = 100 if q == "gap" else 1
    obs = [(e, scale*(mean(a)-mean(b))) for (e, _), (a, b) in pairs.items() if a and b]
    counts = Counter(e for e, _ in obs)
    print(q, "stable" if stable else "nominal", "mixed calls", len(obs),
          "encounters", len(counts), "units", "pp" if q == "gap" else "dB")
    if not obs:
        print("no within-call support")
        return
    diff = mean(x for _, x in obs)
    print(f"mean {diff:+.4f} signs +/0/-", sum(x > 1e-12 for _, x in obs),
          sum(abs(x) <= 1e-12 for _, x in obs), sum(x < -1e-12 for _, x in obs))
    if q == "gap":
        print(f"largest encounter {max(counts.values())}/{len(obs)}")
        if len(counts) >= 2:
            loo = [mean(x for e, x in obs if e != drop) for drop in counts]
            print(f"omit encounter {min(loo):+.4f} to {max(loo):+.4f}")
    if len(obs) < 10 or len(counts) < 5:
        print("below support floor, descriptive only")


def main(mode, folder):
    rows = assemble(read(folder))
    check(rows, mode == "join")
    if mode == "bounds":
        bounds(rows, "gap")
        bounds(rows, "gap", True)
        bounds(rows, "loud")
    elif mode == "paired":
        for q in ("gap", "loud"):
            for stable in (False, True):
                paired(rows, q, stable)
    elif mode != "join":
        raise ValueError("Choose join, bounds or paired")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
