"""Check for time-specific partial matches, conditional only on coda eligibility."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ongoing_search import CUTS, S, cues, ns, trains
from ongoing_clock import pulses

MS = S//1000
SHIFTS = [0] + [i*MS for i in range(-500, 501) if abs(i) >= 10]
SELECTED = "sw15_091b"


def rec_keys(path):
    keys = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if not r["Focal"] or float(r["Focal"]) or int(r["Whale"]) <= 1:
                continue
            tag = "sw" + r["Date"][-2:] + "_" + r["Tag"][2:]
            intervals = [ns(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
            if len(intervals) < 2 or min(intervals) <= 0:
                continue
            t = ns(r["TsTo"])
            if tag in CUTS and t < CUTS[tag][0] <= t + sum(intervals):
                continue
            keys[tag].append(r["REC"])
    return keys


def greedy(ts, local, shift, tol):
    j = n = 0
    for c in ts:
        j = bisect_left(local, c + shift - tol, j)
        if j == len(local):
            break
        if local[j] <= c + shift + tol:
            n += 1
            j += 1
    return n


def maximum(ts, local, shift, tol):
    # General bipartite augmenting paths, with no imposed ordering.
    adj = [[j for j, t in enumerate(local) if abs(c + shift - t) <= tol] for c in ts]
    owner = {}

    def add(i, seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or add(owner[j], seen):
                owner[j] = i
                return True
        return False

    for i in reversed(range(len(ts))):
        add(i, set())
    return len(owner)


def evaluate(tag, rows, keys, seq, width):
    tol = width * MS
    margin = 500*MS + tol
    counts = [0]*len(SHIFTS)
    recs = set()
    hist = Counter()
    for ts, rec in zip(rows, keys, strict=True):
        local = seq[bisect_left(seq, ts[0]-margin):bisect_right(seq, ts[-1]+margin)]
        if not local:
            hist[0] += 1
            continue
        for k, shift in enumerate(SHIFTS):
            n = greedy(ts, local, shift, tol)
            if k == 0 or width == 5:
                assert n == maximum(ts, local, shift, tol)
            counts[k] += n >= 2
            if k == 0:
                hist[n] += 1
                if n >= 2:
                    recs.add((tag, rec))
    assert hist.total() == len(rows)
    hits = [sum(v for n, v in hist.items() if n >= threshold) for threshold in range(1, 5)]
    assert counts[0] == hits[1]
    return counts, hits, recs


def pool(results, tags, width, label):
    def sums(index):
        return [sum(col) for col in zip(*(results[t][index] for t in tags))]
    observed, *controls = sums(0)
    hits = sums(1)
    recs = set().union(*(results[t][2] for t in tags))
    at_least = sum(n >= observed for n in controls)
    assert len(controls) == 982
    passed = observed >= 2 and len(recs) >= 2 and at_least <= .05*len(controls)
    print("pool", width, label, *hits, len(recs), at_least, max(controls), passed)
    return observed, at_least, passed


def main(path, click_path):
    by_tag = cues(path)
    ts, recs = pulses(path), rec_keys(path)
    marks = trains(click_path, by_tag)
    for tag, rows in by_tag.items():
        assert [(r[0], r[-1]) for r in ts[tag]] == rows
    for width in (5, 3, 1):
        results = {t: evaluate(t, ts[t], recs[t], marks[t], width) for t in by_tag}
        pool(results, [SELECTED], width, "091b")
        pool(results, set(results)-{SELECTED}, width, "other")
        rest = {t for t in results if t[:-1] != SELECTED[:-1]}
        pool(results, rest, width, "no-April-1")
        if width == 5:
            for t, (_, hits, excerpts) in sorted(results.items()):
                if hits[0]:
                    print("tag", t, *hits, len(excerpts))
            for d in sorted({t[:-1] for t in rest}):
                pool(results, {t for t in rest if t[:-1] != d}, width, "omit-"+d)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
