"""Exact limits on a compulsory update with latency shared at different scales."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"experiments"))
import lat_verify

RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BOUNDS = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
REGISTER = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


def table(f, pin):
    raw = f.read_bytes()
    assert pin in (sha256(raw).hexdigest(), sha256(raw.replace(b"\r\n", b"\n")).hexdigest())
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def num(v):
    try:
        return Q(v)
    except (ValueError, TypeError, ZeroDivisionError):
        return None


def ms(v):
    x = num(v)
    return x*1000 if x is not None else None


def screen(a, b, linked):
    if a["line"] in linked or b["line"] in linked:
        return "linked"
    trains, gaps = [], []
    for r in (a, b):
        train = [r["start"]]
        intervals = []
        for i in range(1, int(num(r["nClicks"]))):
            v = ms(r.get("ICI%d" % i))
            if v is None or v < 15:
                return "incomplete_or_short"
            train.append(train[-1]+v)
            intervals.append(v)
        trains.append(train)
        gaps.append(intervals)
    if any(abs(l-r) <= 2 for l in trains[0] for r in trains[1]):
        return "overlap"
    if min(map(len, gaps)) >= 2 and all(abs(l-r) <= 2 for l, r in zip(gaps[0][:2], gaps[1][:2])):
        return "parallel"
    return "pass"


def build(path, show=False):
    bounds = defaultdict(list)
    for row in table(ROOT/"experiments/behaviour-labels/deployments.csv", BOUNDS):
        key = row["tag"]
        bounds[key[:2]+key[-4:]].append((key[2:8], ms(row["on_whale_s"]), ms(row["off_whale_s"])))
    linked = set()
    for row in table(ROOT/"tools/coda-pairs.csv", REGISTER):
        if row["table"] == "S19A":
            linked.update([int(row["line"]), int(row["other_line"])])
    raw = table(path, RETAG)
    groups, multiplicity = defaultdict(list), Counter()
    for line, row in enumerate(raw, 2):
        row["line"] = line
        row["start"] = ms(row["TsTo"])
        key = row["Tag"], row["REC"], row["Bout"]
        multiplicity[row["Tag"], row["start"]] += 1
        if all(v.strip() for v in key):
            groups[key].append(row)
    omitted, filtered, records, used = Counter(), Counter(), [], set()
    for (tag, _, _), group in groups.items():
        if len(bounds[tag]) != 1 or any(r["start"] is None for r in group):
            omitted["bad_group"] += len(group)-1
            continue
        date, lo, hi = bounds[tag][0]
        group.sort(key=lambda row: (row["start"], row["line"]))
        for a, b in zip(group, group[1:]):
            if any(multiplicity[tag, r["start"]] != 1 for r in (a, b)):
                omitted["tied"] += 1
                continue
            if (num(a["Focal"]), num(b["Focal"])) != (0, 1):
                omitted["role"] += 1
                continue
            counts = [num(r["nClicks"]) for r in (a, b)]
            x, y = ms(a["ICI1"]), ms(b["ICI1"])
            if any(c is None or c.denominator != 1 or c < 2 for c in counts) or not x or not y or min(x, y) <= 0:
                omitted["interval"] += 1
                continue
            A, B = a["start"], b["start"]
            if min(A, B) < lo or max(A+x, B+y) > hi:
                omitted["off"] += 1
                continue
            d = B-A
            if not 0 < d < x:
                omitted["order"] += 1
                continue
            assert not {a["line"], b["line"]} & used
            used.update([a["line"], b["line"]])
            why = screen(a, b, linked)
            filtered[why] += 1
            records.append((date, tag, d, (B+y)-(A+x), min(d, x-d, x, y), why == "pass"))
    if show:
        print("rows", len(raw), "groups", len(groups), "adjacencies", sum(len(g)-1 for g in groups.values()))
        print("excluded", sorted(omitted.items()))
        print("nominated", len(records), "unique lines", len(used), "dates", len(set(r[0] for r in records)),
              "tags", len(set(r[1] for r in records)))
        print("restriction", sorted(filtered.items()))
    return records


def keep(rows, e, restricted):
    return [row for row in rows if row[4] > 2*e and (not restricted or row[5])]


def intervals(pairs, e, T, b):
    # Each constraint forbids (s,r]. A negative sentinel suffices when b=1.
    result = []
    for d, D in pairs:
        low, high, r = d-2*e, D+2*e, min(T, D-2*e)
        if r < 0 or high >= low:
            continue
        s = (high-b*low)/(1-b) if b < 1 else Q(-1)
        if s < r:
            result.append((s, r))
    return result


def optimize(pairs, e, T, b):
    bad = intervals(pairs, e, T, b)
    # Before the next open left edge, violations can only disappear.
    points = {Q(0), T} | {s for s, _ in bad if 0 <= s <= T}
    count = min(sum(l < t <= r for l, r in bad) for t in points)

    def ceiling(t, right):
        active = [Q(1)]
        for d, D in pairs:
            stop = D-2*e
            if stop < t or (right and stop == t) or D+2*e >= d-2*e:
                continue
            active.append((D+2*e-t)/(d-2*e-t))
        return min(active)

    # Each active ratio decreases with t. A release is too late at equality.
    value = ceiling(Q(0), False)
    jumps = {D-2*e for d, D in pairs if 0 <= D-2*e < T}
    cap = max([value]+[ceiling(z, True) for z in jumps])
    out = count, cap, (value == cap or cap == 1)
    assert out == lat_verify.verify(pairs, e, T, b), out
    return out


def anchor(rows):
    for restricted in (False, True):
        sample = keep(rows, 1, restricted)
        pairs = [(r[2], r[3]) for r in sample]
        n, top, attained = optimize(pairs, 1, 50, Q(3, 10))
        print("restricted" if restricted else "primary", "retained", len(sample),
              "dates", len(set(r[0] for r in sample)), "tags", len(set(r[1] for r in sample)))
        print("  b=.30 forced", n, "common cap", top, "%.8f" % float(top), "attained", attained)
        assert n == 0 and abs(top-Q(388, 1000)) <= Q(2, 1000)
    print("Pins, line disjointness, independent common limits and published benchmark passed.")


HALF = Q(1, 2)


def smallest_cover(pairs, e, T):
    spans = intervals(pairs, e, T, HALF)
    choices = [r for l, r in spans if l < 0 <= r]
    assert choices
    end, n = max(choices), 1
    while end < T:
        # The current endpoint is covered, so strict left edges there can follow.
        end = max(r for l, r in spans if l <= end < r)
        n += 1
    # Cross-check the one- and two-row statements directly.
    assert (n == 1) == any(l < 0 and r >= T for l, r in spans)
    assert (n <= 2) == any(l < 0 and r >= u and v >= T
                           for l, r in spans for u, v in spans)
    return n


def summarize(rows, idx, e, T):
    groups = defaultdict(list)
    tagdays, losses, covers = {}, Counter(), []
    for i, row in enumerate(rows):
        key = [None, row[0], row[1], i][idx]
        groups[key].append((row[2], row[3]))
        if idx == 2:
            assert tagdays.setdefault(key, row[0]) == row[0]
    results = []
    for key, pairs in groups.items():
        n, cap, attained = optimize(pairs, e, T, HALF)
        assert bool(n) == (cap < HALF or (cap == HALF and not attained))
        results.append((n, cap, attained))
        if idx == 2 and n:
            losses[tagdays[key]] += n
            covers.append(smallest_cover(pairs, e, T))
    total = sum(n for n, _, _ in results)
    blocked = sum(n > 0 for n, _, _ in results)
    top, inclusive = min((u, hit) for _, u, hit in results)
    if idx == 2:
        assert total == sum(losses.values())
        left = [total-losses[date] for date in set(tagdays.values())]
        diag = (len(losses), min(left), max(left), sorted(covers))
    else:
        diag = None
    return total, blocked, len(results), top, inclusive, diag


def evaluate(rows, e, T):
    result = [summarize(rows, idx, e, T) for idx in range(4)]
    for a, b in zip(result, result[1:]):
        assert a[0] >= b[0] and a[3:5] <= b[3:5]
    return result


def grouped(rows):
    for restricted in (False, True):
        panel = keep(rows, 1, restricted)
        print("restricted" if restricted else "primary", "n", len(panel), "e=1 ms, T=50 ms, b=1/2")
        for name, (forced, bad, ng, top, hit, detail) in zip(
                ("all", "date", "tag", "pair"), evaluate(panel, 1, 50)):
            print(" ", name, "forced", forced, f"incompatible {bad}/{ng}",
                  "cap", top, "%.8f" % float(top), "attained", hit)
            if detail:
                print("    failing dates %d leave-one-date %d..%d minimum covers %s" % detail)
    print("Independent endpoint counts, sharp caps and nested-group checks passed.")


def stress(rows):
    print("Grouped forced counts in order all/date/tag/pair. Cap is for one latency per tag.")
    for restricted in (False, True):
        print("restricted" if restricted else "primary")
        for margin, e, T in [(0, 0, 50), (2, 1, 50), (2, 2, 50), (5, 1, 50), (5, 5, 50), (1, 1, 100)]:
            panel = keep(rows, margin, restricted)
            results = evaluate(panel, e, T)
            tag = results[2]
            print(" margin", margin, "e", e, "T", T, "n", len(panel),
                  "forced", "/".join(str(r[0]) for r in results),
                  "tag cap %.8f" % float(tag[3]), "attained", tag[4],
                  "dates %d deletion %d..%d covers %s" % tag[5])
    print("Every group independently verified including endpoint equality.")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("mode", choices=("anchor", "grouped", "stress"))
    args.add_argument("source", type=Path)
    opt = args.parse_args()
    globals()[opt.mode](build(opt.source, opt.mode == "anchor"))
