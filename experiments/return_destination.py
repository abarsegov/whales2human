"""Replay the b47409d1 forecast. Inputs and selections are from PR 1170."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
import hashlib
import io
from math import fsum, isclose, log2
from pathlib import Path
from statistics import mean
import sys

HASH = {
    "return_count.py": "114bfae4fca1de5bcb4e35a613860aa88883658653d943aa9e63851e5614fedc",
    "return_identity.py": "e9ffad118f94a9f4db292a13b4b59d24800ff2aaa4531606923993bc139b9f67",
    "return_identity_transfer.py": "39b5f114c1c385ea710da7e732c727195677db4bbec677283ff0c5e10263bf55",
    "audience-identity.sha256": "1e3a875c92f66419e6ab5e8367f34caae6c06287693031a4783c97415cd917aa",
    "inputs.sha256": "abfb251c4ff4c7c1f829f58b80ade22aa461e92de0a74318303d6a3f29e0c6a4",
}
NAMES = "early later May EC2".split()
ORIGINAL = [(830, 669, 156, 98), (201, 161, 14, 11),
            (166, 121, 24, 13), (29, 18, 13, 4)]


def inputs(args):
    class Source:
        def __truediv__(self, key):
            if key == "retagged/codas.csv":
                return args.retagged
            if key == "S01/DominicaCodas.csv":
                return args.s01
            assert key.startswith("S04/")
            return args.s04 / Path(key).name

    for name, digest in HASH.items():
        assert hashlib.sha256((args.code / name).read_bytes()).hexdigest() == digest
    sys.path.insert(0, str(args.code.resolve().parent))
    from experiments import return_count as rc
    assert Path(rc.__file__).resolve().parent == args.code.resolve()
    with redirect_stdout(io.StringIO()):
        tags, dates = rc.load(Source())
        tags.update(rc.sheets(Source()))
    dates.update({"140": "2018-05-20", "143": "2018-05-23"})
    assert len({dates[d] for d in rc.DAYS}) == len(rc.DAYS)
    with args.retagged.open(encoding="utf-8-sig", newline="") as f:
        count = {i: int(r["nClicks"]) for i, r in enumerate(csv.DictReader(f), 2)}
    marks = [c for d in rc.DAYS for c in tags[d]]
    n = {c: len(c.gaps)+1 if c.tag in rc.PANELS[2] else count[c.row] for c in marks}
    assert min(n.values()) > 0 and len(n) == len(marks)
    series = rc.group(marks, lambda c: (c.tag, c.rec, c.role))
    streak = defaultdict(bool)
    for seq in series.values():
        seq.sort(key=lambda c: (c.start, c.row))
        for q, p in zip(seq, seq[1:]):
            streak[p] = (q.end is not None and q.end <= p.start and
                         0 < p.start-q.start <= 60*rc.S and n[p] == n[q])

    def future(e):
        candidates = [c for c in series[e.a.tag, e.a.rec, e.a.role]
                      if rc.S//4 <= c.start-e.b.start <= 60*rc.S and c.end is not None]
        if not candidates or len(candidates) > 1 and candidates[0].start == candidates[1].start:
            return None
        return n[candidates[0]]

    rows = []
    print("split tag date calls files returns excluded(noB,badB,badA,noA,tie)")
    for d in rc.DAYS:
        part, skip = rc.events(tags, [d])
        assert len(part) + sum(skip.values()) == len(tags[d])
        print("split", d, dates[d], len(tags[d]), len({c.rec for c in tags[d]}), len(part),
              *(skip[k] for k in ("no recent B", "bad B history", "bad A history", "no A", "tie")))
        rows.extend(part)
    assert len({e.b for e in rows}) == len(rows)
    for panel, expected in zip(rc.PANELS, ORIGINAL):
        actual = []
        for pause in (False, True):
            arm = [e for e in rows if e.b.tag in panel and e.long == pause]
            actual.extend((len(arm), sum(n[e.b] == n[e.p] for e in arm)))
        assert tuple(actual) == expected
    return rc, rows, n, streak, {e: future(e) for e in rows}


def fit(train, n, streak):
    total, same, hist = Counter(), Counter(), Counter()
    out = defaultdict(Counter)

    def cell(p):
        return n[p] == 5, streak[p]

    for e in train:
        p, y = n[e.p], n[e.b]
        total[cell(e.p)] += 1
        if y == p:
            same[cell(e.p)] += 1
        else:
            hist[y] += 1
            out[p][y] += 1

    def score(e, cue):
        p, y = n[e.p], n[e.b]
        key = cell(e.p)
        stay = (1+same[key]) / (2+total[key])
        z = hist.total() - hist[p] + 5*(1-.2*.8**(p-1))
        denom = out[p].total() + 10
        mix = .1 if cue != p else 0.

        def conditional(k):
            assert k != p
            global_k = (hist[k] + 5*.2*.8**(k-1))/z
            base = (out[p][k]+10*global_k)/denom
            return base, (1-mix)*base + mix*(k == cue)

        high = max(max(hist, default=1), p, y, cue)
        probs = [conditional(k) for k in range(1, high+1) if k != p]
        tail = 10*5*.8**high/(z*denom)
        for i, rest in enumerate((tail, (1-mix)*tail)):
            assert abs(stay+(1-stay)*(fsum(t[i] for t in probs)+rest)-1) < 1e-12
        if y == p:
            return 0.
        a, b = conditional(y)
        gain = log2((1-stay)*b) - log2((1-stay)*a)
        assert isclose(gain, log2(b/a), abs_tol=1e-12)
        return gain

    return score


def run(args):
    rc, rows, n, streak, ahead = inputs(args)
    change = {e: n[e.b] != n[e.p] for e in rows}

    def compute(omit=None):
        gains, future = {}, {}
        for d in rc.DAYS:
            train = [e for e in rows if e.b.tag in rc.EARLY and e.b.tag not in (d, omit)]
            score = fit(train, n, streak)
            for e in rows:
                if e.b.tag == d:
                    gains[e] = score(e, n[e.a])
                    if ahead[e] is not None:
                        future[e] = score(e, ahead[e])
        return gains, future

    g, f = compute()
    without, _ = compute("061b")

    def avg(t, values=g):
        return mean(values[e] for e in t) if t else float("nan")

    def stats(label, t):
        diff = [e for e in t if change[e]]
        can = [e for e in diff if n[e.a] != n[e.p]]
        hit = sum(n[e.a] == n[e.b] for e in can)
        print(label, len(t), len(diff), len(can), hit, f"{avg(t):+.8f}", f"{avg(diff):+.8f}")

    print("panel/date returns changes eligibleChanges matches bits/return bits/change")
    for name, panel in zip(NAMES, rc.PANELS):
        arm = [e for e in rows if e.b.tag in panel]
        stats(name, arm)
        by_day = [[e for e in arm if e.b.tag == d] for d in panel]
        for d, group in zip(panel, by_day):
            stats(d, group)
        daily = [avg(group) for group in by_day if group]
        print("days", name, len(daily), sum(x > 0 for x in daily), f"mean {mean(daily):+.8f}")
        if len(daily) > 1:
            loo = [avg([e for e in arm if e.b.tag != d]) for d in panel]
            print("date-out", name, f"{min(loo):+.8f} {max(loo):+.8f}")
        files = rc.group(arm, lambda e: (e.b.tag, e.b.rec))
        sizes = [fsum(g[e] for e in group) for group in files.values()]
        top = max(files.values(), key=lambda t: fsum(g[e] for e in t))
        print("files", name, len(files), "pos neg", sum(x > 0 for x in sizes),
              sum(x < 0 for x in sizes), f"max bits {max(sizes):+.6f} sum {fsum(sizes):+.6f}")
        stats("drop-best", [e for e in arm if e not in top])
        stats("no-overlap", [e for e in arm if e.a.start >= e.p.end])
        if name == "May":
            stats("clean-May", [e for e in arm if e.b.rec not in rc.DISPUTED])
        print("omit061train", name, f"{avg(arm, without):+.8f}")
        paired = [e for e in arm if e in f]
        print("paired", name, len(paired), sum(change[e] for e in paired),
              f"past {avg(paired):+.8f} future {avg(paired,f):+.8f}",
              f"delta {avg(paired)-avg(paired,f):+.8f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ["code", "retagged", "s01", "s04"]:
        parser.add_argument("--"+arg, type=Path, required=True)
    run(parser.parse_args())
