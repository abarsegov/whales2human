"""After the starts-only assignment is fixed, check its links and scores."""
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean
import sys

from paired import blocks, score, display
from reference import caller, check, load, moments
from starts import assign, US


def measure(name, items, reference, group, detail=False):
    if not items:
        print(name, "no rows")
        return False
    days = sorted({r[0] for r in items})
    fits = {}
    for d in days:
        train = [r for r in reference if group[r[0]] != group[d]]
        fits[d] = (fmean(r[2] for r in train), fmean(r[3] for r in train), moments(train, False)[0])
    pool = defaultdict(list)
    for d, a, b, x, u, y, *_ in items:
        pool[d, a, b].append(u)
    results = []
    for d, a, b, x, u, y, *_ in items:
        xm, ym, beta = fits[d]
        pf = ym + beta*(x-xm)
        po = ym + beta*(u-xm)
        donors = pool[d, a, b]
        shuffle = fmean((y-ym-beta*(v-xm))**2 for v in donors)
        center = fmean(donors)
        test = (y-ym-beta*(center-xm))**2 + beta**2*fmean((v-center)**2 for v in donors)
        assert abs(shuffle-test) < 1e-10
        errs = [abs(math.exp(p)-math.exp(y)) for p in (ym, pf, po)]
        loss = ((y-ym)**2, (y-pf)**2, (y-po)**2, shuffle, *errs, int(errs[-1] <= .1))
        results.append((d, group[d], None, None, None, loss))
    display(name, results)
    left = []
    for day in days:
        if detail:
            display(day, [v for v in results if v[0] == day])
        rest = [v for v in results if v[0] != day]
        if rest:
            left.append(score(rest)[1])
            if detail:
                display("omit-" + day, rest)
    same, cross, shuffled, *_ = score(results)
    held = len({group[d] for d in days})
    supported = len(results) >= 20 and len(days) >= 3 and held >= 2
    if detail:
        print("held groups", held, "directed cells", len(pool), "support", supported)
    return (supported and cross >= .20 and same-cross <= .10 and
            min(left) > 0 and cross - shuffled >= .10)


def main(args):
    records, log = assign(Path(args[0]))
    assert log == Path(__file__).with_name("starts.txt").read_text().strip()
    data = load(args)
    raw, table, _, bad = data
    calls = check(data, False)
    group = blocks(raw)
    listed = {frozenset((int(r["line"]), int(r["other_line"]))) for r in table}
    assert len(listed) == len(table)
    shifts = [sum(len(v[-1][p]) for v in records) for p in range(1, 7)]
    counts = Counter()
    cases = []
    dates = set()
    print("tag pair | assigned listed reference in window")
    for ta, tb, lock, left, right, links in records:
        ref = {e for e in listed if e.intersection(left) and e.intersection(right)}
        actual = {frozenset(e) for e in links[0]}
        print(ta, tb, len(actual), len(actual & ref), len(ref))
        counts.update(placed=len(actual), matched=len(actual & ref), reference=len(ref))
        times = left | right
        for i, j in links[0]:
            dates.add(raw[i]["day"])
            if {raw[i]["role"], raw[j]["role"]} != {0, 1}:
                counts["roles"] += 1
                continue
            if raw[j]["role"] == 1:
                i, j = j, i
            f, o = raw[i], raw[j]
            info = caller(f, False)
            gap = float(o["ICI1"] or "nan")
            if info is None or not math.isfinite(gap) or gap < .015:
                counts["invalid"] += 1
                continue
            d, n, xf, y = info
            counts["timely"] += int(times[j]/US + gap <= times[i]/US + float(f["Duration"]))
            cases.append((d, f["Tag"], o["Tag"], xf, math.log(gap), y,
                          i in bad or j in bad, frozenset((i, j)) in listed))
    print("dates", len(dates), "max shifted", max(shifts))
    print(" ".join(f"{k}={counts[k]}" for k in "placed matched reference roles invalid timely".split()))
    assert counts["placed"] == counts["roles"] + counts["invalid"] + len(cases)
    ok = (len(dates) >= 3 and counts["placed"] >= max(20, 3*max(shifts))
          and counts["matched"] >= .9*counts["placed"])
    print("sample n dates | R2 F O shuffled-O | MAE s constant F O | O within .100s")
    transfer = measure("all", cases, calls, group, True)
    measure("unflagged", [v for v in cases if not v[-2]], calls, group)
    measure("outside-list", [v for v in cases if not v[-1]], calls, group)
    print("match gate", ok, "transfer gate", transfer)


if __name__ == "__main__":
    main(sys.argv[1:])
