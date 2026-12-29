"""Reconstruct the comparison in SeiOkami's #4946 from the pinned Burslem et al. extracts."""
import csv
import gzip
import hashlib
import io
import subprocess
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from fractions import Fraction
from statistics import median

TREE = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/dc-blackfish-audit/extract/"
TAGS = """sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a
sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a sw16_126a sw16_130a
sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a
sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a""".split()
BLOCKS = ["sw05_199a sw05_199b sw05_199c", "sw16_134a sw16_134b sw16_135a sw16_136a",
          "sw17_182a sw17_182b", "sw17_186a sw17_186b"]
MIN = 60000
EDGE = 250


def read(suffix, digest):
    raw = subprocess.check_output(["git", "show", TREE + "s2648r_" + suffix + ".csv.gz"])
    assert hashlib.sha256(raw).hexdigest() == digest
    for r in csv.DictReader(io.StringIO(gzip.decompress(raw).decode("utf-8"))):
        if r["ind"] in TAGS:
            yield r["ind"], r


def numeric(field, time=True):
    try:
        x = Decimal(field)
    except InvalidOperation:
        return None
    if x.is_finite():
        return int((x * 1000).to_integral_value(ROUND_HALF_EVEN)) if time else x


def load():
    events, cells = defaultdict(list), defaultdict(list)
    for i, (tag, r) in enumerate(read("audit_rc_buzz",
            "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"), 1):
        if r["label"] in ("BUZZ", "RC"):
            events[tag].append((i, r["label"], numeric(r["sfromtot"]),
                                numeric(r["duration"]), numeric(r["GMTtime"])))
    for tag, r in read("mtabs_c2b",
            "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"):
        cells[tag].append((numeric(r["sfromtot"]), numeric(r["nBUZZ"], False)))
    # Union deployments via shared possible UTC days, then the prespecified blocks.
    assert len(events.keys() & cells.keys()) == 18
    days = {}
    for tag in sorted(events.keys() & cells.keys()):
        assert all(t is not None and t >= 0 for _, _, t, _, _ in events[tag])
        offsets = [g - t for _, _, t, _, g in events[tag] if g is not None]
        zero = median(offsets)
        assert all(abs(v - zero) <= 1000 for v in offsets)
        times = [t for t, _ in cells[tag] if t is not None]
        days[tag] = set(range(int((zero + min(times) - 1000) // 86400000),
                              int((zero + max(times) + MIN + 1000) // 86400000) + 1))
    group = {k: (k,) for k in days}
    for a in days:
        for b in days:
            if days[a] & days[b] or any({a, b} <= set(s.split()) for s in BLOCKS):
                merged = tuple(sorted(set(group[a] + group[b])))
                for k in merged:
                    group[k] = merged
    return events, cells, group


def intervals(spans):
    out = []
    for a, b in sorted(spans):
        if b <= a:
            continue
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(b, out[-1][1]))
        else:
            out.append((a, b))
    return out


def classify(events, cells):
    bad = [s for _, _, s, d, _ in events if not d or d < 0]
    buzz = sorted((s, i, d) for i, l, s, d, _ in events if l == "BUZZ")
    starts = [s for s, _, _ in buzz]
    # A sweep identifies times with at least two positive-duration buzzes.
    change = Counter()
    for t, _, d in buzz:
        if d and d > 0:
            change[t] += 1
            change[t+d] -= 1
    overlaps, active, prev = [], 0, 0
    for t in sorted(change):
        if active >= 2:
            overlaps.append((prev, t))
        active += change[t]
        prev = t
    ties = [t for t, n in Counter(starts).items() if n > 1]
    rc = {z: intervals((s-z, s+d+z) for _, l, s, d, _ in events if l == "RC" and d and d > 0)
          for z in (0, -EDGE, EDGE)}
    grid = sorted(t for t, _ in cells if t is not None)
    agree = {s: n == bisect_left(starts, s + MIN) - bisect_left(starts, s)
             for s, n in cells if s is not None}

    def one(t, i, d):
        if not d or d < 0:
            return "anchor duration"
        e, h, stop = t+d, t+d+MIN, t+d+MIN+EDGE
        if bad and min(bad) < stop:
            return "event duration"
        if any(t <= v < stop for v in ties) or any(a < stop and b > t for a, b in overlaps):
            return "buzz collision"
        times = grid[bisect_right(grid, t-MIN):bisect_left(grid, stop)]
        if not times or times[0] > t or times != list(range(times[0], stop, MIN)):
            return "minute coverage"
        j = bisect_left(starts, e)
        u = min(h, starts[j]) if j < len(starts) else h
        stable = all(idx == i or min(abs(t0-e), abs(t0-h)) > EDGE for t0, idx, _ in buzz)
        length = [sum(max(0, min(u+z, b) - max(e-z, a)) for a, b in rc[z])
                  for z in (0, -EDGE, EDGE)]
        assert length[1] <= length[0] <= length[2]
        return all(agree[s] for s in times), u == h, stable, *length
    return {i: one(s, i, d) for s, i, d in buzz}


def outcome(value, strict):
    if isinstance(value, str):
        return value
    count_ok, yes, stable, nominal, lo, hi = value
    if strict and not count_ok:
        return "count mismatch"
    if not stable or lo < 5000 <= hi:
        return "uncertain"
    if yes and hi < 5000:
        return "FP"
    if not yes and lo >= 5000:
        return "FN"
    return "correct"


def table(rows, strict):
    return Counter(outcome(v, strict) for v in rows)


def totals(c):
    certain = c["FP"] + c["FN"]
    return sum(c.values()), certain+c["correct"]+c["uncertain"], certain, c["uncertain"]


def mean(seq):
    seq = list(seq)
    return sum(seq) / len(seq)


def main():
    ev, cells, group = load()
    print("Absent:", " ".join(sorted(set(TAGS)-group.keys())))
    rows = defaultdict(list)
    for tag, key in group.items():
        rows[key].extend(classify(ev[tag], cells[tag]).values())
    all_rows = sum(rows.values(), [])
    raw = Counter(v for v in all_rows if isinstance(v, str))
    print("Anchors", len(all_rows), "exclusions", sorted(raw.items()))
    assert len(all_rows) == 2663 and raw == {"anchor duration": 1, "event duration": 1732,
                                              "buzz collision": 12, "minute coverage": 111}
    for strict in (True, False):
        matrix = Counter((int(v[1]), int(v[3] >= 5000)) for v in all_rows
                         if isinstance(v, tuple) and (v[0] or not strict))
        groups = {k: totals(table(v, strict)) for k, v in rows.items()}
        used = {k: v for k, v in groups.items() if v[1]}
        top = max(used, key=lambda k: used[k][1])
        c = table(all_rows, strict)
        _, m, d, u = totals(c)
        rates = [mean(Fraction(v[2]+z*v[3], v[1]) for v in used.values()) for z in (0, 1)]
        drop = mean(Fraction(v[2], v[1]) for k, v in used.items() if k != top)
        fmt = lambda x: f"{float(x):.2%}"
        print("strict" if strict else "relaxed", "eligible groups", len(used), "covered", m,
              "nominal table", [matrix[x,y] for x in (0,1) for y in (0,1)])
        print("  definite FN FP", c["FN"], c["FP"], "uncertain", u,
              "range", d, d+u, *map(fmt, rates), "omit", ",".join(top), fmt(drop))
        if strict:
            assert (m, d, d+u, len(used), used[top][1]) == (676, 277, 296, 13, 220)
            assert (c["FN"], c["FP"], c["count mismatch"]) == (245, 32, 131)
            assert [matrix[x,y] for x in (0,1) for y in (0,1)] == [34, 256, 32, 354]
            assert list(map(fmt, rates + [drop])) == ["35.05%", "38.20%", "34.45%"]
        else:
            assert (m, d, d+u) == (807, 319, 342)
            assert list(map(fmt, rates)) == ["34.36%", "37.93%"]
    print("Reference totals reproduced.")


if __name__ == "__main__":
    main()
