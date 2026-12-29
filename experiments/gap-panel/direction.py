"""Hold the initial vertical direction fixed. See direction-plan.md."""

from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panels as p
from offsets import breaks, cells

EPS = 1e-8


def sign(v):
    return (v > EPS) - (v < -EPS)


def project(pair, offset, cues, records, lookup, log=False):
    day, a, b, center, _ = pair
    rows = p.windows(pair, offset, cues, records)
    directed = []
    actual = any_cross = differing = opposite = 0
    for w in rows:
        ta, tb = records[a].triple(w.ia), records[b].triple(w.ib)
        c, r = (ta, tb) if lookup[w.row] == a else (tb, ta)
        slope = sign(c[1] - r[1])
        pc, pr = max(0., 2*c[1]-c[0]), max(0., 2*r[1]-r[0])
        direct = slope*(r[2]-pr)
        initial = abs(c[1]-r[1])
        signed = [slope*(u-v) for u in (pc, c[2]) for v in (pr, r[2])]
        pp, po, op, oo = [initial-gap for gap in signed]
        via_substitution = ((po-pp)+(oo-op))/2
        if abs(via_substitution-direct) > EPS:
            raise ValueError("signed identity")
        changes = min(signed) < 0
        actual += signed[-1] < 0
        any_cross += changes
        if abs(w.share-direct) > EPS:
            if not changes:
                raise ValueError("unchanged order cannot change the attribution")
            differing += 1
        opposite += sign(w.share)*sign(direct) < 0
        directed.append(w._replace(share=direct))
    if log and offset == center*p.UNIT:
        print(day, "n actual-cross any-cross different opposite", len(rows), actual,
              any_cross, differing, opposite)
    return rows, directed


def scan(pair, cues, records):
    day, a, b, center, _ = pair
    tags = {c.row:c.tag for c in cues[day]}
    measured = {}
    for d, _ in cells(breaks(pair, cues, records)):
        original, directed = project(pair, d, cues, records, tags, log=True)
        first, second = [p.panel(r, 1500, check=False) for r in (original, directed)]
        if first[:4] != second[:4]:
            raise ValueError("panel membership criterion changed")
        measured[d] = (*p.limits(first), *p.limits(second))
    extremes = [fn(measured, key=lambda d: measured[d][j])
                for j, fn in enumerate([min, max, min, max])]
    for d in sorted(set(extremes+[center*p.UNIT])):
        for group in project(pair, d, cues, records, tags):
            p.panel(group, 1500, check=True)
    return measured[center*p.UNIT], tuple(measured[d][i] for i, d in enumerate(extremes))


def report(values, scenario):
    print(scenario, "group or omission, gap low high, initial-direction low high")
    def show(label, v):
        print(label, *(f"{x:+.6f}" for x in v))
    for pair, v in zip(p.PAIRS, values):
        show(pair[0], v)
    for omit in [None, 0, 1, 2]:
        included = [v for j, v in enumerate(values) if j != omit]
        show("pooled" if omit is None else "omit-"+p.PAIRS[omit][0],
             tuple(map(mean, zip(*included))))


def main():
    cues, records = p.inputs(*map(Path, sys.argv[1:]))
    nominal, sweep = zip(*(scan(pair, cues, records) for pair in p.PAIRS))
    report(nominal, "nominal")
    report(sweep, "full sweep")
    print("stable after all date omissions, gap and initial-direction",
          *(all(mean(v[col] for j,v in enumerate(sweep) if j != omit)>EPS
                for omit in [None,0,1,2]) for col in (0,2)))
    print("signed-distance and graph checks passed")


if __name__ == "__main__":
    main()
