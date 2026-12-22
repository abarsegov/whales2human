"""Count-resolution sensitivity, plan c2ef9386."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import groupby
from math import log2, fsum
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_destination as rd
from return_fragility import exact_model

BASE = [(.142980, .144162), (.128876, .137253), (.172869, .154918), (.272837, .199161)]
LOG = [-.00091665, .01063429, .01046938, .00399818]


def inputs(n, cut, rc):
    new = {c: n[c] if c.end is None else 1+sum(t > cut for t in c.gaps) for c in n}
    for c in n:
        if c.end is not None:
            assert new[c] == n[c]-sum(t <= cut for t in c.gaps)

    def role(c):
        return c.tag, c.rec, c.role

    streak = defaultdict(bool)
    for _, seq in groupby(sorted(n, key=lambda c: (role(c), c.start, c.row)), role):
        last = None
        for c in seq:
            if last is not None and last.end is not None and last.end <= c.start:
                streak[c] = 0 < c.start-last.start <= 60*rc.S and new[last] == new[c]
            last = c
    return new, streak


def hit(e, n):
    return n[e.b] == n[e.p]


def exact(e, n):
    return n[e.a] == n[e.b] != n[e.p]


def counts(seq, old, new, fun):
    return (sum(fun(e, new) for e in seq),
            sum(fun(e, old) and not fun(e, new) for e in seq),
            sum(not fun(e, old) and fun(e, new) for e in seq))


def score(rc, rows, n, streak):
    def cell(e):
        return n[e.p] == 5, streak[e.p], n[e.a] == n[e.p]

    losses, gain = {}, {}
    for d in rc.DAYS:
        train = [e for e in rows if e.b.tag in rc.EARLY and e.b.tag != d]
        scored = [e for e in rows if e.b.tag == d]
        totals = Counter(cell(e) for e in train)
        repeats = Counter(cell(e) for e in train if hit(e, n))
        full = rd.fit(train, n, streak)
        ratio, _ = exact_model(train, n)
        for e in scored:
            gain[e] = full(e, n[e.a])
            assert abs(gain[e]-log2(ratio(n[e.p], n[e.a], n[e.b]))) < 1e-12
            if e.long:
                k = cell(e)
                p = F(1+repeats[k], 2+totals[k])
                q = p/(2-p)
                # Direct count of the two outcomes, with one observation added to each.
                bucket = [hit(z, n) for z in train if cell(z) == k]
                yes, no = bucket.count(True)+1, bucket.count(False)+1
                assert p == F(yes, yes+no) and q == F(yes, yes+2*no)
                y = int(hit(e, n))
                losses[e] = (p-y)**2, (q-y)**2
    assert len(losses) == 207 and len(gain) == 1433
    return losses, gain


def run(args):
    rc, rows, old, original_streak, _ = rd.inputs(args)
    for cut in (0, 2_000_000, 500_000, 10_000_000):
        n, streak = inputs(old, cut, rc)
        if cut == 0:
            assert n == old and all(streak[c] == original_streak[c] for c in n)
        loss, gain = score(rc, rows, n, streak)
        print("cut ms", cut/1e6)
        for i, panel in enumerate(rc.PANELS):
            marks = [c for c in n if c.tag in panel]
            group = [e for e in rows if e.b.tag in panel]
            longs = [e for e in group if e.long]
            short = [e for e in group if not e.long]
            daily, dates = [], []
            for tag in panel:
                tests = [e for e in group if e.b.tag == tag]
                if not tests:
                    continue
                dates.append(mean(gain[e] for e in tests))
                ls = [loss[e] for e in tests if e.long]
                if ls:
                    b, q = map(mean, zip(*ls))
                    daily.append((b, q))
                    print("long", tag, len(ls), f"{float(b-q):+.8f}")
            b, q = map(mean, zip(*daily))
            log = fsum(gain[e] for e in group)/len(group)
            if cut == 0:
                assert (round(float(b), 6), round(float(q), 6)) == BASE[i]
                assert abs(log-LOG[i]) < 1e-6
            print(rd.NAMES[i], "trains changed marksRemoved streakChanged",
                  len(marks), sum(n[c] != old[c] for c in marks), sum(old[c]-n[c] for c in marks),
                  sum(streak[c] != original_streak[c] for c in marks))
            print("short/long repeats and exact matches (new lost added)",
                  counts(short, old, n, hit), counts(longs, old, n, hit), counts(group, old, n, exact))
            print("scores base adjusted BrierGain bits positiveDays",
                  f"{float(b):.8f} {float(q):.8f} {float(b-q):+.8f} {log:+.8f}",
                  sum(v > 0 for v in dates), "/", len(dates))
        for e in rows:
            if e.b.tag in ("090a", "091b", "133b") and e.b.row in (2199, 2710, 3793):
                print("example", e.b.row, *(n[c] for c in (e.p, e.a, e.b)))


if __name__ == "__main__":
    p = ArgumentParser()
    for arg in ["code", "retagged", "s01", "s04"]:
        p.add_argument("--"+arg, type=Path, required=True)
    run(p.parse_args())
