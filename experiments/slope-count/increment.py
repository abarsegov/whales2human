"""FL219. The new series' count never enters the design matrices."""

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import counts


def blocks(rows):
    p = np.array([a.slope for a, b, t in rows])
    o = np.array([b.slope for a, b, t in rows])
    a = np.array([a.n for a, b, t in rows])
    b = np.array([b.n for a, b, t in rows])
    base = np.column_stack([np.ones(len(rows)), p])

    def codes(v, exact=False):
        if exact:
            return np.column_stack([v == j for j in range(5, max(v)+1)])
        return np.column_stack([v == 5, v == 6, v == 7, v >= 8])

    prior = np.column_stack([base, codes(a)])
    pair = np.column_stack([prior, codes(b)])
    exact = np.column_stack([base, codes(a, True), codes(b, True)])
    timing = [[np.log(i.end-i.start), np.log(j.end-j.start),
               np.log1p(t.start-i.end), np.log1p(t.start-j.end)] for i, j, t in rows]
    pace = np.column_stack([pair, a == b, np.array(timing)])
    return {"parent": base, "P-count": prior, "both": pair,
            "exact": exact, "pace": pace}, o


def solve(x, y):
    return np.linalg.lstsq(x, y, rcond=None)[0]


def errors(baseline, cue, target, groups):
    out = np.empty((len(groups), 2))
    coefficients = []
    for g in sorted(set(groups)):
        keep = groups != g
        fit = baseline[keep]
        full = np.column_stack([baseline, cue])
        beta = solve(full[keep], target[keep])
        coefficients.append(beta[-1])
        partial = solve(fit, np.column_stack([target[keep], cue[keep]]))
        yhat, ohat = (baseline @ partial).T
        u = (cue-ohat)[keep]
        v = (target-yhat)[keep]
        assert u@u > 1e-9
        gamma = u@v/(u@u)
        alt = yhat[~keep] + gamma*(cue-ohat)[~keep]
        predictions = full[~keep]@beta
        assert np.allclose(alt, predictions, atol=1e-9, rtol=0)
        assert abs(gamma-beta[-1]) < 1e-9
        out[~keep, 0] = yhat[~keep]
        out[~keep, 1] = predictions
    return (out-target[:, None])**2, coefficients


def compare(err, groups):
    days = np.array([err[groups == g].mean(axis=0) for g in sorted(set(groups))])
    a, b = err.mean(axis=0)
    u, v = days.mean(axis=0)
    return a, b, 100*(1-b/a), 100*(1-v/u), int((days[:, 0] > days[:, 1]).sum())


def inputs(rows):
    groups = np.array(list(map(counts.group, rows)))
    target = np.array([t.slope-p.slope for p, o, t in rows])
    models, cue = blocks(rows)
    return groups, target, models, cue


def panel(name, rows):
    groups, target, models, cue = inputs(rows)
    nd = len(set(groups))
    print(name, len(rows), nd)
    results = {}
    for mode, base in models.items():
        err, coefs = errors(base, cue, target, groups)
        a, b, pooled, equal, pos = compare(err, groups)
        results[mode] = pooled, equal, pos, min(coefs)
        print(mode, f"{a:.8f}", f"{b:.8f}", f"{pooled:+.5f}", f"{equal:+.5f}", pos,
              f"{min(coefs):+.5f}", f"{max(coefs):+.5f}")
    if name == "original":
        assert round(results["parent"][0], 4) == 3.3362
    drop = []
    for g in sorted(set(groups)):
        keep = groups != g
        err, _ = errors(models["both"][keep], cue[keep], target[keep], groups[keep])
        drop.append(compare(err, groups[keep])[2])
    print("refitted deletion %", f"{min(drop):+.6f}", f"{max(drop):+.6f}")
    gain, balanced, pos, low = results["both"]
    return (gain, min(gain, balanced) >= 1 and low > 0 and 5*pos >= 3*nd
            and min(drop) > 0 and results["exact"][0] > 0 and results["pace"][0] > 0)


def main():
    print("baseline MSE-before MSE-after pooled-% equal-date-% positive-dates beta-min beta-max")
    decisions = {name: panel(name, rows) for name, rows in counts.panels().items()}
    print("contour gate", decisions["screen"][1] and all(x[0] > 0 for x in decisions.values()))
    print("joint and training-only residual fits agree")


if __name__ == "__main__":
    main()
