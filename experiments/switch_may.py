"""bca031b4. python -I switch_may.py coda_context.py S19A.csv pr1170 data"""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss
import switch_input as si

PINS = {"return_identity.py": "e9ffad118f94a9f4db292a13b4b59d24800ff2aaa4531606923993bc139b9f67",
        "return_identity_transfer.py": "39b5f114c1c385ea710da7e732c727195677db4bbec677283ff0c5e10263bf55",
        "inputs.sha256": "abfb251c4ff4c7c1f829f58b80ade22aa461e92de0a74318303d6a3f29e0c6a4"}
GRID = {f"{n}/{b}" for n in range(2, 11) for b in range(5)}
DATES = ("140", "143")
DISPUTED = ("sw140b_Coda_27", "sw143a_Coda_8")


def load(code, table, parent, data):
    src, rows = ss.read(code, table)
    with table.open(encoding="utf-8-sig", newline="") as f:
        counts = {i: int(float(r["nClicks"])) for i, r in enumerate(csv.DictReader(f), 2)}
    for r in rows:
        r["n"] = counts[r["row"]]
    cuts = np.quantile([r["d"] for r in rows], np.linspace(0, 1, 6)[1:-1])
    print("training quintile boundaries", *cuts)
    for name, digest in PINS.items():
        assert sha256((parent / "experiments" / name).read_bytes()).hexdigest() == digest
    sys.path.insert(0, str(parent.resolve()))
    from experiments import return_identity_transfer as tr
    for mod in (tr, tr.ri):
        assert Path(mod.__file__).resolve().parent == (parent/"experiments").resolve()
    may = tr.sheets(data)
    for d, n, sheets in zip(DATES, (333, 150), (9, 6)):
        assert len(may[d]) == n and len({c.rec for c in may[d]}) == sheets
        print("2018-05-"+("20" if d == "140" else "23"), "test calls", n, "files", sheets,
              "over 10", sum(len(c.gaps) >= 10 for c in may[d]))
        for c in may[d]:
            rows.append(dict(row=c.row, tag=d, day="may", rec=c.rec, t=c.start/tr.ri.S,
                             end=c.end/tr.ri.S, d=(c.end-c.start)/tr.ri.S,
                             who=c.role, focal=False, n=len(c.gaps)+1))
    tok = [f"{min(10, r['n'])}/{np.searchsorted(cuts, r['d'], side='right')}" for r in rows]
    assert set(tok) <= GRID
    return src, rows, tok


def recount(rows, ts, tok, test, weights):
    """Scalar replay using only training records and no frequency tables from the fit."""
    freq = Counter(tok[i] for i, r in enumerate(rows) if r["day"] != "may")
    g = {v: (freq[v]+.5)/(sum(freq.values())+.5*len(GRID)) for v in GRID}
    n = {v: v.split("/")[0] for v in GRID}
    marginal = {k: sum(g[v] for v in GRID if n[v] == k) for k in set(n.values())}
    lut = defaultdict(Counter)
    for t in ts:
        if t["day"] == "may":
            continue
        y = tok[t["k"]]
        lut["own", tok[t["own"][-1]]][y] += 1
        if t["par"]:
            a = tok[t["par"][-1]]
            lut["full", a][y] += 1
            lut["count", n[a]][y] += 1

    def experts(which, bag, v):
        labels = [tok[i] for i in bag]
        if which == "count":
            labels = [n[x] for x in labels]
            copy = [g[v]/marginal[x] if n[v] == x else 0 for x in labels]
        else:
            copy = [float(v == x) for x in labels]
        counts = lut[which, labels[-1]]
        return [copy[-1], (counts[v]+5*g[v])/(sum(counts.values())+5), sum(copy)/len(copy)]

    result = {k: [] for k in weights}
    for i in test:
        t = ts[i]
        for name, w in weights.items():
            pv = []
            for j in (t["k"], t["own"][-1]):
                v = tok[j]
                design = [g[v]] + experts("own", t["own"], v)
                if name != "own":
                    design += experts(name, t["par"], v)
                pv.append(sum(a*b for a, b in zip(w, design, strict=True)))
            result[name].append(pv)
    return result


def predict(src, rows, tok):
    ts = ss.sample(src, rows, True)
    keep = np.flatnonzero([t["B"] for t in ts])
    day = np.array([ts[i]["day"] for i in keep])
    test = np.flatnonzero(day == "may")
    train = day != "may"
    at = keep[test]
    idx = np.arange(len(test))
    print("training / test returns", train.sum(), len(test))
    assert train.sum() == 2399
    vocab = sorted(set(tok)) + sorted(GRID-set(tok))
    group = np.array([int(x.split("/")[0])-2 for x in vocab])
    V = len(vocab)
    ref = src.experts(rows, ts, "may", tok, V, {})
    pmf, z = ss.all_tokens(src, rows, ts, "may", tok, V, at)
    assert np.array_equal(np.array(vocab)[z], tok)
    y = z[[ts[i]["k"] for i in keep]]
    last = z[[ts[i]["own"][-1] for i in at]]
    hist = [ts[i]["par"] for i in keep]
    X, mats = si.partner(src, "count", group, z, np.array([r["day"] for r in rows]),
                         day, "may", y, hist)
    preds, weights = {}, {}
    for name in ("own", "count", "full"):
        keys = ("G",) + src.MODELS["own8+partner" if name == "full" else "own8"]
        design = np.column_stack([ref[k][keep] for k in keys])
        dist = [pmf[k] for k in keys]
        if name == "count":
            design = np.column_stack((design, X[:, :3]))
            dist.extend(mats[:3])
        w = weights[name] = src.fit(design[train])
        print("mixture", name, ss.fmt(w))
        mat = sum(a*b for a, b in zip(w, dist, strict=True))
        assert np.min(mat) > 0 and abs(mat.sum(1)-1).max() < 1e-10
        py, pr = mat[idx, y[test]], mat[idx, last]
        assert abs(py-design[test]@w).max() < 1e-11
        preds[name] = np.column_stack((py, pr))
    rebuilt = recount(rows, ts, tok, at, weights)
    err = max(abs(rebuilt[k]-p).max() for k, p in preds.items())
    print("max scalar replay discrepancy", f"{err:.3g}")
    assert err < 1e-11
    switch = last != y[test]
    change = group[last] != group[y[test]]
    gain = np.stack([ss.gains(switch, np.column_stack((preds[a], preds[b])).T)[:, :3]
                     for a, b in [("count", "full"), ("own", "full"), ("own", "count")]], axis=1)
    assert np.max(abs(gain[:, 1]-gain[:, 0]-gain[:, 2])) < 1e-10
    target = [rows[ts[i]["k"]] for i in at]
    dates = np.array([r["tag"] for r in target])
    files = np.array([r["rec"] for r in target])
    gap = np.array([round(x["t"]*1e9)-round(rows[ts[i]["par"][-1]]["end"]*1e9)
                    for x, i in zip(target, at)])
    assert min(gap) >= 0
    return dates, files, gap, switch, change, gain


def main(*args):
    src, rows, tok = load(*args)
    dates, files, gap, sw, changed, gain = predict(src, rows, tok)
    print("columns detailed-count detailed-own count-own")
    all_ = np.ones(len(sw), dtype=bool)

    def show(label, mask, values, detail=True):
        means, sizes = [], []
        for d in DATES:
            subset = values[(dates == d) & mask]
            sizes.append(len(subset))
            means.append(subset.mean(0) if len(subset) else np.full(3, np.nan))
            if detail:
                print(label, d, sizes[-1], ss.fmt(means[-1]))
        means = np.array(means)
        pooled = values[mask].mean(0) if mask.any() else np.full(3, np.nan)
        print(label, "n", *sizes, "mean", ss.fmt(means.mean(0)), "pooled", ss.fmt(pooled))
        return sizes, means, pooled

    for j, name in enumerate(("joint", "binary", "destinationContribution")):
        show(name, all_, gain[:, :, j])
    dest = gain[:, :, 2]
    sizes, a, pooled = show("destination", sw, dest)
    checks = [min(sizes) >= 10, a[:, 0].mean() >= .05, np.all(a[:, 0] > 0),
              pooled[0] > 0, a[:, 1].mean() > 0]
    show("change of count", sw & changed, dest)
    show("bin only", sw & ~changed, dest)
    sheets = sorted({r["rec"] for r in rows if r["day"] == "may"})
    assert len(sheets) == 15 and set(DISPUTED) <= set(sheets)
    for label, use in [("undisputed", ~np.isin(files, DISPUTED)), ("gap250", gap >= 250000000),
                       *[("omit-"+k, files != k) for k in sheets]]:
        sizes, b, _ = show(label, sw & use, dest, detail=not label.startswith("omit-"))
        checks.append(min(sizes) > 0 and b[:, 0].mean() > 0)
    print("n threshold dates pooled own undisputed gap250 each-sheet", *checks, "pass", all(checks))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
