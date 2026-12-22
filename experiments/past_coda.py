"""Past-only coda contrast. Exploratory, see past-coda-plan.md."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import pairwise, product
from math import fsum
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regular_return as rr
import return_phase as phase

S = rr.S


def longer(seq, t):
    a, b = bisect_right(seq, t), bisect_right(seq, t+60*S)
    run = 0
    for u, v in pairwise(seq[a:b]):
        run = run+1 if rr.MIN <= v-u <= rr.MAX else 0
        if run >= 11:
            return True
    return False


def input_rows(folder, click_path):
    by_tag = rr.cues(folder)
    calls, own = rr.pulses(folder), rr.wearer(folder)
    marks = rr.trains(click_path, by_tag)
    cue_times = {tag: sorted(b for _, b in rows) for tag, rows in by_tag.items()}
    shared = {tag: sorted(r[-1] for r in calls[tag] if rr.close_click(marks[tag], r, r[-1]))
              for tag in by_tag}
    for tag, seq in marks.items():
        rows = sorted(calls[tag], key=lambda row: row[-1])
        ends = cue_times[tag]
        assert [r[-1] for r in rows] == ends
        for origin in range(60):
            for r in rr.decisions(tag, seq, rows, own[tag], phase=origin):
                t = r.issue
                if t < 150*S:
                    continue
                if tag in rr.CUTS:
                    cut, skip = rr.CUTS[tag]
                    if t >= cut and t-150*S < cut+skip:
                        continue
                old = rr.count(ends, t-120*S, 30*S) > 0
                assert r.exposed == (rr.count(ends, t, 30*S) > 0)
                # Independent closed-tick bounds for the two older edges.
                i = bisect_left(ends, t-150*S+1)
                j = bisect_left(ends, t-120*S+1)
                assert old == (j > i)
                # Only marks available at the decision. Recheck all older
                # calls at issue, including any hit just after coda end.
                near = r.shared or rr.count(shared[tag], t-120*S, 30*S) > 0
                if old and not near:
                    near = any(rr.close_click(seq, x, t) for x in rows[i:j])
                y12 = r.hit and longer(seq, t)
                yield r, old, near, y12


def estimate(label, observations, strict=False, require_blank=True, paired=False):
    strata = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r, old, _, y12 in observations:
        arm = int(r.exposed)+2*int(old)
        if arm == 3:
            continue
        strata[r.tag, r.band, r.active, r.own][arm][r.previous].append(y12 if strict else r.hit)
    days = defaultdict(list)
    seen = [set() for _ in range(3)]
    returns = set()
    for key, group in strata.items():
        tag = key[0]
        if not group[1] or not group[2] or (require_blank and not group[0]):
            continue
        overlap = set(group[1]) & set(group[2])
        if paired and not overlap:
            continue
        rates = []
        for arm in range(3):
            if not require_blank and arm == 0:
                rates.append(float("nan"))
                continue
            keys = sorted(overlap if paired and arm else group[arm])
            rates.append(fmean(fmean(group[arm][k]) for k in keys))
            seen[arm].update((tag, k) for k in keys)
            if arm:
                returns.update((tag, k) for k in keys if any(group[arm][k]))
        weight = len(overlap) if paired else min(len(group[1]), len(group[2]))
        days[tag[:-1]].append((weight, *rates))
    if not days:
        print("empty", label)
        return None
    scores = []
    for day, rows in sorted(days.items()):
        n = sum(w for w, *_ in rows)
        means = tuple(fsum(row[0]*row[j] for row in rows)/n for j in (1, 2, 3))
        scores.append(means)
        if label == "main":
            print("date", day, len(rows), n, *means, means[2]-means[1])
    blank, recent, old = map(fmean, zip(*scores))
    diff = [q-p for _, p, q in scores]
    d = fmean(diff)
    if label == "main":
        # Independent aggregation using the diagnostic implementation,
        # substituting the past window for the earlier future indicator.
        from contextlib import redirect_stdout
        from io import StringIO
        with redirect_stdout(StringIO()):
            check = phase.shared([(r, earlier) for r, earlier, *_ in observations], True)
        assert check[2] == len(days) and check[7:10] == tuple(map(len, seen))
        assert abs(check[0]-check[1]-d) < 1e-12
    tail = sum(fsum(s*x for s, x in zip(signs, diff)) >= fsum(diff)-1e-12
               for signs in product((-1, 1), repeat=len(days)))
    omit = [fmean(diff[:i]+diff[i+1:]) for i in range(len(diff))] if len(diff) > 1 else []
    coverage = min(len(seen[1]), len(seen[2])) >= 15 and len(days) >= 4 and len(returns) >= 5
    print("support", label, len(days), sum(map(len, days.values())), *map(len, seen),
          len(seen[1] & seen[2]), len(returns), coverage)
    print("scores", label, blank, recent, old, d, sum(x > 1e-12 for x in diff),
          tail, 2**len(days), min(omit, default=None), max(omit, default=None))
    return d, coverage, coverage and d >= .05 and min(omit) > 0 and tail/2**len(days) <= .05


def main(path, clicks):
    rows = list(input_rows(path, clicks))
    assert len({(r.tag, r.issue) for r, *_ in rows}) == len(rows)
    print("decisions", len(rows), "near", sum(x[2] for x in rows))
    primary = estimate("main", rows)
    no_jump = estimate("no-jumps", [x for x in rows if x[0].tag not in rr.CUTS])
    estimate("twelve", rows, strict=True)
    estimate("two-arm", rows, require_blank=False)
    estimate("no-near", [x for x in rows if not x[2]])
    estimate("same-pause", rows, paired=True)
    if not primary or not primary[1] or not no_jump:
        print("decision inconclusive")
    else:
        print("decision", "candidate" if primary[2] and no_jump[0] > 0 else "retire")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
