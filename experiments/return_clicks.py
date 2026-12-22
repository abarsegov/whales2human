"""Detection support for the fixed regular-click endpoint in #1116."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal
import hashlib
import io
from pathlib import Path
import runpy

SHA = {
    "buzz_regular.py": "1facd88cc9e427e6f53bd72957b52be3c16d8a062cbbaeb5547cfb746fb03c20",
    "buzz_clock_scores.py": "11d9d92fc390f9351850679692f23aaccb167fd2820f7eb2ff2469b0afbf246a",
    "buzz_clock_order.py": "1b152f02b1bc9c19b0510ce53d8648a95240bc726b805b929f9e219088c5d441",
}
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PRIORITY = set("182a_48 182a_50 182b_35 182b_84 186a_68 186a_70 186b_101 "
               "182a_4 182a_25 182a_30 186b_110".split())
S = 1000000
E = 100000


def pin(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Input changed: {path.name}")


def usec(value):
    return round(Decimal(value)*S)


def cohort(args):
    for name, digest in SHA.items():
        pin(args.scripts/name, digest)
    m = runpy.run_path(str(args.scripts/"buzz_regular.py"))
    r = m["replay"]
    with redirect_stdout(io.StringIO()):
        links = m["audit"](args.archive, args.search, False)
        starts = r["origins"](args.minutes)[1]
        tags = r["marks"](args.archive, starts)
        out = {}
        for day, (first, last) in m["JOINT"].items():
            rows = r["select"](tags, day, 153, 0, day, False)[0]
            for key, trial in rows.items():
                b = trial.b
                item = links[key]
                status = item.status
                if status in m["KNOWN"] and (b.start < first or starts[b.tag]+item.finish > last):
                    status = "coverage"
                label = status if status in m["KNOWN"] else "unknown"
                assert key.startswith("sw17_"+b.tag+"_")
                out[key[5:]] = (b.tag, 1000*(b.end-starts[b.tag]), label, status)
    assert len(out) == 122 and PRIORITY <= out.keys(), (
        len(out), sorted(PRIORITY-out.keys()), sorted(out)[:2])
    assert Counter(x[2] for x in out.values()) == {"early": 31, "late": 36, "unknown": 55}
    return out


def read_clicks(path, tags):
    pin(path, CLICKS)
    names = {f'"sw17_{tag}"'.encode(): tag for tag in tags}
    times = {tag: [] for tag in tags}
    with path.open("rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for line in f:
            _, elapsed, name, _ = line.split()
            if name in names:
                times[names[name]].append(usec(elapsed.decode()))
    for tag, raw in times.items():
        times[tag] = sorted(set(raw))
        print("clicks", tag, len(raw), len(raw)-len(times[tag]))
    return times


def clock_check(search, times, cohort):
    starts = defaultdict(list)
    ends = defaultdict(list)
    for tag, end, _, _ in cohort.values():
        ends[tag].append(end)
    with search.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            tag = row["ind"][-4:]
            if tag not in times or row["label"] != "RC":
                continue
            assert row["ind"] == "sw17_"+tag
            a, duration, n = usec(row["sfromtot"]), usec(row["duration"]), int(row["ClickN"])
            if n < 5 or duration < 200000*n or min(abs(a-b) for b in ends[tag]) <= 60*S:
                continue
            starts[tag].append((a, a+duration, n))
    for tag, seq in times.items():
        subset = starts[tag]
        hits = [sum(bisect_right(seq, a+d+E) > bisect_left(seq, a+d-E)
                    for a, _, _ in subset) for d in [0, -30*S, 30*S]]
        exact = slack = covered = 0
        for a, b, n in subset:
            covered += seq[0] <= a-30*S-E and a+30*S+E <= seq[-1]
            exact += bisect_left(seq, b)-bisect_left(seq, a) == n
            # Possible counts if each endpoint can move up to 100 ms.
            lo = bisect_left(seq, b-E)-bisect_left(seq, a+E)
            hi = bisect_left(seq, b+E)-bisect_left(seq, a-E)
            slack += lo <= n <= hi
        n = len(subset)
        passed = n >= 20 and 2*hits[0] >= n and 5*(hits[0]-max(hits[1:])) >= n
        print("clock", tag, n, *hits, exact, slack, covered, passed)


def run(seq, t, low=200000, high=2*S, first=False):
    i = bisect_left(seq, t)
    j = bisect_left(seq, t+2*S)
    if first:
        j = min(j, i+1)
    return any(all(low <= seq[k+1]-seq[k] <= high for k in range(p, p+4))
               for p in range(i, min(j, len(seq)-4)))


def probe(seq, t):
    return (seq[0] <= t and t+10*S <= seq[-1],
            bisect_left(seq, t) < bisect_left(seq, t+2*S),
            run(seq, t), run(seq, t, 300000, 1500000), run(seq, t, first=True),
            *(run(seq, t+d) for d in (-E, E, -30*S, 30*S)))


def main(args):
    rows = cohort(args)
    times = read_clicks(args.clicks, sorted({x[0] for x in rows.values()}))
    clock_check(args.search, times, rows)
    groups = defaultdict(list)
    for key, (tag, end, label, status) in sorted(rows.items()):
        values = probe(times[tag], end)
        if key in PRIORITY:
            print("check", key, status, *map(int, values))
        for group in (tag[:3], tag):
            groups[group, label].append(values)
    for (group, label), obs in sorted(groups.items()):
        print("probe", group, label, len(obs), *map(sum, zip(*obs)))
    for day in ("182", "186"):
        rates = [sum(x[2] for x in groups[day, k])/len(groups[day, k]) for k in ("early", "late")]
        print("separates", day, *(round(x, 6) for x in rates), rates[0] >= .8 and rates[1] <= .2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("scripts", "archive", "minutes", "search", "clicks"):
        parser.add_argument(arg, type=Path)
    main(parser.parse_args())
