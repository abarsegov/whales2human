"""401370bf. python -I opening_history.py partner-loss.py sperm-whale-dialogues.csv"""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from opening_reference import scorer

POSITIONS = ["B2", "B1", "A2", "A1", "target"]


def recover(lib, path):
    data = lib["load"](path)
    grouped = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as src:
        for number, raw in enumerate(csv.DictReader(src), 2):
            grouped[raw["REC"]].append((number, raw))
    index = {}
    for rec, group in data.items():
        for call, (n, raw) in zip(group, grouped[rec], strict=True):
            assert float(raw["TsTo"]) == call["t"] and float(raw["ICI1"]) == call["open"]
            index[id(call)] = n
    eligible, _ = lib["build"](data)
    rows, twins = lib["second_views"](eligible)
    assert (len(eligible), len(rows), len(twins)) == (663, 631, 32)
    witnesses = []
    for v in rows:
        rec, role = v["group"]
        current = v["call"]
        t = current["t"]
        ordered = sorted(grouped[rec], key=lambda pair: float(pair[1]["TsTo"]))
        own, partner = [], []
        for number, raw in ordered:
            start = float(raw["TsTo"])
            end = start+float(raw["Duration"])
            short = float(raw["ICI1"])
            label = int(raw["Whale"])
            if label == role and start < t:
                own.append((number, short, start+short))
            if label == 3-role and end <= t:
                partner.append((number, short, start+short))
        last = own[-2:]+partner[-2:]
        b2, b1, a2, a1 = [x[1] for x in last]
        rebuilt = np.log([b1, b1/b2, a1/a2, a1/b1, current["open"]/b1])
        stored = [v["own"][0], v["own"][1], v["partner"][0], v["match"], v["y"]]
        np.testing.assert_allclose(rebuilt, stored, atol=1e-12, rtol=0)
        witnesses.append(last+[(index[id(current)], current["open"], t)])
    return rows, np.array(witnesses)


def fit(lib, features, y, day, dates, allowed):
    fitted = np.empty(len(y))
    for held in dates:
        tr = (day != held) & allowed
        te = day == held
        d, membership, counts = np.unique(day[tr], return_inverse=True, return_counts=True)
        assert len(d) >= 2
        w = 1./counts[membership]/len(d)
        fitted[te] = lib["fit_predict"](features[tr], y[tr], w, features[te], True)
    return abs(y-fitted)


def evaluate(lib, own, wider, y, day, dates, allowed, check):
    out = []
    for x in [own, wider]:
        err = fit(lib, x, y, day, dates, allowed)
        assert np.isfinite(err).all()
        if check:
            ds = sorted(set(day[allowed]))
            replay = lib["score"](x[allowed], y[allowed], day[allowed], ds, True)
            np.testing.assert_allclose([err[allowed & (day == d)].mean() for d in ds],
                                       replay, atol=1e-10, rtol=0)
        out.append(err)
    return np.column_stack((*out, abs(y)))


def report(label, errors, ix, day, dates):
    by_date = np.stack([errors[ix & (day == d)].mean(0) for d in dates])
    assert np.isfinite(by_date).all()
    gain = by_date[:, 0]-by_date[:, 1]
    omit = (gain.sum()-gain)/(len(dates)-1)
    print(label, ix.sum(), len(dates), *np.round(by_date.mean(0), 8), round(gain.mean(), 8),
          int(sum(gain > 0)), *np.round([min(omit), max(omit)], 8))
    return gain


def run(script, path):
    lib = scorer(script)
    rows, witnesses = recover(lib, path)
    day = np.array([v["date"] for v in rows])
    dates = sorted(set(day))
    y = np.array([v["y"] for v in rows])
    own = np.array([v["own"] for v in rows])
    wider = np.array([v["own"]+v["partner"]+[v["match"]] for v in rows])
    full = np.ones(len(day), bool)
    original = evaluate(lib, own, wider, y, day, dates, full, True)
    print("variant n dates own wider copy gain wins min-delete max-delete")
    baseline = report("original", original, full, day, dates)
    assert len(dates) == 13 and (baseline > 0).sum() == 8 and round(baseline.mean(), 5) == .00109
    np.testing.assert_allclose(np.mean([original[day == d].mean(0) for d in dates], axis=0),
                               [.17904506, .17795099, .17583662], atol=1e-8, rtol=0)
    times = witnesses[:, :, 2]
    late = times[:, :4] > times[:, 4:5]
    print("future predictor count", late.sum(), "by position", *late.sum(0))
    flags = witnesses[:, :, 1] <= .001
    for j, name in enumerate(POSITIONS):
        print(name, int(flags[:, j].sum()), "source rows", *sorted(set(witnesses[flags[:, j], j, 0].astype(int))))
    clean = ~flags[:, :4].any(axis=1)
    future = flags[:, 4]
    print("predictor exposures", sum(~clean), "short outcomes kept", sum(clean & future))
    print("short targets, source row and date-weighted contributions to own loss and gain")
    for i in np.flatnonzero(future):
        denom = len(dates)*sum(day == day[i])
        print(int(witnesses[i, 4, 0]), day[i], round(original[i, 0]/denom, 8),
              round((original[i, 0]-original[i, 1])/denom, 8))
    if np.any(late):
        print("time check failed, withhold past-only interpretation")
        return
    if clean.all():
        print("no affected histories")
        return
    ds = sorted(set(day[clean]))
    raw = report("same-days", original, full, day, ds)
    frozen = report("clean-score", original, clean, day, ds)
    refit = evaluate(lib, own, wider, y, day, dates, clean, True)
    new = report("clean-refit", refit, clean, day, ds)
    strict = evaluate(lib, own, wider, y, day, dates, clean & ~future, True)
    extra = report("training-outcome-guard", strict, clean, day, ds)
    print("date n-exposed original clean-score clean-refit training-outcome-guard")
    for i, d in enumerate(ds):
        print(d, sum((day == d) & ~clean), *np.round([v[i] for v in (raw, frozen, new, extra)], 8))
    for name, delta in [("test composition", frozen-raw), ("training", new-frozen),
                        ("total", new-raw), ("training label", extra-new)]:
        i = int(np.argmax(abs(delta)))
        print(name, "mean delta", round(delta.mean(), 8), "largest absolute date", ds[i], round(delta[i], 8))
    print("falls to half or less", bool(new.mean() <= .5*raw.mean()))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
