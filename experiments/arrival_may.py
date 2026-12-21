"""Integrate the T-902 circular shift over each file. Compare with direct sampled shifts."""
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

import numpy as np

INNER, OUTER = F(1, 20), F(1, 2)
NAMES = ("H", "M", "sum", "diff")
REPS = 100000


def checked(path, value):
    if hashlib.sha256(path.read_bytes()).hexdigest() != value:
        raise ValueError("Pinned source mismatch for " + path.name)


def may(path, directory):
    checked(path, "e754343554e4cd3cc13e84160576e4add53bf1dec24658a822b53e5997ac240f")
    checked(path.with_name("inputs.sha256"), "1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b")
    m = runpy.run_path(str(path))
    sheets = m["load_s04"](directory)
    prep, _ = m["prepare"](sheets)
    assert len(prep) == 30
    marked = {(s["stem"], r["line"]): r for s in prep for r in s["rows"]}
    counts = Counter()
    groups = defaultdict(list)
    for s in sheets:
        if s["screen_only"]:
            continue
        counts["files"] += 1
        stem = s["stem"]
        roles = [r["focal"] in (0, 1) for r in s["rows"]]
        counts["mixed"] += int(any(roles) and not all(roles))
        for r, ok in zip(s["rows"], roles):
            if not ok:
                counts["unknown_role"] += 1
                continue
            row = marked[stem, r["line"]]
            ts = row["times"]
            if not ts:
                counts["no_time"] += 1
                continue
            counts["incomplete"] += int(len(ts) != r["size"])
            focal = bool(r["focal"])
            omit = bool(row["flag"]) if focal else bool(row["screen"] or row["unknown"])
            gaps = tuple(b-a for a, b in pairwise(ts))
            groups[s["date"], stem].append((ts[0], ts[-1], int(r["size"]), gaps, focal, omit))
    print("May inventory", dict(counts))
    return groups, set(m["UNCERTAIN"])


def duplicate(a, b):
    return (a[2] == b[2] and abs(a[0]-b[0]) <= 2 and len(a[3]) == len(b[3])
            and all(abs(x-y) <= F(1,100) for x,y in zip(a[3], b[3])))


def sample(groups, screen=False):
    out, counts = [], Counter()
    for (date, name), rows in sorted(groups.items()):
        w = [r for r in rows if r[4] and not (screen and r[5])]
        if not w:
            counts["no_wearer"] += 1
            continue
        candidates = [r for r in rows if not r[4] and not (screen and r[5])]
        o = [r for r in candidates if not any(duplicate(r, b) for b in w)]
        counts["duplicate"] += len(candidates)-len(o)
        lo, hi = min(r[0] for r in rows), max(r[1] for r in rows)
        counts["short"] += (hi-lo < 20)
        counts["wearer"] += len(w)
        counts["other"] += len(o)
        out.append((date, name, hi-lo, sorted(r[0]-lo for r in w), sorted(r[0]-lo for r in o)))
    print("files", len(out), dict(counts))
    return out


def observed(w, o):
    signed = [a-b for a in o for b in w if abs(a-b) <= OUTER]
    return np.array([sum(d < -INNER for d in signed), sum(d > INNER for d in signed),
                     sum(abs(d) < INNER for d in signed), sum(d == 0 for d in signed),
                     sum(abs(d) == INNER for d in signed), sum(abs(d) == OUTER for d in signed)])

def exact(span, w, o):
    # Fold uniform signed shifts onto one period. Total length before wrapping is 16 s.
    jumps = defaultdict(lambda: [0,0,0])

    def interval(lo, hi, index, weight=1):
        if lo < hi:
            jumps[lo][index] += weight
            jumps[hi][index] -= weight

    if not span or not o:
        return [Counter({0:F(1)}) for _ in NAMES]
    cycles, rest = divmod(F(8), span)
    interval(0, span, 2, 2*cycles)
    for start in (-10, 2):
        x = start % span
        interval(x, min(span, x+rest), 2)
        interval(0, x+rest-span, 2)
    for a in o:
        for b in w:
            for i, (left, right) in enumerate(((b-OUTER, b-INNER), (b+INNER, b+OUTER))):
                low, high = max(0, left), min(span, right)
                if low >= high:
                    continue
                x = (low-a) % span
                y = x + (high-low)
                interval(x, min(span, y), i)
                interval(0, y-span, i)
    pmfs = [Counter() for _ in NAMES]
    last = h = m = density = 0
    for edge, (dh, dm, dc) in sorted(jumps.items()):
        if density:
            mass = F(edge-last)*density/16
            for dest, value in zip(pmfs, (h,m,h+m,h-m)):
                dest[value] += mass
        h, m, density = h+dh, m+dm, density+dc
        assert min(h,m,density) >= 0
        last = edge
    assert h == m == density == 0 and all(sum(d.values()) == 1 for d in pmfs)
    return pmfs


def simulate(items):
    rng = np.random.default_rng(2902)
    h, m = np.zeros((2, REPS), dtype=np.int32)
    for _, _, length, w, o in items:
        if not length or not o:
            continue
        span = float(length)
        starts = np.asarray(w, float)
        shift = rng.uniform(2, 10, REPS) * rng.choice([-1,1], size=REPS)
        for x in o:
            time = (float(x)+shift) % span
            h += np.searchsorted(starts, time+.5, "right") - np.searchsorted(starts, time+.05, "right")
            m += np.searchsorted(starts, time-.05, "left") - np.searchsorted(starts, time-.5, "left")
    return h, m, h+m, h-m


def analyze(items):
    return [(row, observed(*row[3:]), exact(*row[2:])) for row in items]


def combine(tables):
    # Each file has rational cell weights. Convolve their marginal PMFs
    # in double precision after integrating all offsets exactly within file.
    out, offset = np.ones(1), 0
    for table in tables:
        lo, hi = min(table), max(table)
        pmf = np.array([float(table[k]) for k in range(lo, hi+1)])
        offset += lo
        out = np.convolve(out, pmf)
    assert abs(out.sum()-1) < 1e-11
    return np.arange(offset, offset+len(out)), out


def show(label, output, mc=False, quiet=False):
    h, m, core, ties, boundary, outer = np.sum([v for row,v,p in output], axis=0)
    sim = simulate([row for row,v,p in output]) if mc else None
    if not quiet:
        print(label, len(output), "H M core ties inner outer", h, m, core, ties, boundary, outer)
    decisions, diff = [], None
    for j, obs in enumerate((h, m, h+m, h-m)):
        x, mass = combine([p[j] for row,v,p in output])
        avg = x@mass
        q = x[np.searchsorted(np.cumsum(mass), .975)]
        tail = mass[x>=obs].sum()
        decisions.append(int(obs>q))
        if j == 3:
            diff = obs-avg
        if not quiet:
            print(NAMES[j], obs, "mean", round(avg, 6), "q975", q, "tail", round(tail, 8),
                  "MC" if mc else "", (round(sim[j].mean(), 5), round(float((sim[j]>=obs).mean()), 6)) if mc else "")
        if mc:
            sd = np.sqrt(((x-avg)**2 @ mass)/REPS)
            assert abs(sim[j].mean()-avg) < 6*sd + 1e-8
            assert abs((sim[j]>=obs).mean()-tail) < 6*np.sqrt(tail*(1-tail)/REPS) + 6/REPS
    return tuple(decisions), diff


def compare(label, rows, mc=False):
    gates, delta = show(label, rows, mc)
    by_day = []
    for day in sorted({row[0] for row,v,p in rows}):
        sub = [r for r in rows if r[0][0] == day]
        by_day.append(show(day, sub)[1])
    print("decisions H M total difference", gates, "direction", round(delta, 6),
          "date excess differences", np.round(by_day, 6))
    return gates

def check_original(code, s19):
    checked(code, "7ee893a44cf009f13987e6fb8c85628789c174c8fec05842042a01f6874584ea")
    a = runpy.run_path(str(code))
    records = a["read"](s19)
    for category, expected in [("DEV", (136,181,40,1)), ("REUSED", (53,46,None,16))]:
        source, excluded, short = a["prepare"](records, a[category])
        values = a["tot"](a["by_date"](source))
        assert (values["H"], values["M"], excluded) == (expected[0], expected[1], expected[3])
        if expected[2] is not None:
            assert values["core"] == expected[2]
        def relative(absolute, t):
            return [F(float(v)) - F(float(t)) for v in absolute]
        items = [(r["date"],r["key"],F(float(r["span"])),
                  relative(r["w"],r["lo"]), relative(r["o"],r["lo"])) for r in source]
        result = analyze(items)
        assert tuple(sum((o[:3] for row,o,p in result))) == tuple(values[k] for k in ("H","M","core"))
        print(category, "excluded", excluded, "short", short, flush=True)
        show(category, result, mc=True)


def run_may(code, root):
    groups, uncertain = may(code, root)
    main = analyze(sample(groups))
    compare("May", main, True)
    compare("omit uncertain", [r for r in main if r[0][1] not in uncertain])
    long = [r for r in main if r[0][2] >= 20]
    if len(long) == len(main):
        print("No short recordings to omit")
    elif long:
        compare("long", long)
    compare("screened", analyze(sample(groups, True)))
    for row, _, _ in main:
        left = [r for r in main if r[0][1] != row[1]]
        gates, delta = show("omit", left, quiet=True)
        day = [r for r in left if r[0][0] == row[0]]
        day_diff = show("omit", day, quiet=True)[1]
        print("omit", row[1], gates, round(delta, 5), "same day", round(day_diff, 5))


if __name__ == "__main__":
    assert observed([F(1)], [F(1), F(19,20), F(21,20), F(1,2), F(3,2)]).tolist() == [1,1,1,1,2,2]
    assert exact(F(1), [F(1,2)], [F(0)])[0][1] == F(9,20)
    check_original(Path(sys.argv[1]), Path(sys.argv[2]))
    run_may(Path(sys.argv[3]), Path(sys.argv[4]))
