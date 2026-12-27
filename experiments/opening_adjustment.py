"""Opening adjustments in the published #4009 forecast. Aggregate output only."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction as F
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import lcm
from pathlib import Path
import sys


if not __debug__:
    raise RuntimeError("Run with assertions enabled")
ROOT = Path(__file__).resolve().parent
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BLOCK = dict(zip("106 114 119 061 078 085 090 091 097 100 103 115 133 134".split(),
                 ("20140416 20140424 20140429 20150302 20150319 20150326 20150331 "
                  "20150331 20150407 20150410 20160412 20160424 20160512 20160513").split()))
S = 10**6


def us(raw):
    try:
        return round(Decimal(raw) * S)
    except (InvalidOperation, ValueError, TypeError, OverflowError):
        return -1


def sign(x):
    return (x > 0) - (x < 0)


@dataclass(frozen=True)
class Mark:
    key: int
    onset: int
    first: int
    second: int

    def valid(self, lo, hi):
        return lo <= self.first <= hi and lo <= self.second <= hi

    @property
    def span(self):
        return self.first + self.second

    @property
    def third(self):
        return self.onset + self.span

    @property
    def x(self):
        return self.first - self.second


@dataclass(frozen=True)
class Case:
    block: str
    issue: int
    key: int
    endpoint: int
    x: int
    prior_sign: int
    previous: int
    following: int
    y: int                 # previous B minus next B, in half-microseconds
    copy_error: int


def read_cases(path):
    assert sha256(path.read_bytes()).hexdigest() == SOURCE
    tracks = defaultdict(lambda: ([], []))
    with path.open(encoding="utf-8-sig", newline="") as f:
        for k, row in enumerate(csv.DictReader(f), 2):
            tag, role = row["Tag"], us(row["Focal"])
            start, n = us(row["TsTo"]), us(row["nClicks"])
            if len(tag) != 6 or tag[:2] != "sw" or tag[2:5] not in BLOCK:
                continue
            if role not in (0, S) or start < 0:
                continue
            gaps = (us(row["ICI1"]), us(row["ICI2"])) if n >= 3*S and n % S == 0 else (-1, -1)
            tracks[tag][role // S].append(Mark(k, start, *gaps))
    issues, ready, cases = Counter(), Counter(), []
    for tag, (other, own) in tracks.items():
        block = BLOCK[tag[2:5]]
        cues = sorted((a for a in other if a.valid(25000, 500000)),
                      key=lambda a: (a.third, a.key))
        counts = Counter(b.onset for b in own)
        for i, a in enumerate(cues):
            issues[block] += 1
            before = max((b for b in own if b.onset <= a.third),
                         key=lambda b: b.onset, default=None)
            if before is None or counts[before.onset] != 1:
                continue
            if not a.onset - 60*S <= before.onset < a.onset:
                continue
            if not before.valid(2001, S) or before.third > a.onset:
                continue
            ready[block] += 1
            after = min((b for b in own if a.third < b.onset <= a.third + S),
                        key=lambda b: b.onset, default=None)
            if after is None or counts[after.onset] != 1 or not after.valid(2001, S):
                continue
            cases.append(Case(block, a.third, a.key, after.key, a.x, sign(before.x),
                              sign(cues[i-1].x), sign(cues[(i+1) % len(cues)].x),
                              before.span - after.span, abs(after.span - a.span)))
    assert (sum(issues.values()), sum(ready.values()), len(cases),
            len({c.endpoint for c in cases})) == (2283, 907, 136, 134)
    with (ROOT / "return-forecast/results/folds.csv").open(encoding="utf-8-sig") as f:
        published = {r["held"]: r for r in csv.DictReader(f) if r["release"] == "S19A"}
    assert set(published) == set(BLOCK.values())
    for block, row in published.items():
        rows = [c for c in cases if c.block == block]
        assert int(row["issued_with_history"]) == ready[block]
        assert len(rows) == int(row["cases"])
        if rows:
            for col, total in (("repeat_mae", sum(abs(c.y) for c in rows)),
                               ("copy_mae", sum(c.copy_error for c in rows))):
                assert abs(F(total, len(rows) * 2000) - F(row[col])) <= F(1, 10**9)
    return cases


def first_only(cases):
    first = {}
    for c in sorted(cases, key=lambda item: (item.issue, item.key)):
        first.setdefault(c.endpoint, c)
    return list(first.values())


def weighted(cases):
    counts = Counter(c.block for c in cases)
    base = lcm(*counts.values())
    return [(c, base // counts[c.block]) for c in cases]


def roster(cases):
    print("S19A verified. Issues 2283, with history 907, scored", len(cases),
          "distinct targets", len(first_only(cases)))
    print("All 13 published block counts and 10 nonempty pairs of MAEs match within 1e-9 ms.")
    rows = weighted(cases)
    size = sum(w for c, w in rows) * 2000
    print("Repeat / copy, ms:", *(f"{s / size:.6f}" for s in (
        sum(w * abs(c.y) for c, w in rows), sum(w * c.copy_error for c, w in rows))))


def median(pairs):
    """Weighted median interval midpoint. Empty training cells predict no change."""
    pairs = sorted(pairs)
    if not pairs:
        return F(0)
    total = sum(w for _, w in pairs)
    running = 0
    for i, (y, w) in enumerate(pairs):
        running += w
        if 2 * running == total:
            return F(y + pairs[i+1][0], 2)
        if 2 * running > total:
            return F(y)
    raise AssertionError


def tables(rows, key):
    groups = defaultdict(list)
    for c, w in rows:
        groups[key(c)].append((c.y, w))
    return {k: median(v) for k, v in groups.items()}


def cell_loss(rows, key, verify):
    fits = tables(rows, key)
    total = sum(w * abs(c.y - fits[key(c)]) for c, w in rows)
    cells = defaultdict(list)
    for c, w in rows:
        cells[key(c)].append((0, c.y, w))
    assert total == sum(verify.loss(g) for g in cells.values())
    return total


def ordered(rows, increasing, verify):
    """Dynamic program over raw gap differences and unique response levels."""
    levels = sorted({c.y for c, _ in rows})
    groups = defaultdict(list)
    for c, w in rows:
        groups[c.x].append((c.y, w))
    costs = [0] * len(levels)
    for x in sorted(groups, reverse=not increasing):
        best = costs[0]
        for j, value in enumerate(levels):
            best = min(best, costs[j])
            costs[j] = best + sum(w * abs(value - y) for y, w in groups[x])
    result = min(costs)
    assert result == verify.loss([(c.x, c.y, w) for c, w in rows], increasing)
    return result


def samples(cases):
    yield "full", cases
    yield "first", first_only(cases)
    for block in sorted({c.block for c in cases}):
        yield "omit_" + block, [c for c in cases if c.block != block]


def gains(losses, scale):
    return " ".join(f"{float((losses[0] - v) / scale):.6f}" for v in losses[1:])


def bounds(cases):
    spec = spec_from_file_location("op_verify", ROOT / "op_verify.py")
    verify = module_from_spec(spec)
    spec.loader.exec_module(verify)
    print("Retrospective best errors. All bounds agree with independent threshold cuts.")
    print("sample n repeat_MAE_ms then gains_ms: constant sign increasing decreasing "
          "sign_by_Bsign best_order_vs_constant")
    for label, subset in samples(cases):
        rows = weighted(subset)
        scale = 2000 * sum(w for _, w in rows)
        base = sum(w * abs(c.y) for c, w in rows)
        const = cell_loss(rows, lambda c: 0, verify)
        signed = cell_loss(rows, lambda c: sign(c.x), verify)
        inc, dec = (ordered(rows, d, verify) for d in (True, False))
        split = cell_loss(rows, lambda c: (sign(c.x), c.prior_sign), verify)
        assert min(inc, dec) <= const <= base and split <= signed <= const
        print(label, len(rows), f"{base / scale:.6f}",
              gains([base, const, signed, inc, dec, split], scale),
              f"{float((const - min(inc, dec)) / scale):.6f}")



def held_out(cases):
    print("Date-balanced gains vs repetition (ms), positive reduces error.")
    print("sample n repeat_MAE_ms constant current previous following")
    keys = [lambda c: 0, lambda c: sign(c.x), lambda c: c.previous, lambda c: c.following]
    positive = []
    for label, subset in samples(cases):
        scores = [F(0)] * 5
        blocks = sorted({c.block for c in subset})
        for held in blocks:
            train = weighted([c for c in subset if c.block != held])
            assert all(c.block != held for c, _ in train)
            fits = [tables(train, key) for key in keys]
            test = [c for c in subset if c.block == held]
            guesses = [[0] + [model.get(key(c), 0) for model, key in zip(fits, keys)]
                       for c in test]
            for c, predictions in zip(test, guesses):
                for i, prediction in enumerate(predictions):
                    scores[i] += F(abs(c.y - prediction), 2000 * len(test) * len(blocks))
        print(label, len(subset), f"{float(scores[0]):.6f}", gains(scores, 1))
        if label == "full":
            passes = scores[0] - scores[2] >= 5 and scores[2] < min(scores[1], *scores[3:])
        else:
            positive.append(scores[0] > scores[2])
    print("5 ms and control screen on full set:", passes)
    print("Positive on first issue only:", positive[0])
    print("Positive after date omission:", sum(positive[1:]), "of", len(positive) - 1)
    print("Historical candidate:", passes and all(positive))



if __name__ == "__main__":
    _, filename, mode = sys.argv
    data = read_cases(Path(filename))
    if mode == "roster":
        roster(data)
    elif mode == "bounds":
        bounds(data)
    elif mode == "forecast":
        held_out(data)
    else:
        raise SystemExit("Choose roster, bounds or forecast")
