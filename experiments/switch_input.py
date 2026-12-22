"""53cfd804. python -I switch_input.py coda_context.py S19A.csv"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss
import switch_factor as sf

MODELS = ["own", "count", "type", "countbin", "full", "flex"]
PAIRS = [("full", "count"), ("count", "own"), ("full", "own"),
         ("type", "count"), ("full", "type"), ("countbin", "count"),
         ("full", "countbin"), ("full", "flex"), ("type", "own"),
         ("countbin", "own"), ("flex", "own")]


def groups(vocab, level):
    kind = np.array([v.split("/")[0] for v in vocab])
    count = np.array([str(sf.COUNT[k]) for k in kind])
    bin_ = [v.split("/")[1] for v in vocab]
    key = dict(count=count, type=kind, full=vocab, countbin=[f"{n}/{b}" for n, b in zip(count, bin_)])
    return np.unique(key[level], return_inverse=True)[1]


def partner(src, level, group, z, rowday, day, held, y, histories):
    """Return expert likelihoods for cross-fit rows and PMFs for the test date."""
    V, H = len(group), group.max()+1
    A = (np.arange(H)[:, None] == group).astype(float)
    hist = np.zeros((len(day), H))
    last = np.array([group[z[js[-1]]] for js in histories])
    for i, js in enumerate(histories):
        hist[i] = np.bincount(group[z[js]], minlength=H)/len(js)
    n = 5 if level == "count" else 3
    X = np.zeros((len(day), n))
    held_mats = None
    for test in sorted(set(day)):
        train = (day != held) & (day != test)
        use_marks = (rowday != held) & (rowday != test)
        g = np.bincount(z[use_marks], minlength=V) + src.ALPHA
        g /= g.sum()
        copies = A*g
        copies /= copies.sum(1, keepdims=True)
        lut = np.bincount(last[train]*V + y[train], minlength=H*V).reshape(H, V) + src.KAPPA*g
        lut /= lut.sum(1, keepdims=True)
        at = np.flatnonzero(day == test)
        mats = [copies[last[at]], lut[last[at]], hist[at] @ copies]
        if level == "count":
            uniform = A/A.sum(1, keepdims=True)
            mats.extend([uniform[last[at]], hist[at] @ uniform])
        for j, mat in enumerate(mats):
            assert np.all(mat >= 0) and abs(mat.sum(1)-1).max() < 1e-12
            X[at, j] = mat[np.arange(len(at)), y[at]]
        if held == test:
            held_mats = mats
    return X, held_mats


def predict(src, rows):
    ts = ss.sample(src, rows, True)
    day, sw, base, err = ss.forecast(src, rows, ts, False)
    keep = np.flatnonzero([t["B"] for t in ts])
    histories = [ts[i]["par"] for i in keep]
    rowday = np.array([r["day"] for r in rows])
    clean = np.array([all(rows[k]["clean"] for k in t["own"] + t["par"] + [t["k"]])
                      for t in ts if t["B"]])
    result = {m: np.full((len(day), 2), np.nan) for m in MODELS}
    for held in sorted(set(day)):
        tok, V = src.tokens(rows, held, False)
        vocab = sorted(set(tok)) + sorted(sf.GRID - set(tok))
        ref = src.experts(rows, ts, held, tok, V, {})
        test = np.flatnonzero(day == held)
        fit = day != held
        rr = np.arange(len(test))
        pmf, z = ss.all_tokens(src, rows, ts, held, tok, V, keep[test])
        assert np.array_equal(np.array(vocab)[z], tok) and len(vocab) == V
        y = z[[ts[i]["k"] for i in keep]]
        old = z[[ts[i]["own"][-1] for i in keep]]
        # Training tokens use this outer fold's cuts, not their own held-date cuts.
        assert np.array_equal(y[test] != old[test], sw[test])
        own = ("G",) + src.MODELS["own8"]
        x0 = np.column_stack([ref[k][keep] for k in own])
        fixed = [pmf[k] for k in own]
        designs = {"own": (x0, fixed)}
        for level in ("count", "type", "countbin", "full"):
            X, mats = partner(src, level, groups(vocab, level), z, rowday, day, held, y, histories)
            designs[level] = (np.column_stack((x0, X[:, :3])), fixed + mats[:3])
            if level == "count":
                designs["flex"] = (np.column_stack((x0, X)), fixed + mats)
            if level == "full":
                for j, key in enumerate(("par_rep", "par_next", "par_bag")):
                    assert abs(X[:, j]-ref[key][keep]).max() < 1e-12
                    assert abs(mats[j]-pmf[key]).max() < 1e-12
                # Preserve the identical training array for the pinned full endpoint.
                designs["full"] = (np.column_stack([ref[k][keep] for k in
                                                   ("G",)+src.MODELS["own8+partner"]]), fixed + mats)
        for name, (design, mats) in designs.items():
            w = src.fit(design[fit])
            dist = sum(v*mat for v, mat in zip(w, mats))
            assert np.min(dist) > 0 and abs(dist.sum(1)-1).max() < 1e-10
            actual = dist[rr, y[test]]
            repeat = dist[rr, old[test]]
            err = max(err, abs(actual-design[test]@w).max())
            result[name][test] = np.column_stack((actual, repeat))
    for j, name in enumerate(("own", "full")):
        err = max(err, abs(base[j*2:2*j+2]-result[name].T).max())
    print("max probability discrepancy", f"{err:.3g}", "returns / changes", len(day), sw.sum())
    assert err < 1e-10
    gain = np.stack([ss.gains(sw, np.column_stack((result[b], result[a])).T)[:, :3]
                     for a, b in PAIRS], axis=1)
    assert np.isfinite(gain).all()
    for total, part1, part2 in [(0, 3, 4), (0, 5, 6), (2, 0, 1), (2, 7, 10), (2, 8, 4), (2, 9, 6)]:
        assert abs(gain[:, total]-gain[:, part1]-gain[:, part2]).max() < 1e-10
    return day, sw, clean, gain


def main(code, path):
    src, rows = ss.read(code, path)
    sf.audit(rows, path)
    print("column order", " ".join(a+"-"+b for a, b in PAIRS))
    checks = []
    for omit in ("", "sw061b", "sw103a"):
        print("omitting", omit or "none")
        sample = [r for r in rows if r["tag"] != omit]
        if omit:
            assert len(sample) < len(rows)
        day, sw, clean, gain = predict(src, sample)
        for i, label in enumerate(("joint", "binary")):
            sf.report(label, day, np.ones(len(day), bool), gain[:, :, i])
        dest = gain[:, :, 2]
        a, lo, used = sf.report("destination", day, sw, dest, detail=not omit)
        if not omit:
            assert (len(day), sw.sum(), used.sum(), len(a)) == (2399, 776, 740, 9)
            assert abs(a[:, 2].mean()-.181398) < 1e-6
            checks.extend([a[:, 0].mean() >= .05, lo[0] > 0, (a[:, 0] > 0).mean() >= .70,
                           dest[used, 0].mean() > 0, a[:, 7].mean() > 0])
            b, _, _ = sf.report("clean", day, sw & clean, dest)
            checks.append(b[:, 0].mean() > 0)
        else:
            checks.append(a[:, 0].mean() > 0)
    print("threshold, lower, signs, pooled, flex, clean, omit061, omit103", *checks, "pass", all(checks))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
