"""What extra information about the non-wearer is supplied by five coincident marks?"""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from math import exp, fsum, log
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE / "join-blind" / "run.py"
assert sha256(PARENT.read_bytes()).hexdigest() == (
    "36b3d08ba1a6f01f54d3969ed7d00b5a64a881f279a52cdcee6f68b91fca2baa")
api = runpy.run_path(str(PARENT))
scalar = runpy.run_path(str(HERE / "stc_verify.py"))["history"]
S = api["S"]


def recover(root):
    with redirect_stdout(StringIO()):
        data = api["panel"](root, True)
        streams = list(api["streams"](root))
    assert len(data) == 1308 and len({s.group for s in data}) == 12
    original = np.vstack([s.x for s in data])
    assert len(original) == 188894
    ties = [(tag, t) for tag, a, b, u, _ in streams for t in sorted(set(a) & set(b))]
    assert len(ties) == 5 and len(streams) == 22
    where = defaultdict(list)
    total = 0
    for s in data:
        for v in s.anchors:
            where[s.tag].append((total, v, s.e))
            total += 1
    # Per-tag completions can be checked once and reused across masks.
    changes = {}
    for tag, a, b, u, _ in streams:
        unshared = set(u).difference(b)
        bits = {1 << j: t for j, (key, t) in enumerate(ties) if key == tag}
        assert unshared.union(bits.values()) == set(a)
        local = sorted({m & sum(bits) for m in range(32)})
        rows = where[tag]
        for mask in local:
            proposed = sorted(unshared | {t for bit, t in bits.items() if bit & mask})
            # Pooled marks and all wearer marks stay fixed.
            assert set(proposed) | set(b) == set(u)
            predictor = api["predictors"](proposed, b, u, True)
            edits = []
            for i, v, e in rows:
                old = original[i]
                # All-credit scalar check on every entry. A changed mark
                # before t-61s cannot affect any start or end in [t-60s,t-1s).
                if mask == sum(bits):
                    assert scalar(a, v+e, S) == tuple(old[1:4])
                    continue
                if not any(S < v+e-t <= 61*S for t in bits.values()):
                    continue
                r = predictor(v, e)
                assert r[0] == old[0] and tuple(r[4:13]) == tuple(old[4:13])
                h = tuple(r[1:4])
                assert scalar(proposed, v+e, S) == h
                if h != tuple(old[1:4]):
                    edits.append((i, h))
            changes[tag, mask] = tuple(edits)
    assert sum(map(len, where.values())) == len(original)
    designs = {}
    for mask in range(32):
        edit = []
        for tag, *_ in streams:
            subset = sum(1 << j for j, (key, _) in enumerate(ties) if key == tag)
            edit.extend(changes[tag, mask & subset])
        designs[mask] = tuple(sorted(edit))
    assert not designs[31]
    sizes = np.array([len(s.x) for s in data])
    starts = np.cumsum(sizes)-sizes
    print("22 views, 5 ties on", len(set(tag for tag, _ in ties)), "tags, 1308 starts,",
          len(original), "entries, 12 held-out groups")
    print("32 completions, distinct designs", len(set(designs.values())))
    for label, affected in (("subtract", {i for i, _ in designs[0]}),
                            ("any", {i for desc in designs.values() for i, _ in desc})):
        sets = {int(j) for j in np.searchsorted(starts, sorted(affected), side="right")-1}
        print(label, "changed entries", len(affected), "targets", len(affected & set(starts)),
              "sets", len(sets), "groups", len({data[j].group for j in sets}))
    print("changed entries by number of retained credits (min and max)")
    for r in range(6):
        counts = [len(v) for k, v in designs.items() if k.bit_count() == r]
        print(r, min(counts), max(counts))
    return data, original, designs


def normalized(z):
    top = max(z)
    return float(z[0]-top)-log(fsum(exp(float(t-top)) for t in z))


def fit(data, original, edits):
    x = original.copy()
    for i, h in edits:
        x[i, 1:4] = h
    offset = 0
    rows = []
    for s in data:
        stop = offset+len(s.x)
        rows.append(api["Set"](s.date, s.tag, s.line, s.e, s.anchors, x[offset:stop]))
        offset = stop
    assert offset == len(x)
    models = {"K": api["K"], "KP": api["K"]+[api["P"]]}
    result = api["fit"](rows, models)
    scores = []
    for key in models:
        y = api["values"](result, key)
        direct = [normalized(z) for z in result[key][1]]
        np.testing.assert_allclose(y, direct, rtol=0, atol=1e-10)
        scores.append(y)
    return np.array(scores)


def detail(label, y, groups):
    by = [y[groups == g].mean() for g in np.unique(groups)]
    omit = [y[groups != g].mean() for g in np.unique(groups)]
    print(label, "mean", f"{y.mean():+.10f}", "equal_group", f"{np.mean(by):+.10f}",
          "omit_range", f"{min(omit):+.10f}", f"{max(omit):+.10f}",
          "max_abs_start", f"{max(abs(y)):.10f}")


def evaluate(data, original, designs, mode):
    groups = np.array([s.group for s in data])
    assert len(set(designs.values())) > 1
    count = Counter(designs.values())
    cache = {}
    for mask in ([0, 31] if mode == "primary" else range(32)):
        d = designs[mask]
        if d not in cache:
            cache[d] = fit(data, original, d)
    bare, both = cache[designs[0]], cache[designs[31]]
    np.testing.assert_allclose(both.mean(axis=1), [-4.32357697, -4.32361841],
                               rtol=0, atol=1e-7)
    print("log scores per start, nats")
    if mode == "primary":
        for label, scores in (("all", both), ("subtract", bare)):
            print(label, "K KP", *(f"{z:+.10f}" for z in scores.mean(axis=1)))
            detail(label+"_restart", scores[1]-scores[0], groups)
        for name, y in zip(("K", "KP"), both-bare):
            detail("all_minus_subtract_"+name, y, groups)
        print("material_loss", bool((both[1]-bare[1]).mean() >= .001))
    else:
        assert sum(count.values()) == 32
        for d, scores in cache.items():
            gains = scores-bare
            delta = scores[1]-scores[0]
            print("masks", count[d], "changed_from_all", len(d),
                  "K_diff", f"{gains[0].mean():+.10f}", "KP_diff", f"{gains[1].mean():+.10f}",
                  "restart", f"{delta.mean():+.10f}")
        effects = np.array([s-bare for s in cache.values()])
        restarts = np.array([s[1]-s[0] for s in cache.values()])
        for name, y in (("K", effects[:, 0]), ("KP", effects[:, 1]), ("restart", restarts)):
            omit = np.array([y[:, groups != g].mean(axis=1) for g in np.unique(groups)])
            print(name, "range", f"{min(y.mean(1)):+.10f}", f"{max(y.mean(1)):+.10f}",
                  "all_omissions", f"{omit.min():+.10f}", f"{omit.max():+.10f}")
        print("restart_both_signs", bool(min(restarts.mean(1)) < 0 < max(restarts.mean(1))),
              "material_loss_any", bool(max(effects[:, 1].mean(1)) >= .001))
    print("independent scalar log scores agree")


if __name__ == "__main__":
    root, mode = sys.argv[1:]
    assert mode in ("support", "primary", "stress")
    data, original, designs = recover(Path(root))
    if mode == "support":
        print("scalar reconstruction and all-credit representation agree")
    else:
        evaluate(data, original, designs, mode)
