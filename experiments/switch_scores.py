"""1fbe54a8. python -I switch_scores.py coda_context.py S19A.csv"""
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

PIN = "363fe2d7c76656285e742ffc8e792bbfc767290d04ac3ebd5ec791ff25ee01a0"
MODELS = ["own8", "own8+partner"]


def read(code, path):
    if sha256(code.read_bytes()).hexdigest() != PIN or code.name != "coda_context.py":
        raise ValueError("Use the pinned coda_context.py")
    sys.path.insert(0, str(code.resolve().parent))
    import coda_context as src
    assert Path(src.__file__).resolve() == code.resolve()
    rows, bad, best = src.load(path)
    assert len(rows) == 3070 and len(best) == 14
    print("excluded by parent", dict(bad))
    with path.open(encoding="utf-8-sig", newline="") as f:
        dates = {}
        for r in csv.DictReader(f):
            if r["Tag"] in best.values():
                v = r["Date"].replace("מרץ", "03").replace("מאי", "05")
                date = datetime.strptime(v, "%d-%m-%Y").date().isoformat()
                assert dates.setdefault(r["Tag"], date) == date
    assert len(set(dates.values())) == 14
    print("date tag marks rec first last")
    for d in sorted(best):
        recs = [r for r in rows if r["day"] == d]
        print(dates[best[d]], best[d], len(recs), len({r["rec"] for r in recs}),
              min(r["t"] for r in recs), max(r["end"] for r in recs))
    return src, rows


def sample(src, rows, expanded):
    ts = src.targets(rows)
    if expanded:
        for t in ts:
            t["B"] = bool(t["par"])
            # The source constructs an unused future column. Give it a placeholder.
            t["fut"] = [t["own"][-1]]
    for t in ts:
        k = t["k"]
        now = rows[k]
        for j in t["own"] + t["par"]:
            r = rows[j]
            assert (r["tag"], r["rec"]) == (now["tag"], now["rec"])
            assert r["end"] <= now["t"] and r["t"] < now["t"]
    return ts


def all_tokens(src, rows, ts, held, tok, V, idx):
    # Reconstruct normalized PMFs without querying the held targets' tokens.
    keys = {k: i for i, k in enumerate(sorted(set(tok)))}
    assert len(keys) <= V
    z = np.array([keys[v] for v in tok])
    training = np.array([r["day"] != held for r in rows])
    g = np.bincount(z[training], minlength=V) + src.ALPHA
    g /= g.sum()
    out = {"G": np.tile(g, (len(idx), 1))}
    for name in ("own", "par"):
        lut = np.zeros((V, V))
        for t in ts:
            if t["day"] == held or (name == "par" and not t["B"]):
                continue
            lut[z[t[name][-1]], z[t["k"]]] += 1
        lut += src.KAPPA * g
        lut /= lut.sum(1, keepdims=True)
        lasts = z[[ts[i][name][-1] for i in idx]]
        out[name+"_rep"] = np.eye(V)[lasts]
        out[name+"_next"] = lut[lasts]
        out[name+"_bag"] = np.stack([np.bincount(z[ts[i][name]], minlength=V)/len(ts[i][name])
                                     for i in idx])
    return out, z


def forecast(src, rows, ts, kind_only):
    day = np.array([t["day"] for t in ts])
    eligible = np.array([t["B"] for t in ts])
    result = np.full((len(ts), 4), np.nan)
    switch = np.zeros(len(ts), dtype=bool)
    err = 0.
    for held in sorted(set(day[eligible])):
        tok, V = src.tokens(rows, held, kind_only)
        ref = src.experts(rows, ts, held, tok, V, {})
        fit = eligible & (day != held)
        idx = np.flatnonzero(eligible & (day == held))
        pmf, z = all_tokens(src, rows, ts, held, tok, V, idx)
        old = z[[ts[i]["own"][-1] for i in idx]]
        actual = z[[ts[i]["k"] for i in idx]]
        switch[idx] = old != actual
        rr = np.arange(len(idx))
        for j, model in enumerate(MODELS):
            names = ("G",)+src.MODELS[model]
            design = np.stack([ref[k] for k in names], axis=1)
            w = src.fit(design[fit])
            assert np.isclose(w.sum(), 1) and min(w) >= 0
            mat = sum(v*pmf[k] for v, k in zip(w, names))
            assert np.max(abs(mat.sum(1)-1)) < 1e-10 and np.all(mat > 0)
            py, pr = mat[rr, actual], mat[rr, old]
            assert np.allclose(py[old == actual], pr[old == actual])
            err = max(err, float(np.max(abs(py-design[idx]@w))))
            assert err < 1e-11
            mat[rr, old] = 0
            assert np.max(abs((mat/(1-pr[:, None])).sum(1)-1)) < 1e-8
            result[idx, 2*j:2*j+2] = np.stack([py, pr], axis=1)
    assert np.isfinite(result[eligible]).all()
    return day[eligible], switch[eligible], result[eligible].T, err


def gains(sw, forecast):
    oy, o, py, p = forecast
    joint = np.log2(py/oy)
    binary = np.log2(np.where(sw, (1-p)/(1-o), p/o))
    dest = np.where(sw, np.log2((py/(1-p))/(oy/(1-o))), 0.)
    brier = (sw.astype(float)-(1-o))**2 - (sw.astype(float)-(1-p))**2
    assert np.max(abs(joint-binary-dest)) < 1e-10
    return np.stack([joint, binary, dest, brier], axis=1)

def fmt(v):
    return " ".join(f"{x:+.7f}" for x in v)


def summarize(label, dates, gain, mask, show_days):
    by = {d: gain[(dates == d) & mask] for d in sorted(set(dates))}
    if show_days:
        for d, values in by.items():
            print(label, d, len(values), fmt(values.mean(0)) if len(values) else "NA")
    qualified = {d: v for d, v in by.items() if len(v) >= 10}
    a = np.stack([v.mean(0) for v in qualified.values()])
    assert np.max(abs(a[:, 0]-a[:, 1]-a[:, 2])) < 1e-10
    m = a.mean(0)
    samples = np.random.default_rng(1).integers(len(a), size=(10000, len(a)))
    lo, hi = np.percentile(a[samples].mean(axis=1), [2.5, 97.5], axis=0)
    pos = (a > 0).sum(0)
    drop = (a.sum(0)-a)/(len(a)-1)
    print(label, "n, qualified n, dates", mask.sum(), sum(map(len, qualified.values())), len(a))
    print("means", fmt(m), "positive", *pos)
    print("low", fmt(lo), "high", fmt(hi))
    print("pooled all", fmt(gain[mask].mean(0)), "pooled qualified", fmt(np.concatenate(list(qualified.values())).mean(0)))
    print("delete min", fmt(drop.min(0)), "max", fmt(drop.max(0)))
    return m, lo, pos/len(a), len(a), qualified


def evaluate(src, rows, name, expanded=True, kind=False, daily=False):
    ts = sample(src, rows, expanded)
    dates, sw, predictions, err = forecast(src, rows, ts, kind)
    gain = gains(sw, predictions)
    print(name, "opportunities", len(ts), "max probability difference", err)
    print("columns joint binary conditional-contribution Brier")
    overall = summarize("all", dates, gain, np.ones(len(sw), dtype=bool), daily)
    change = summarize("switch", dates, gain, sw, daily)
    summarize("repeat", dates, gain, ~sw, False)
    if name == "original":
        assert len(sw) == 2065 and overall[3] == 14 and change[3] == 9
        assert abs(overall[0][0]-.033) < .001 and abs(change[0][0]-.170) < .001
        # The report's +.555 in the switch paragraph is for all targets on 103.
        assert abs(overall[4]["103"][:, 0].mean()-.555) < .001
        use = np.array([t["B"] for t in ts])
        ref, refday, _ = src.run(rows, ts, MODELS, use)
        assert np.array_equal(refday[use], dates)
        refgain = (ref[MODELS[0]]-ref[MODELS[1]])[use]
        assert np.max(abs(refgain-gain[:, 0])) < 1e-9
        refsw = np.zeros(len(ts), bool)
        refsw[use] = sw
        print("source 103 all and switches",
              src.compare(ref, refday, *MODELS)[5]["103"],
              src.compare(ref, refday, *MODELS, refsw)[5]["103"])
    if name == "expanded":
        assert len(sw) == 2399 and abs(overall[0][0]-.042) < .001
    return overall, change


def main(code, path):
    print("versions", sys.version.split()[0], np.__version__)
    src, rows = read(code, path)
    evaluate(src, rows, "original", False, daily=True)
    full, changed = evaluate(src, rows, "expanded", daily=True)
    big = Counter(t["day"] for t in src.targets(rows) if t["par"]).most_common(1)[0][0]
    print("largest expanded", big)
    without, switched = evaluate(src, [r for r in rows if r["day"] != big], "refit")
    evaluate(src, rows, "type-only", kind=True)
    model = full[0][0] >= .05 and full[1][0] > 0 and full[2][0] >= .7
    binary = (full[0][1] > 0 and full[0][3] > 0 and full[1][1] > 0 and full[2][1] >= .7
              and without[0][1] > 0 and without[0][3] > 0)
    dest = changed[0][2] >= .05 and changed[1][2] > 0 and changed[2][2] >= .7 and switched[0][2] > 0
    print("joint, switch, destination", *(bool(v) for v in (model, binary, dest)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
