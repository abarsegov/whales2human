"""FL248. Two future support windows on each already chosen pair."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loss


def collect():
    issues = loss.roster()
    table = loss.tracks()
    keys, times = Counter(), {}
    details = Counter()
    for r in issues:
        a, b = sorted([r.target, r.donor])
        key = r.run, r.site, r.stamp, r.cut, a, b
        keys[key] += 1
        series = table[r.site, r.stamp]
        data = tuple(len(loss.thin(series[v][r.cut+k])) for v, k in product([a, b], [0, 1]))
        assert times.setdefault(key, data) == data
        j = 0 if r.target == a else 2
        assert data[j] == r.n
        if r.n < 12:
            kind = "empty" if not r.n else "sparse"
            details[kind] += 1
            details[kind+"_recovers"] += int(data[j+1] >= 12)
    assert sum(keys.values()) == 953 and max(keys.values()) <= 2
    assert details["empty"]+details["sparse"] == 118
    print("directed missing targets", *sorted(details.items()))
    print("undirected edges multiplicities", sorted(Counter(keys.values()).items()))
    return times, keys


def avg(data):
    runs = defaultdict(list)
    for k, v in data.items():
        runs[k[0]].append(v)
    return {r: mean(values) for r, values in runs.items()}


def drops(values):
    if len(values) < 2:
        return ("NA", "NA")
    omitted = [(sum(values)-q)/(len(values)-1) for q in values]
    return "%.9f" % min(omitted), "%.9f" % max(omitted)


def stats(label, table, threshold):
    changes, events = {}, Counter()
    strata, totals = defaultdict(Counter), defaultdict(Counter)
    contributors = set()
    for k, counts in table.items():
        run, site, stamp, cut, _, _ = k
        a, u, b, v = [int(t < threshold) for t in counts]
        x, y = u-a, v-b
        events[x, y] += 1
        if x*y:
            contributors.add(run)
        same, shift = Q(a*b+u*v, 2), Q(a*v+u*b, 2)
        assert same-shift == Q(x*y, 2)
        changes[k] = same, shift, x, y
        for dest in [totals[run, site, cut], strata[run, site, cut, stamp]]:
            dest["n"] += 1
            dest["s"] += x+y
    def metric(pos):
        return avg({k: v[pos] for k, v in changes.items()})
    same, shift = metric(0), metric(1)
    net = [v-shift[r] for r, v in same.items()]
    cont = sum(i*j*n for (i, j), n in events.items())
    assert cont == 2*sum(v[0]-v[1] for v in changes.values())
    print(label, "edges runs changing_runs", len(changes), len(same), len(contributors),
          "paired declines recoveries opposing", events[1, 1], events[-1, -1],
          events[-1, 1]+events[1, -1])
    print(label, "joint shifted gain omit_min omit_max",
          loss.fmt([mean(same.values()), mean(shift.values()), mean(net)]), *drops(net))
    print(label, "change matrix [-1,0,1] row major",
          *(events[a, b] for a, b in product((-1, 0, 1), repeat=2)))
    observed, control = {}, {}
    for k, (s, z, x, y) in changes.items():
        run, site, stamp, cut, _, _ = k
        whole, part = totals[run, site, cut], strata[run, site, cut, stamp]
        n = whole["n"]-part["n"]
        if n:
            observed[k] = s-z
            # Half a product. Each endpoint can be paired to either foreign one.
            control[k] = Q((x+y)*(whole["s"]-part["s"]), 8*n)
            donors = [(i, j) for (r, t, st, c, *_), (_, _, i, j) in changes.items()
                      if r == run and t == site and c == cut and st != stamp]
            assert n == len(donors)
            assert control[k] == mean(Q(x*i+x*j+y*i+y*j, 8) for i, j in donors)
    if observed:
        o, c = avg(observed), avg(control)
        print(label, "matched edges runs observed control net", len(observed), len(o),
              loss.fmt([mean(o.values()), mean(c.values()), mean(o.values())-mean(c.values())]))
    if label == "all":
        for site in loss.SITES:
            scores = avg({k: v[0]-v[1] for k, v in changes.items() if k[1] == site})
            if scores:
                print(site, "runs gain", len(scores), "%.9f" % mean(scores.values()))


def main():
    rows, count = collect()
    first = {}
    for key in sorted(rows):
        first.setdefault(key[:3]+key[4:], key)
    stats("all", rows, 12)
    stats("mutual", {k: v for k, v in rows.items() if count[k] == 2}, 12)
    stats("first", {k: rows[k] for k in first.values()}, 12)
    stats("empty", rows, 1)


if __name__ == "__main__":
    main()
