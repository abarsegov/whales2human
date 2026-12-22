"""3682d70c. python -I switch_factor.py coda_context.py S19A.csv"""
from collections import Counter
import csv
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss

LABELS = "10i 1+1+3 4R2 5R3 6R 9i 8R 5R1 3D 6i 1+31 10R 5R2 7i 7C 2+3 7D1 7D2 9R 3R 4R1 8D 4D".split()
COUNT = {k: int(re.match(r"\d+", k)[0]) for k in LABELS}
COUNT.update({"1+1+3": 5, "2+3": 5, "1+31": 4})
GRID = {f"{k}/{b}" for k in LABELS for b in range(5)}


def audit(rows, path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        raw = dict(enumerate(csv.DictReader(f), 2))
    assert set(r["kind"] for r in rows) == set(LABELS)
    wrong, short = Counter(), Counter()
    for r in rows:
        row = raw[r["row"]]
        assert (row["Tag"], row["guy_coda_type"]) == (r["tag"], r["kind"])
        n = int(float(row["nClicks"]))
        mismatch = n != COUNT[r["kind"]]
        tiny = any(0 < float(row[f"ICI{i}"] or 0) <= .002 for i in range(1, 41))
        r["clean"] = not (mismatch or tiny)
        if mismatch:
            wrong[r["kind"], n] += 1
        if tiny:
            short[r["tag"]] += 1
    print("nominal vs marked count mismatches", sum(wrong.values()), sorted(wrong.items()))
    print("positive gap up to 2ms", sum(short.values()), sorted(short.items()))
    print("retained marks", sum(r["clean"] for r in rows), "/", len(rows))


def factor(src, rows, ts):
    day, sw, forecasts, err = ss.forecast(src, rows, ts, False)
    gains = ss.gains(sw, forecasts)
    ok = np.array([t["B"] for t in ts])
    all_day = np.array([t["day"] for t in ts])
    assert np.array_equal(day, all_day[ok])
    clean = np.array([all(rows[k]["clean"] for k in t["own"] + t["par"] + [t["k"]])
                      for t in ts if t["B"]])
    change_count = np.zeros(len(day), dtype=bool)
    out = np.zeros((len(day), 7))
    for held in sorted(set(day)):
        tok, V = src.tokens(rows, held, False)
        vocab = sorted(set(tok)) + sorted(GRID - set(tok))
        assert V == len(vocab) == len(GRID) == 115
        kind = np.array([v.split("/")[0] for v in vocab])
        size = np.array([COUNT[k] for k in kind])
        dur = np.array([v.split("/")[1] for v in vocab])
        idx = np.flatnonzero(ok & (all_day == held))
        test = np.flatnonzero(day == held)
        fit = ok & (all_day != held)
        ref = src.experts(rows, ts, held, tok, V, {})
        pmf, z = ss.all_tokens(src, rows, ts, held, tok, V, idx)
        assert np.array_equal(np.array(vocab)[z], tok)
        old = z[[ts[i]["own"][-1] for i in idx]]
        actual = z[[ts[i]["k"] for i in idx]]
        use = old != actual
        assert np.array_equal(use, sw[test])
        change_count[test] = size[old] != size[actual]
        y = actual[use]
        rr = np.arange(len(idx))
        C = size[y, None] == size
        T = kind[y, None] == kind
        Q = C & (dur[y, None] == dur)
        scores = []
        for j, model in enumerate(ss.MODELS):
            names = ("G",) + src.MODELS[model]
            design = np.stack([ref[k] for k in names], axis=1)
            w = src.fit(design[fit])
            mat = sum(v * pmf[k] for v, k in zip(w, names))
            assert np.max(abs(mat.sum(1)-1)) < 1e-10 and np.all(mat > 0)
            empty = mat[:, len(set(tok)):]
            assert not empty.size or np.all(empty == empty[:, :1])
            py, pr = mat[rr, actual], mat[rr, old]
            err = max(err, abs(py-design[idx]@w).max(), abs(py-forecasts[2*j, test]).max(),
                      abs(pr-forecasts[2*j+1, test]).max())
            mat[rr, old] = 0.
            dist = mat[use] / (1-pr[use, None])
            assert np.all(abs(dist.sum(1)-1) < 1e-8)
            scores.append(np.column_stack([dist[np.arange(len(y)), y],
                                           *[(dist*m).sum(1) for m in (C, T, Q)]]))
        Y, c, t, q = np.log2(scores[1]/scores[0]).T
        out[test[use]] = np.column_stack([Y, c, Y-c, t-c, Y-t, q-c, Y-q])
    assert err < 1e-11
    assert np.isfinite(out).all()
    for cols in ([0], [1, 2], [1, 3, 4], [1, 5, 6]):
        assert np.max(abs(gains[:, 2]-out[:, cols].sum(1))) < 1e-10
    print("max probability difference", f"{err:.3g}", "all returns / changes", len(day), sw.sum())
    return day, sw, change_count, clean, gains, out


def report(label, day, mask, value, minimum=10, detail=False):
    groups = [d for d in sorted(set(day)) if np.sum((day == d) & mask) >= minimum]
    used = mask & np.isin(day, groups)
    print(label, "all / qualified / dates", mask.sum(), used.sum(), len(groups))
    if not groups:
        return None
    a = np.stack([value[mask & (day == d)].mean(0) for d in groups])
    if detail:
        for d, v in zip(groups, a):
            print(d, sum(mask & (day == d)), ss.fmt(v))
    print("mean", ss.fmt(a.mean(0)), "positive", *(a > 0).sum(0))
    print("pooled qualified", ss.fmt(value[used].mean(0)), "all pooled", ss.fmt(value[mask].mean(0)))
    indices = np.random.default_rng(1).integers(len(a), size=(10000, len(a)))
    lo, hi = np.percentile(a[indices].mean(1), [2.5, 97.5], axis=0)
    print("percentile low", ss.fmt(lo), "high", ss.fmt(hi))
    if len(a) >= 2:
        drop = (a.sum(0)-a)/(len(a)-1)
        print("omit low", ss.fmt(drop.min(0)), "high", ss.fmt(drop.max(0)))
    return a, lo, used


def main(code, path):
    src, rows = ss.read(code, path)
    audit(rows, path)
    checks = []
    for omit in ("", "sw061b", "sw103a"):
        sample = [r for r in rows if r["tag"] != omit]
        if omit:
            assert len(sample) < len(rows)
        print("omission", omit or "none")
        ts = ss.sample(src, sample, True)
        day, sw, changed, clean, gain, out = factor(src, sample, ts)
        print("all returns: joint binary destinationContribution")
        report("all", day, np.ones(len(day), bool), gain[:, :3])
        print("changes: destination count within type|count bin|type bin|count type|count+bin")
        a, lo, used = report("changes", day, sw, out, detail=not omit)
        if not omit:
            assert (len(day), sw.sum(), used.sum(), len(a)) == (2399, 776, 740, 9)
            assert abs(a[:, 0].mean()-.181398) < 1e-6
            checks.extend([a[:, 2].mean() >= .05, lo[2] > 0, (a[:, 2] > 0).mean() >= .7])
            for name, mask in [("count changes", changed), ("same count", ~changed)]:
                report(name, day, used & mask, out, minimum=1)
                print("contribution to 9-date gain", ss.fmt(np.mean([
                    (out[(day == d) & used] * mask[(day == d) & used, None]).mean(0)
                    for d in sorted(set(day[used]))], 0)))
            b, _, _ = report("clean test histories and targets", day, sw & clean, out)
            checks.append(b[:, 2].mean() > 0)
        else:
            checks.append(a[:, 2].mean() > 0)
    print("threshold, lower, signs, clean, omit061, omit103", *checks, "pass", all(checks))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
