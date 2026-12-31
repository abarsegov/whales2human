"""Inspect prediction range and the consequences of fixed physical projection."""
import importlib.util
from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile

import numpy as np


spec = importlib.util.spec_from_file_location("visibility", Path(__file__).with_name("visibility.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def audit(model, issues, train, keys, slopes):
    values = np.array([r[model] for r in issues])
    seen = np.array([r["y"] is not None for r in issues])
    distance = abs(values-np.clip(values, 0, 1500))
    x = np.array([[r[k] for k in keys] for r in train])
    test = np.array([[r[k] for k in keys] for r in issues])
    outside = test - np.clip(test, x.min(0), x.max(0))
    moves = outside * [slopes[k] for k in keys]
    for key, col in zip(keys, outside.T):
        if np.any(col):
            print("feature", model, key, np.count_nonzero(col))
    for name, take in (("observed", seen), ("missing", ~seen)):
        d = distance[take]
        z = values[take]
        print(model, name, len(d), np.count_nonzero(np.any(outside[take], axis=1)),
              np.count_nonzero(z < 0), np.count_nonzero(z > 1500), f"{min(z):.3f} {max(z):.3f}")
    if distance.max():
        i = int(np.argmax(distance))
        j = int(np.argmax(abs(moves[i])))
        print("worst", model, "seen" if seen[i] else "missing", f"{values[i]:.3f}",
              keys[j] if moves[i, j] else "within_marginal_ranges", f"{moves[i,j]:.3f}")


def main():
    with tempfile.TemporaryDirectory() as d:
        t, p, tr, issues = v.n.rebuild(Path(d))
        v.ac.history(p, tr+issues)
        with redirect_stdout(io.StringIO()):
            train = p.observed(p.sample(True))
    print("forecast target n any_feature_out below0 above1500 min max")
    for key in ("H", "P"):
        cols = p.MODELS[key]
        _, slopes = p.fit(train, cols, 1)
        audit(key, issues, train, cols, slopes)
    for label in ("hidden", "revealed"):
        print(label)
        if label == "hidden":
            parts = [(None, p.H)]
        else:
            parts = [("now", p.E+("current", "diff", "no_prev")),
                     ("absent", p.E+("stale", "age", "no_fix"))]
        for route, inputs in parts:
            print(route or "all")
            fit, sample = [[r for r in rows if not route or r["route"] == route]
                           for rows in (tr, issues)]
            for key, ext in (("base", ("L",)), ("joint", ("L", "delta"))):
                cols = inputs+ext
                y, slopes = v.n.fit(p, fit, sample, cols)
                for r, pred in zip(sample, y):
                    r[key] = float(pred)
                audit(key, sample, fit, cols, slopes)
        raw, clipped = [], []
        for r in p.observed(issues):
            y = r["y"]
            assert 0 <= y <= 1500
            a = np.array([r["base"], r["joint"]])
            b = np.clip(a, 0, 1500)
            assert np.all((b-y)**2 <= (a-y)**2)
            raw.append((r, list((a-y)**2)))
            clipped.append((r, list((b-y)**2)))
        print("sample rows files blocks rmse0 rmse1 gain_pct lo hi omit_min omit_max")
        v.n.stats(t, "raw", raw)
        v.n.stats(t, "clipped", clipped)
        diff = [v.n.gain(t.pool(t.group(rows).values())) for rows in (raw, clipped)]
        print("delta_pp", f"{diff[1]-diff[0]:.6f}", "sensitive", abs(diff[1]-diff[0]) >= 1)


if __name__ == "__main__":
    main()
