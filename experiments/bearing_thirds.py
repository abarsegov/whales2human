"""Retrospective two-track audit. See bearing-thirds-plan.md. Python 3.12."""
import csv
import gzip
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations, groupby
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
SEASONS = {
    "2023": ("", "aeon1-nec"), "2024": ("last-", "aeon1-nec"),
    "georges2022": ("inner-", "aeon2"), "georges2023": ("sides-", "aeon2-ecs"),
    "georges2024": ("inner-", "aeon2-ecs"), "jordan2023": ("inner-", "aeon4-job"),
    "wilkinson2024": ("inner-", "aeon5-wib"), "basin2023": ("inner-", "aeon3-geb"),
}


def rows(name):
    path = ROOT / name
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def index(r):
    return r["season"], r["recording"], int(r["whale"])


def separation(x, y):
    return abs((x - y + 180) % 360 - 180)


def tracks():
    parts = defaultdict(dict)
    for r in rows("turned/parts.csv.gz"):
        if r["season"] in SEASONS and r["split"] == "time":
            k, i = index(r), int(r["part"])
            assert i not in parts[k] and int(r["clicks"]) >= 150
            parts[k][i] = r
    assert all(set(x) == {0, 1} for x in parts.values())
    pace, centres = {}, defaultdict(dict)
    for (season, (prefix, station)) in SEASONS.items():
        for tab in ("pace.csv", "tracks.csv.gz"):
            for r in rows(f"aeon/{prefix}{tab}"):
                if r["station_day"][:-8] != station or r.get("tilt", "0") != "0":
                    continue
                k = season, r["recording"], int(float(r["whale"]))
                if k not in parts:
                    continue
                if tab == "pace.csv":
                    assert k not in pace
                    pace[k] = r
                else:
                    t = int(r["second"])
                    assert t not in centres[k]
                    centres[k][t] = float(r["bearing"])
    assert parts.keys() == pace.keys() == centres.keys()
    return parts, pace, centres


def together(x, y):
    far = {t for t in x.keys() & y.keys() if separation(x[t], y[t]) > 25}
    return any(t + 30 in far and t + 60 in far for t in far)


def paired(parts, pace, centres):
    stages = {s: [] for s in ("all", "mean", "grid", "early", "late", "ordered", "selected")}
    for _, records in groupby(sorted(parts), key=lambda k: k[:2]):
        taken = False
        for a, b in combinations(records, 2):
            pair = (a, b)
            stages["all"].append(pair)
            if separation(*(float(pace[k]["bearing"]) for k in pair)) <= 25:
                continue
            stages["mean"].append(pair)
            if not together(centres[a], centres[b]):
                continue
            stages["grid"].append(pair)
            spans = [(max(int(parts[k][i]["from"]) for k in pair),
                      min(int(parts[k][i]["to"]) for k in pair)) for i in (0, 1)]
            if spans[0][1] - spans[0][0] < 1:
                continue
            stages["early"].append(pair)
            if spans[1][1] - spans[1][0] < 1:
                continue
            stages["late"].append(pair)
            if max(int(parts[k][0]["to"]) for k in pair) >= min(int(parts[k][1]["from"]) for k in pair):
                continue
            stages["ordered"].append(pair)
            if not taken:
                stages["selected"].append(pair)
                taken = True
    return stages


def peaks(row):
    return [tuple(map(float, p.split("/"))) for p in row["peaks"].split()]


def best(p):
    band = [v for v in p if 4.3 < v[0] < 9]
    if band and band[0][1] >= 12 and (len(band) == 1 or band[0][1] >= 2 * band[1][1]):
        return band[0]


def kind(p, q):
    a, b = best(p), best(q)
    if a is None or b is None:
        return "missing"
    gap = abs(a[0] - b[0])
    if gap < 0.1:
        return "same"

    def veto(s, strongest, other):
        return any(abs(x - other[0]) < .12 and y >= max(4, .15 * strongest[1]) for x, y in s)

    if gap > .3 and not veto(p, a, b) and not veto(q, b, a):
        return "different"
    return "unresolved"


def check(parts, stages):
    result = Counter(kind(peaks(parts[x][0]), peaks(parts[y][1]))
                     for a, b in stages["mean"] for x, y in ((a, b), (b, a)))
    counts = [result[t] for t in ("same", "unresolved", "different")]
    assert len(parts) == 3309 and counts == [6, 58, 92], (len(parts), result)
    return counts, result["missing"]


def support(parts, stages, anchor):
    counts, missing = anchor
    print("tracks", len(parts), "clear ordered", sum(counts), "same/unresolved/different", *counts,
          "missing ordered", missing)
    print("stage unordered_pairs recordings")
    for label, sample in stages.items():
        print(label, len(sample), len({a[:2] for a, b in sample}))
    print("selected by season", sorted(Counter(a[0] for a, b in stages["selected"]).items()))


def values(pair, parts):
    def measure(row):
        p = best(peaks(row))
        return None if p is None else round(1000 * p[0])
    return tuple(measure(parts[k][i]) for i in (0, 1) for k in pair)


def credit(v):
    if None in v:
        return None
    a, b, c, d = v
    common = (a - c) ** 2 + (b - d) ** 2
    swapped = (a - d) ** 2 + (b - c) ** 2
    return 1 if common < swapped else 0 if common > swapped else 0.5


def station(pair):
    return SEASONS[pair[0][0]][1].split("-")[0]


def day(pair, pace):
    days = {pace[k]["station_day"] for k in pair}
    d, = days
    return date.fromisoformat(d[-8:])


def week(pair, pace):
    return day(pair, pace).isocalendar()[:2]


def fmt(x):
    return "NA" if x is None else f"{x:.6f}"


def accuracy(label, sample, parts):
    marks = {p: credit(values(p, parts)) for p in sample}
    k = Counter(marks.values())
    used = {p: m for p, m in marks.items() if m is not None}
    rate = fmean(used.values()) if used else None
    print(label, len(sample), "complete", len(used), "correct/tie/wrong", k[1], k[.5], k[0], "score", fmt(rate))
    return used, rate


def primary(sample, parts, pace):
    assert [credit(v) for v in [(1, 3, 1, 3), (1, 3, 3, 1), (3, 3, 2, 6), (1, None, 2, 6)]] == [1, 0, .5, None]
    used, rate = accuracy("selected", sample, parts)
    n, m = len(sample), len(used)
    assert n
    good = sum(used.values())
    print("coverage", fmt(m / n), "fallback", fmt((good + .5 * (n - m)) / n),
          "bounds", fmt(good / n), fmt((good + n - m) / n))
    if not used:
        print("insufficient")
        return
    reverse = []
    clusters = defaultdict(list)
    for p, score in used.items():
        a, b, c, d = values(p, parts)
        reverse.append(credit((a, b, d, c)))
        assert score + reverse[-1] == 1
        clusters[week(p, pace)].append(score)
    blocks = [clusters[w] for w in sorted(clusters)]
    rng = random.Random(2788)
    boot = sorted(fmean(v for g in rng.choices(blocks, k=len(blocks)) for v in g) for _ in range(10000))
    days = len({(station(p), day(p, pace)) for p in used})
    seasons = len({p[0][0] for p in used})
    print("flipped", fmt(fmean(reverse)), "station_days", days, "seasons", seasons,
          "weeks", len(blocks), "week_interval", fmt(boot[250]), fmt(boot[9749]))
    passed = days >= 20 and seasons >= 2 and rate >= .8 and boot[250] > .5
    for site in sorted(set(map(station, sample))):
        other = [v for p, v in used.items() if station(p) != site]
        score = fmean(other) if other else None
        print("without", site, len(other), fmt(score))
        passed &= bool(other) and score > .5
    print("conditional_gate", passed, "general_gate", passed and m / n >= .5)


def stress(stages, parts):
    sample = stages["selected"]
    few = {index(r): float(r["under_0.3"]) < .05 for r in rows("turned/gaps.csv")}
    accuracy("few_short", [p for p in sample if all(few[k] for k in p)], parts)
    for s in ("ordered", "mean"):
        accuracy(s, stages[s], parts)
    complete = [v for p in sample if None not in (v := values(p, parts))]
    print("complete", len(complete), "cut_us first last both within_tracks (twice as many tracks)")
    for t in (40, 100, 150, 300):
        first = last = both = within = 0
        for a, b, c, d in complete:
            x, y = abs(a - b) <= t, abs(c - d) <= t
            first += x
            last += y
            both += x and y
            within += int(abs(a - c) <= t) + int(abs(b - d) <= t)
        print(t, first, last, both, within)


def logs(pair, pace):
    data = [pace[k][s] for s in ("early", "late") for k in pair]
    if not all(z and math.isfinite(float(z)) and float(z) > 0 for z in data):
        return None
    return tuple(map(lambda x: math.log(float(x)), data))


def losses(q, ref=None):
    a, b, x, y = q
    p, r = (b, a) if ref is None else (ref, ref)
    return fmean(((a - x)**2, (b - y)**2)), fmean(((a + .2*(p - a) - x)**2, (b + .2*(r - b) - y)**2))


def improvements(q):
    if q is None:
        return None, None
    a, b, x, y = q
    # The sum of the pace forecasts is fixed. Only their difference changes.
    u = a - b
    v = x - y
    return .16*u*u - .2*u*v, .16*u*u + .2*u*v


def validate(sample, parts, pace):
    sys.path.insert(0, str(ROOT))
    import btm_verify as alt

    alt.selftest()
    other = alt.verify(ROOT)
    assert len(other) == len(sample)
    for p in sample:
        a, b = p
        score, raw, exchanged = other[a + (b[-1],)]
        assert score == credit(values(p, parts))
        x = logs(p, pace)
        exp1, exp2 = improvements(x)
        if x is None:
            assert raw is None and exchanged is None
        else:
            l0, l1 = losses(x)
            assert max(abs((l0 - l1) - exp1), abs(exp1 - raw), abs(exp2 - exchanged)) < 1e-12
    print("independent support, assignment and both gains agree", len(other))


def sensitivity(label, sample):
    if not sample:
        print(label, 0)
        return
    n = len(sample)
    first, second = zip(*(improvements(v) for v in sample.values()))
    changes = sorted(b - a for a, b in zip(first, second))
    total = math.fsum(first)
    print(label, "n", n, "gain", fmt(total / n), "all_exchanged", fmt(fmean(second)))

    def bounds(k):
        lo = math.fsum(min(x, 0) for x in changes[:k])
        hi = math.fsum(max(x, 0) for x in changes[n-k:])
        return (total + lo) / n, (total + hi) / n

    if n <= 12:
        from itertools import product
        possibilities = [(sum(v), fmean(pair[j] for pair, j in zip(zip(first, second), v)))
                         for v in product((0, 1), repeat=n)]
        for k in range(n + 1):
            xs = [value for cnt, value in possibilities if cnt <= k]
            assert max(abs(a - b) for a, b in zip(bounds(k), (min(xs), max(xs)))) < 1e-12
    for k in sorted({1, n // 20, n // 10, n}):
        print("  up_to", k, *map(fmt, bounds(k)))
    print("  minimum_to_zero_or_opposite", next((k for k in range(n + 1)
                                                 if bounds(k)[0] <= 0 <= bounds(k)[1]), "unreachable"))


def behavior(sample, parts, pace):
    validate(sample, parts, pace)
    allrows = {p: q for p in sample if (q := logs(p, pace)) is not None}
    print("mean squared log-interval error, reduction positive")
    print("station_days", len({(station(p), day(p, pace)) for p in allrows}),
          "weeks", len({week(p, pace) for p in allrows}))
    sensitivity("all", allrows)
    sensitivity("complete_spacing", {p: q for p, q in allrows.items() if credit(values(p, parts)) is not None})
    for s in sorted(set(map(station, allrows))):
        sensitivity("without_" + s, {p: q for p, q in allrows.items() if station(p) != s})
    common = []
    for p, q in allrows.items():
        ref = [x for r, h in allrows.items() if p[0][0] == r[0][0] and week(p, pace) != week(r, pace)
               for x in h[:2]]
        if ref:
            common.append((*losses(q), losses(q, fmean(ref))[1]))
    print("shared n", len(common), "persistence, partner, other_week_reference MSE",
          *(fmt(fmean(v)) for v in zip(*common)))


if __name__ == "__main__":
    mode, = sys.argv[1:]
    parts, pace, centres = tracks()
    stages = paired(parts, pace, centres)
    anchor = check(parts, stages)
    selected = stages["selected"]
    if mode == "support":
        support(parts, stages, anchor)
    elif mode == "primary":
        primary(selected, parts, pace)
    elif mode == "stress":
        stress(stages, parts)
    elif mode == "pace":
        behavior(selected, parts, pace)
    else:
        raise SystemExit("expected support, primary, stress or pace")
