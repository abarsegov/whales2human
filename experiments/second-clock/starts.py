"""FL68 clock and pairing stage. Consume only deployment, row and onset."""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import json
import sys

from fl68_oracle import audit

ROOT = Path(__file__).resolve().parents[2]
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
US = 1_000_000
WIDTH = 200_000
HOUR = 3600 * US
SHIFTS = (0, -13, -7, -3, 3, 7, 13)


def read(path):
    assert sha256(path.read_bytes()).hexdigest() == S19
    with (ROOT / "tools/encounters.csv").open(encoding="utf-8-sig", newline="") as f:
        dates = {"sw"+v[5:]: row["date"] for row in csv.DictReader(f)
                 for v in row["views"].split() if v.startswith("S19A:")}
    stream = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        a, b = header.index("Tag"), header.index("TsTo")
        for uid, row in enumerate(reader, 2):
            assert reader.line_num == uid
            tag = row[a]
            t = int((Decimal(row[b])*US).to_integral_value(rounding=ROUND_HALF_EVEN))
            if tag != "sw106a" or t < 30625*US:
                stream[tag].append((t, uid))
    assert len(stream) == 23 and len({dates[t] for t in stream}) == 14
    for tag, items in stream.items():
        items.sort()
        stop = {"sw091a": 6432, "sw078c": 16346}.get(tag)
        if stop and items[0][0] < stop * US:
            stream[tag] = [v for v in items if v[0] < stop * US]
    return dates, stream


def choose(a, b):
    # Sliding set of edges for each candidate lag. IDs are physical lines.
    for k in (8, 16, 32, 64):
        if k > min(len(a), len(b)):
            break
        edges = sorted((tb-ta, i, j) for ta, i in a[:k] for tb, j in b[:k])
        live = {}
        degree = Counter()
        lo = hi = 0
        scores = []
        for shift in sorted({x[0] for x in edges}):
            while hi < len(edges) and edges[hi][0] <= shift + WIDTH:
                delta, i, j = edges[hi]
                live[i, j] = delta
                degree.update((i, j))
                hi += 1
            while edges[lo][0] < shift - WIDTH:
                delta, i, j = edges[lo]
                del live[i, j]
                degree.subtract((i, j))
                lo += 1
            residuals = [abs(v-shift) for (i,j), v in live.items() if degree[i] == degree[j] == 1]
            scores.append((-len(residuals), sum(residuals), shift))
        neg, _, off = min(scores)
        runner = max((-n for n, _, s in scores if abs(off-s) > 2*WIDTH), default=0)
        if -neg >= 4 and -neg >= runner + 2:
            return (k, off, -neg, runner)


def windows(a, b, lock):
    k, off = lock[:2]
    cut = max(a[k-1][0], b[k-1][0]-off)
    return ({i: t for t, i in a if cut < t <= cut + HOUR},
            {j: t-off for t, j in b if cut < t-off <= cut + HOUR})


def pair(left, right, shift=0):
    # Single pass. Unmatched stale starts can never be partners again.
    live = {}
    out = []
    for t, side, i in sorted([(v, 0, i) for i, v in left.items()] +
                             [(v+shift, 1, i) for i, v in right.items()]):
        live = {j: state for j, state in live.items() if state[0] >= t - WIDTH}
        choices = [(u, j) for j, (u, s) in live.items() if side != s]
        if choices:
            _, j = max(choices)
            out.append((j, i) if side else (i, j))
            del live[j]
        else:
            live[i] = (t, side)
    return tuple(out)


def assign(path):
    dates, stream = read(path)
    data = []
    log = ["tags | k anchors runner | later starts A B | links 0 -13 -7 -3 3 7 13"]
    for ta, tb in combinations(sorted(stream), 2):
        if dates[ta] != dates[tb]:
            continue
        a, b = stream[ta], stream[tb]
        lock = choose(a, b)
        if not lock:
            assert audit(a, b) is None
            log.append(f"{ta} {tb} abstain")
            continue
        left, right = windows(a, b, lock)
        links = []
        for shift in SHIFTS:
            pairs = pair(left, right, shift*US)
            assert audit(a, b, shift*US) == (*lock, pairs)
            links.append(pairs)
        data.append((ta, tb, lock, left, right, links))
        log.append(" ".join(map(str, [ta, tb, lock[0], *lock[2:], len(left), len(right),
                                     *map(len, links)])))
    totals = [sum(len(s[-1][i]) for s in data) for i in range(len(SHIFTS))]
    digest = sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    log.extend(["counts " + " ".join(map(str, totals)), "assignment sha256 " + digest])
    return data, "\n".join(log)


if __name__ == "__main__":
    print(assign(Path(sys.argv[1]))[1])
