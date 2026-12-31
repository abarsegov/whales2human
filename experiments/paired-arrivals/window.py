"""FL271. A within-slot intervention on the array fit's time support."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inject as p


def fitters(m, links):
    code = p.src(p.LOADER)
    body = code[code.index("def detect("):code.index("def usable(")]
    source = "y[:, pk[:, None] + np.arange(-h // 2, n - h // 2)[None]]"
    assert body.count(source) == 1
    out = [m.detect]
    for back in (48, 72):
        # Change only the gather. Edge padding never touches injected slots.
        target = ("np.pad(y, ((0,0),(72,72)))[:, 72+pk[:, None]+"
                  f"np.arange(-{back}, n-{back})[None]]")
        space = dict(vars(m), _energy=links.energy, _band=links.band, _pick=links.pick)
        exec(compile(body.replace(source, target), f"back-{back}", "exec"), space)
        out.append(space["detect"])
    return out


def run(x, cal, m, links, functions, ordinary=True):
    old = m._band, m._energy, m._pick
    orig = links.detect(x, cal, 0, spacing=32)
    comparison = [links.detect(x, cal, 0)] if ordinary else []
    result = []
    try:
        m._band, m._energy, m._pick = links.band, links.energy, links.pick
        for i, fun in enumerate(functions):
            raw, nf = fun(x, mind=32)
            ticks = np.rint(raw[:, 0]*m.FS).astype(int)
            assert np.all(np.diff(ticks) >= 32)
            if i == 0:
                clock, floor, snr = ticks, nf, raw[:, 1]
            else:
                assert np.array_equal(ticks, clock) and np.array_equal(nf, floor)
                assert np.array_equal(raw[:, 1], snr)
            d, v = m.directions(m.usable(raw).astype("f4"), cal, 11.8)
            keep = d[:, 8] < 4.6
            t = np.rint(d[keep, 0].astype(float)*m.FS).astype(int)
            marks = links.Marks(t, v[keep], d[keep, 2:5].astype(float))
            if i == 0:
                for a, b in zip(marks, orig):
                    assert np.array_equal(a, b)
            result.append(marks)
    finally:
        m._band, m._energy, m._pick = old
    return comparison+result, clock


def score(marks, peaks, t, s, u, v):
    if s < t:
        t, s, u, v = s, t, v, u
    raw = any(a < b for a in peaks[abs(peaks-t) <= 16]
              for b in peaks[abs(peaks-s) <= 16])
    stats = [int(raw)]
    for d in marks:
        a, b, both = p.paired(d, t, s, u, v)
        assert both <= raw
        stats.extend((a, b, both, int(bool(p.near(d, t, v))), int(bool(p.near(d, s, u)))))
    return stats


def collect(data):
    m, links = p.imports()
    functions = fitters(m, links)
    out = []
    primary_counts = Counter()
    for path, code, day, meta in data:
        x = p.read(path)
        cal, signals, amp, a, centers, ua = p.inject(x, m, links, meta)
        bg, _ = run(x, cal, m, links, functions)
        one, _ = run(x+a, cal, m, links, functions)
        for gap in (1, 3, 12):
            pairs = defaultdict(list)
            for lag in (-gap, gap):
                b, ub = p.other(x, centers, signals, amp, lag)
                two, _ = run(x+b, cal, m, links, functions)
                both, ticks = run(x+a+b, cal, m, links, functions, False)
                for i, (t, u, v) in enumerate(zip(centers, ua, ub)):
                    s = t+16*lag
                    check = [bool(p.near(aa, t, u) and p.near(bb, s, v)
                                  and not p.near(nn, t, u) and not p.near(nn, s, v))
                             for aa, bb, nn in zip(one, two, bg)]
                    use = all(check[:2])
                    primary_counts[lag] += use
                    if use:
                        pairs[i].append((all(check), score(both, ticks, t, s, u, v)))
            for i, trials in sorted(pairs.items()):
                if len(trials) == 2:
                    strict = all(a for a, _ in trials)
                    mean = np.mean([b for _, b in trials], axis=0)
                    out.append((code, day, gap, i, strict, mean))
    print("one-order counts", sorted(primary_counts.items()))
    assert primary_counts == {-12:612, -3:635, -1:637, 1:636, 3:620, 12:595}
    return out


def summary(records):
    bins = defaultdict(list)
    for code, day, _, _, _, vector in records:
        bins[code, day].append(vector)
    return {k:(len(v), np.mean(v, axis=0)) for k, v in bins.items()}


def gates(v):
    return bool(v[0] >= .90), bool(v[2]-v[1] >= .50 and v[11]-v[12] >= .50), bool(
        v[8] >= .8 and v[8]-v[3] >= .50)


def check(data, inputs):
    print("paired slots, raw, then original/center/backward(E L both E-as-L L-as-E), percent")
    tests = []
    for gap in (1, 3, 12):
        sel = [r for r in data if r[2] == gap and p.GRID[r[3]][2] == 1]
        if not sel:
            print(gap, "no support")
            tests.append(False)
            continue
        days = summary(sel)
        means, pooled = p.avg(days)
        print(gap, "pooled", len(sel), p.show(pooled))
        for c in sorted(p.NAMES):
            eligible = [r for r in sel if r[0] == c]
            total = sum(r[0] == c for r in data if r[2] == gap)
            qualifying = sum(1 for (k, _), (n, _) in days.items() if k == c and n >= 2)
            before = 8*sum(k == c for _, k, _, _ in inputs)
            print(" ", c, "all levels", total, "equal before after strict days",
                  before, len(eligible), sum(r[4] for r in eligible), qualifying,
                  p.show(means[c]) if c in means else "NA")
            tests.append(qualifying >= 4)
        if gap != 3:
            passes = [all(v[j] >= .90 if gap == 12 else v[j] <= .10 for j in (3, 8, 13))
                      for v in means.values()]
            tests.append(len(passes) == 3 and all(passes))
            print("control", gap, all(passes))
            continue
        omit = np.array([p.avg(days, day)[1] for day in sorted({d for _, d in days})])
        print("omit minimum", p.show(omit.min(axis=0)))
        print("omit maximum", p.show(omit.max(axis=0)))
        passed = np.all([gates(v) for v in [*means.values(), *omit]], axis=0)
        print("peak gate, reversal, center", *map(bool, passed))
        tests.extend(passed)
        for label, subset in (
            ("strict", [r for r in sel if r[4]]),
            ("angle-30", [r for r in sel if p.GRID[r[3]][1] == 30]),
            ("angle-90", [r for r in sel if p.GRID[r[3]][1] == 90]),
            ("B-half", [r for r in data if r[2] == gap and p.GRID[r[3]][2] == .5]),
            ("B-double", [r for r in data if r[2] == gap and p.GRID[r[3]][2] == 2])):
            print(label, len(subset), p.show(p.avg(summary(subset))[1]) if subset else "NA")
    print("all gates", all(tests))


if __name__ == "__main__":
    assert __debug__
    files = Path(sys.argv[1])
    inputs = p.inputs(files)
    check(collect(inputs), inputs)
