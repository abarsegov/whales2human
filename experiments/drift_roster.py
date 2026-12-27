"""PDR-03. Outer bounds including target ties, uncertain predictors and pair selection."""
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from statistics import mean

from drift_margin import relaxed, summary
from drift_resolution import restore, sign, wrap

EPS = .007
assert 4*math.radians(.1) + 1e-9 < EPS


def signs(d, closed=True):
    # Contrast in tenths. Closed [-2,2] or open (-2,2).
    if abs(d) >= 1798:  # allow all three at the wrap cut conservatively
        return (-1, 0, 1)
    if abs(d) > 2 or (abs(d) == 2 and not closed):
        return (sign(d),)
    if abs(d) == 2:
        return (0, sign(d))
    return (-1, 0, 1)


def bound(early, votes, later):
    return max((10*y-2*s)**2 - (10*y-2*s-v)**2
               for s, v, y in product(early, votes, later))


def project(t, b, c, a, d):
    def cosine(i, j):
        return math.cos(math.radians((t[i]-t[j])/10))
    return round(cosine(b, a)-cosine(b, d)-cosine(c, a)+cosine(c, d), 10)


def options(t, ids):
    pairs = defaultdict(list)
    for quartet in combinations(ids, 4):
        edges = list(combinations(quartet, 2))
        gap = min(abs(wrap(at[i]-at[j])) for at in t[:2] for i, j in edges)
        if gap < 149:
            continue
        for b, c in edges:
            a, d = (i for i in quartet if i not in (b, c))
            g = project(t[1], b, c, a, d)
            drift = wrap(t[1][a]-t[1][d]-t[0][a]+t[0][d])
            pairs[b, c].append((a, d, g, gap, drift))
    return pairs


def windows(reader):
    # Rebuild directly from the day, file, track and minute tables.
    days = {(r["recorder"], r["day"]) for r in reader["table"]("days")
            if r["kind"] != "other" and r["recorder"].startswith("BLE")}
    for rec in sorted({rec for rec, _ in days}):
        starts = {}
        for r in reader["table"]("whales", rec):
            starts[r["recording"], int(r["whale"])] = int(r["first"])
        files = {r["recording"]: [{} for _ in range(int(r["seconds"])//60)]
                 for r in reader["table"]("recordings", rec)
                 if (rec, r["recording"][:8]) in days and int(r["seconds"]) >= 300
                 and int(r["fit"] or 0) >= 70}
        for r in reader["table"]("minutes", rec):
            file, m = r["recording"], int(r["minute"])
            if file in files and m < len(files[file]) and int(r["clicks"]) >= 15:
                a = F(r["bearing"])*10
                assert a.denominator == 1
                files[file][m][int(r["whale"])] = int(a)
        for file, table in sorted(files.items()):
            for m in range(len(table)-4):
                t = table[m:m+5]
                ids = sorted(i for i in t[0].keys() & t[1].keys()
                             if starts[file, i] <= m*60+30)
                for (b, c), choices in options(t, ids).items():
                    def drift(j):
                        return wrap((t[j+1][b]-t[j][b]) - (t[j+1][c]-t[j][c]))
                    hit = {b, c} <= (t[3].keys() & t[4].keys())
                    yield (rec, file, m, b, c), drift(0), drift(3) if hit else None, choices


def possible_votes(option):
    _, _, g, _, cue = option
    gs = (sign(g),) if abs(g) > EPS else (-1, 0, 1)
    return {x*y for x in gs for y in signs(cue)}


def aggregate(fixed, optional, dates):
    assert set(fixed) == set(dates) and set(optional) <= set(dates)
    buckets = defaultdict(list)
    for day in sorted(fixed):
        total, n = sum(fixed[day]), len(fixed[day])
        best = F(total, 400*n)
        for k, score in enumerate(sorted(optional.get(day, []), reverse=True), 1):
            total += score
            best = max(best, F(total, 400*(n+k)))
        buckets[dates[day]].append(best)
    return {run: mean(vals) for run, vals in buckets.items()}


def main(root):
    reader, issued, valid = restore(root)
    original = {(r["rec"], r["file"], r["m"], r["B"], r["C"]): r for r in issued}
    assert len(original) == len(issued)
    dates = reader["group_dates"](valid)
    counts = Counter()
    strict, inclusive, roles, mandatory, optional = (defaultdict(list) for _ in range(5))
    for key, early, later, opts in windows(reader):
        row = original.pop(key, None)
        printed = [p for p in opts if p[3] >= 150]
        certain = [p for p in opts if p[3] >= 151]
        assert bool(printed) == (row is not None)
        date = key[1][:8]
        if printed:
            best = min(printed, key=lambda p: (-abs(p[2]), p[0], p[1]))
            a, d, g, gap, cue = best
            assert (a, d, early, cue, later) == tuple(row[k] for k in ("A", "D", "early", "cue", "later"))
            assert sign(g)*sign(cue) == row["vote"] and abs(g-row["g"]) < 1e-8
            counts["published"] += 1
        if later is None:
            continue
        if printed:
            counts["measured"] += 1
            own, vote = [sign(early)], [sign(g)*sign(cue)]
            strict[date].append(bound(own, vote, signs(later, False)))
            inclusive[date].append(bound(own, vote, signs(later)))
            roles[date].append(bound(signs(early), possible_votes(best), signs(later)))
        cutoff = max((abs(p[2])-EPS for p in certain), default=0)
        keep = [p for p in opts if abs(p[2])+EPS >= cutoff]
        assert keep and (not printed or best in keep)
        votes = set().union(*(possible_votes(p) for p in keep))
        upper = bound(signs(early), votes, signs(later))
        (mandatory if certain else optional)[date].append(upper)
        counts["certain"] += int(bool(certain))
        counts["optional published"] += int(not certain and bool(printed))
        counts["optional new"] += int(not printed)
        counts["multiple possible partners"] += int(len(keep) > 1)
        counts["uncertain vote"] += int(len(votes) > 1)
    assert not original and counts["published"] == 2825 and counts["measured"] == 1050
    print("support", sorted(counts.items()))
    scores = [aggregate(d, {}, dates) for d in (strict, inclusive, roles)]
    assert scores[0] == relaxed(valid, 2)
    labels = ["strict target only", "closed target only", "closed all angles, fixed roles"]
    print("date counts original, mandatory, possible", len(dates), len(mandatory),
          len(set(mandatory) | set(optional)))
    if set(mandatory) == set(dates) and set(optional) <= set(dates):
        scores.append(aggregate(mandatory, optional, dates))
        labels.append("closed all angles, variable roster")
    else:
        print("STOP possible changes to measured dates, variable roster unresolved")
    for label, v in zip(labels, scores):
        passed, _ = summary(label, v)
        print("unresolved" if passed else "candidate impossible within scope")
    print("run", " / ".join(labels))
    for b in scores[0]:
        assert all(a[b] <= z[b] for a, z in zip(scores, scores[1:]))
        print(b, *(f"{float(v[b]):+.8f}" for v in scores))
    print("PASS all issues, eligibility, pairs, targets, integer Brier grid, strict agreement")


if __name__ == "__main__":
    assert __debug__
    main(sys.argv[1])
