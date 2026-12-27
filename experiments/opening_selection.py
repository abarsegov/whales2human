"""OS-01. Conditional whole-coda reassignments on #3770 part A."""
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
import opening_check

DRAWS = 1999
RULES = ((60, 0, 377027), (60, 30, 377028), (15, 0, 377029))
PIN = "0b4b11c11a098fea6196f0d6b06888f0c6bc3cd2373282ba6bc4e2360ce00fa3"


def inventory(ref, table, may, remote, library=None):
    if library:
        sys.path.insert(0, str(library))
    path = ref / "experiments/click-by-click/score.py"
    assert hashlib.sha256(path.read_text(encoding="utf8").strip().encode()).hexdigest() == PIN
    for f, h in (("inputs.sha256", "dab192fd1443e1a41176ff4dabc7b92cec9c0d8bc9ca98e846005a1542174747"),
                 ("paired-opening.sha256", "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a")):
        assert hashlib.sha256((ref / "experiments" / f).read_bytes()).hexdigest() == h
    mod = runpy.run_path(str(path))
    centres = mod["centres"](mod["s19a"](table))
    data = mod["sheets"](may, "S04", centres) + mod["sheets"](remote, "S62R", centres)
    mod["slips"](data)
    return mod, data


def original(mod, rows):
    cases, _ = mod["pairs"](rows)
    index = {id(c): i for i, c in enumerate(rows)}
    at = {(index[id(a)], index[id(b)]) for a, b, _ in cases}
    early = {(i, j) for i, j in at if rows[j]["t"][0] < rows[i]["t"][1]}
    return at, early


def slope(edges, rows):
    return opening_check.slope(sorted(edges), {i: r["r"][0] for i, r in enumerate(rows)
                                              if r["r"] is not None})


def observe(mod, rows):
    opening_check.selfcheck()
    obs = original(mod, rows)
    alt, early, slip = opening_check.pairs(rows)
    assert obs == (alt, early)
    for group, n, coefficient in zip(obs, (82, 30), (.659, .525)):
        assert len(group) == n
        assert abs(slope(group, rows)-opening_check.slope(group, slip)) < 1e-9
        assert round(slope(group, rows), 3) == coefficient
    return obs


def assignments(rows, width, shift, seed, draws=DRAWS):
    times = np.array([r["t"][0] for r in rows])
    origin = defaultdict(lambda: float("inf"))
    for r, t in zip(rows, times):
        origin[r["rec"]] = min(origin[r["rec"]], t)
    buckets = defaultdict(list)
    for i, r in enumerate(rows):
        k = int((times[i] - origin[r["rec"]] + shift) // width)
        buckets[r["rec"], r["tag"], r["side"], r["label"], len(r["t"]), k].append(i)
    rng = np.random.Generator(np.random.PCG64(seed))
    # Row zero is the observed allocation and consumes no random numbers.
    src = np.tile(np.arange(len(rows), dtype=np.int32), (draws+1, 1))
    movable = np.zeros(len(rows), bool)
    for members in buckets.values():
        if len(members) > 1:
            movable[members] = True
            vals = np.array(members, dtype=np.int32)
            src[1:, members] = rng.permuted(np.tile(vals, (draws, 1)), axis=1)
            assert (np.sort(src[:, members], axis=1) == vals).all()
    return src, movable


def rebuild(rows, src):
    # A column denotes one possible ordered slot pair. Test the latest A
    # first and consume B before applying the echo and alternate screens.
    groups = defaultdict(list)
    start = np.array([r["t"][0] for r in rows])
    duration = np.array([r["t"][-1] - r["t"][0] for r in rows])
    for i, r in enumerate(rows):
        if r["r"] is not None:
            groups[r["rec"], r["tag"], r["label"], len(r["t"])].append(i)
    maxlen = duration[src].max(axis=0)
    indices, keep, early = [], [], []
    cache = {}

    def at(i):
        if i not in cache:
            donors, back = np.unique(src[:, i], return_inverse=True)
            rel = np.array([rows[j]["t"] - start[j] for j in donors])
            cache[i] = (rel+start[i])[back.reshape(-1)]
        return cache[i]

    for items in groups.values():
        ordered = sorted(items, key=lambda j: (-start[j], j))
        for b in items:
            unused = np.ones(len(src), dtype=bool)
            for a in ordered:
                if not (start[a] < start[b] < start[a]+maxlen[a]):
                    continue
                if rows[a]["side"] == rows[b]["side"] and rows[a]["side"] not in ("", "?"):
                    continue
                x, y = at(a), at(b)
                valid = unused & (start[b] < x[:, -1])
                valid &= np.abs(x[:, :, None]-y[:, None, :]).min(axis=(1, 2)) > .003
                unused &= ~valid
                if not any(c not in (a, b) and rows[c]["side"] == rows[a]["side"]
                           and abs(start[c]-start[a]) < 60 for c in items):
                    continue
                valid &= np.ptp(y-x, axis=1) >= .002
                if valid.any():
                    indices.append((a, b))
                    keep.append(valid)
                    early.append(valid & (start[b] < x[:, 1]))
    return np.array(indices), np.array(keep).T, np.array(early).T


def outcomes(rows, src, edges):
    values = np.array([r["r"][0] if r["r"] is not None else np.nan for r in rows])
    x, y = (values[src[:, idx]] for idx in edges.T)
    assert np.isfinite(x).all() and np.isfinite(y).all()
    return x, y


def slopes(x, y, mask):
    w = np.broadcast_to(mask, x.shape)
    n = w.sum(1)
    avg_x = (x*w).sum(1) / np.maximum(n, 1)
    z = (x - avg_x[:, None])*w
    ss = (z*z).sum(1)
    return np.divide((z*y).sum(1), ss, out=np.full(len(n), np.nan), where=(n >= 2) & (ss > 0))


def verify(mod, rows, src, edges, keep, early, x, y):
    for h in range(6):
        moved = []
        for i, j in enumerate(src[h]):
            target, donor = rows[i], rows[j]
            t = donor["t"] - donor["t"][0] + target["t"][0]
            moved.append(dict(target, t=t, g=donor["g"]))
        mod["slips"](moved)
        direct = original(mod, moved)
        a, b, slip = opening_check.pairs(moved)
        assert direct == (a, b)
        for mask, actual in zip((keep, early), direct):
            assert actual == set(map(tuple, edges[mask[h]]))
            estimate = slopes(x[h:h+1], y[h:h+1], mask[h])[0]
            assert abs(slope(actual, moved)-estimate) < 1e-9
            assert abs(opening_check.slope(actual, slip)-estimate) < 1e-9


def limits(v):
    valid = v[np.isfinite(v)]
    if not len(valid):
        return "undefined"
    return "/".join(f"{w:.6f}" for w in np.quantile(valid, [.025, .5, .975]))


def describe(name, x, y, mask, movable, edges, detail=True):
    fixed = slopes(x, y, mask[0])
    rebuilt = slopes(x, y, mask)
    obs = rebuilt[0]
    assert np.isclose(obs, fixed[0], equal_nan=True)
    f, r = fixed[1:], rebuilt[1:]
    n = mask[0].sum()
    can_change = np.sum(mask[0] & movable[edges].all(axis=1))
    valid = int(np.isfinite(r).sum())
    at_least = np.sum(r >= obs-1e-12) if np.isfinite(obs) else -1
    rank = (1+at_least)/(1+valid) if at_least >= 0 else np.nan
    upper = np.quantile(r, .975) if valid == DRAWS else np.nan
    print(name, "n movable", n, can_change, "slope %.6f" % obs,
          "rebuilt", limits(r), "at_least", at_least, "rank %.6f" % rank,
          "missing", DRAWS-valid, DRAWS-np.isfinite(f).sum())
    if detail:
        print(" fixed", limits(f), "reselected-minus-fixed", limits(r-f))
        print(" pairs", limits(mask[1:].sum(axis=1)), "retained", limits(mask[1:, mask[0]].sum(axis=1)))
    return bool(np.isfinite(obs) and np.isfinite(f).all() and obs-upper >= .05), 2*can_change >= n


def main(ref, table, may, remote, library=None):
    if not __debug__:
        raise ValueError("Enable assertions")
    mod, rows = inventory(ref, table, may, remote, library)
    observed = observe(mod, rows)
    print("typed", len(rows), "records", len({r["rec"] for r in rows}),
          "eligible", sum(r["r"] is not None for r in rows))
    for group in observed:
        print("observed", len(group), "units", len({rows[b]["tag"] for _, b in group}),
              "1+1+3", sum(rows[b]["label"][1] == "1+1+3" for _, b in group),
              "explicit sides", sum(all(rows[k]["side"] not in ("", "?") for k in p) for p in group))
    print("quantiles .025/.50/.975, missing rebuilt then fixed")
    decisions = []
    for width, offset, seed in RULES:
        print("BLOCK", width, offset, seed)
        src, movable = assignments(rows, width, offset, seed)
        edges, keep, early = rebuild(rows, src)
        x, y = outcomes(rows, src, edges)
        verify(mod, rows, src, edges, keep, early, x, y)
        origin = np.array([rows[b]["src"] for a, b in edges])
        units = np.array([rows[b]["tag"] for a, b in edges])
        decisions.extend(describe("all", x, y, keep, movable, edges))
        describe("early", x, y, early, movable, edges)
        for kind in ("S04", "S62R"):
            describe(kind, x, y, keep & (origin == kind), movable, edges)
        if seed == RULES[0][2]:
            # Units never represented in any eligible pair leave the full score unchanged.
            for unit in np.unique(units):
                passed, _ = describe("omit " + unit, x, y, keep & (units != unit),
                                     movable, edges, False)
                decisions.append(passed)
    print("observed and first five draws of each rule agree with parent and scalar checks")
    print("observed clears all local controls by .05 with sufficient mobility", all(decisions))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
