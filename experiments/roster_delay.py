"""Which competitors would still be pending at different reporting delays?"""
from bisect import bisect_right
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "join-blind" / "run.py"
assert sha256(SOURCE.read_bytes()).hexdigest() == (
    "36b3d08ba1a6f01f54d3969ed7d00b5a64a881f279a52cdcee6f68b91fca2baa")
api = runpy.run_path(str(SOURCE))
at_delay = runpy.run_path(str(HERE / "jlt_verify.py"))["at_delay"]
S, K, P = api["S"], api["K"], api["P"]
EX, UNC, START = (api[k] for k in ("EXPIRED", "UNCERTAIN", "START"))
MS = S // 1000
GRID = (0, 50, 100, 200, 250, 500, 750, 1000)


def recover(root):
    with redirect_stdout(StringIO()):
        live = api["panel"](root, True)
        saved = api["survivors"](live, api["panel"](root, False))
        btimes = {tag: b for tag, _, b, _, _ in api["streams"](root)}
    assert len(live) == 1308 and sum(len(s.x) for s in live) == 188894
    assert len(saved) == 1304 and len({s.group for s in saved}) == 12
    fits = api["fit"](saved, {"K": K, "KP": K+[P]})
    print("1308 returns, 188894 entries, 1304 targets, 12 held-out groups")
    cases, controls = [], []
    for s in live:
        if s.x[0, EX]:
            continue
        x, z = (s.x[:, cols] @ fits[key][0][s.group]
                for key, cols in (("K", K), ("KP", K+[P])))
        b = btimes[s.tag]
        ages = []
        for anchor in s.anchors:
            k = bisect_right(b, anchor)
            assert b[k-1] == anchor
            age = max(0, anchor+s.e-b[k]) if k < len(b) else 0
            assert 0 <= age <= S
            ages.append(age)
        expired = np.array([v > 0 for v in ages])
        started = s.x[:, START].astype(bool)
        assert not expired[0] and np.array_equal(expired, s.x[:, EX])
        assert not (started & ~expired).any()
        def gain(mask):
            return api["logp"](z[mask])-api["logp"](x[mask])
        controls.append([sum(started), sum(expired & ~started),
                         gain(~expired), gain(~expired | started), gain(~started),
                         gain(np.ones(len(x), bool))])
        cases.append((s, b, x, z, ages))
    controls = np.array(controls)
    assert len(cases) == 1304 and list(controls[:, :2].sum(axis=0)) == [50595, 5450]
    vs = controls[:, 2:].mean(axis=0)
    np.testing.assert_allclose(vs, [.00639626, -.02663943, .00781828, -.02526283],
                               rtol=0, atol=1e-7)
    print("added hidden start 50595, continuation only 5450")
    print("none / start / continuation / both", *(f"{v:+.8f}" for v in vs))
    return cases


def curves(cases, restriction="all"):
    out = []
    for s, b, a, z, age in cases:
        if restriction == "trim" and s.x[0, UNC]:
            continue
        if restriction == "long" and s.e <= 2*S:
            continue
        keep = np.ones(len(age), bool)
        if restriction == "trim":
            keep = s.x[:, UNC] == 0
        if restriction == "start":
            keep = (s.x[:, EX] == 0) | (s.x[:, START] == 1)
        if restriction == "continuation":
            keep = s.x[:, START] == 0
        # Stable ordering keeps the scored wait first. The age of each
        # alternative is an integer at the original clock precision.
        ix = sorted(np.flatnonzero(keep), key=age.__getitem__)
        assert ix[0] == 0 and age[0] == 0
        times = [age[i] for i in ix]
        def logden(v):
            return np.logaddexp.accumulate(v[ix]-v[0])
        gain = logden(a)-logden(z)
        # All steps at a shared age are added before the gain is inspected.
        jumps = np.diff(gain, prepend=0.)
        anchors = [s.anchors[i] for i in ix]
        out.append((s.group, times, jumps, (b, anchors, s.e, a[ix], z[ix])))
    return out


def direct(rows, ticks, weights):
    checks = [at_delay(*r[-1], ticks) for r in rows]
    n = sum(v[0] for v in checks)
    g = sum(w*v[1] for v, w in zip(checks, weights))
    return n, g


def scan(label, rows, equal=False, primary=False):
    freq = Counter(r[0] for r in rows)
    w = [1/(len(freq)*freq[r[0]]) if equal else 1/len(rows) for r in rows]
    changes, sizes = defaultdict(float), Counter()
    for (_, times, jumps, _), weight in zip(rows, w):
        sizes.update(times)
        for age, delta in zip(times, jumps * weight):
            changes[age] += delta
    grid = sorted(changes)
    assert grid[0] == 0 and grid[-1] <= S
    score = np.cumsum([changes[t] for t in grid])
    n = np.cumsum([sizes[t] for t in grid])
    down = [i for i, g in enumerate(score) if g <= 0 and (i == 0 or score[i-1] > 0)]
    up = [i for i in range(1, len(grid)) if score[i] > 0 >= score[i-1]]
    close = np.abs(score) <= 1e-10
    q = bisect_right(grid, 250*MS)-1
    smallest = min(score[:q+1])
    verdict = "reject" if smallest < -1e-10 else "pass" if smallest > 1e-10 else "unresolved"
    def ms(i):
        return f"{grid[i]/MS:.6f}" if i is not None else "none"
    print(label, "n", len(rows), "steps", len(grid)-1, "first_ms",
          ms(down[0] if down else None), "persistent_ms",
          ms(down[-1] if down and score[-1] <= 0 else None),
          "returns_positive", len(up), "close", int(close.sum()),
          "gain250", f"{score[q]:+.8f}", "min_to250", f"{smallest:+.8f}", verdict)
    if up:
        print("positive_again_ms", *(ms(i) for i in up))
    if primary:
        crossing = sorted(down+up)
        checks = set(ms0*MS for ms0 in GRID)
        for i in sorted(set(crossing[:1]+crossing[-1:])):
            t = grid[i]
            if t:
                checks.update((t-1, t))
                print("boundary_ms", ms(i), "tied", sizes[t],
                      "before_after", f"{score[i-1]:+.10f}", f"{score[i]:+.10f}")
        for t in sorted(checks):
            i = bisect_right(grid, t)-1
            k, g = direct(rows, t, w)
            assert k == n[i] and abs(g-score[i]) < 1e-10
            if t % MS == 0 and t//MS in GRID:
                print("ms", t//MS, "added", k-n[0], "gain", f"{g:+.8f}")
        print("direct histories and log normalizers agree at", len(checks), "delays")
    return verdict


def sensitivity(cases):
    full = curves(cases)
    reference = scan("all", full)
    checks = [scan("equal_folds", full, equal=True)]
    for group in sorted({r[0] for r in full}):
        checks.append(scan("without_"+group, [r for r in full if r[0] != group]))
    for restriction in ("trim", "long", "start", "continuation"):
        checks.append(scan(restriction, curves(cases, restriction)))
    print("different verdicts", sum(v != reference for v in checks), "of", len(checks))


if __name__ == "__main__":
    root, mode = sys.argv[1:]
    assert mode in ("support", "primary", "stress")
    cases = recover(Path(root))
    if mode == "primary":
        scan("all", curves(cases), primary=True)
    if mode == "stress":
        sensitivity(cases)
