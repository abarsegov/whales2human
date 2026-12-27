"""DE-01. Complete finite two-date substitution bounds for 2729."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys

import numpy as np
import donor_scalar

SOURCE = "e77ffe2054d6a596d656f6a93ee5a1f0176c1c932a3054183f5fee069d4ef898"
TOL = 1e-7  # mm
K, Q = divmod(728, 20)


class Files:
    def __init__(self, csv, mat):
        self.dirs = {".csv": csv, ".mat": mat}

    def __truediv__(self, name):
        return self.dirs[Path(name).suffix] / Path(name).name


def restore(source, parent, files):
    assert sha256(source.read_text(encoding="utf8").strip().encode()).hexdigest() == SOURCE
    runner = runpy.run_path(str(source))
    code = parent / "experiments" / "paired_rowreset.py"
    for name, digest in list(runner["PINS"].items())[:7]:
        assert sha256((code.parent / name).read_bytes()).hexdigest() == digest
    model = runpy.run_path(str(code))
    speeds, data = runner["recover"](model, files)
    days = model["groups"](data[1])
    assert list(days) == ["078", "090", "091"]
    assert list(map(len, days.values())) == [3, 41, 24]
    variants, _ = runner["donors"](data[1], speeds, data[2])
    forecasts, unsupported = runner["forecast"](model, data, 2, variants)
    assert not unsupported[K]
    predictions = {key: v[:, 728] for key, v in forecasts.items()}
    return runner, model, speeds, data, days, predictions


def misses(point, source):
    return int(np.count_nonzero((point < source.min(axis=0) - 1e-12) |
                                (point > source.max(axis=0) + 1e-12)))


def main(source, parent, csv, mat):
    if not __debug__:
        raise ValueError("Enable Python assertions")
    donor_scalar.selfcheck()
    run, model, speeds, data, days, predictions = restore(source, parent, Files(csv, mat))
    _, dates, x, m, signs, _, base, _, y, *_ = data
    assert x.shape == m.shape == (68, 10)
    xcol, mcol = divmod(K, m.shape[1])
    focus = days["078"][2]
    target = y[:, Q]
    errors = {key: 1000 * np.abs(pred - target) for key, pred in predictions.items()}

    def average(values, omit=False):
        return np.mean([values[ix[ix != focus] if omit else ix].mean() for ix in days.values()])

    actual, near = (average(errors[k]) for k in ("authentic", "near"))
    march = (errors["near"] - errors["authentic"])[days["078"]]
    print("replay current nearest and first date advantages mm", "%.5f %.5f" % (actual, near),
          *(f"{v:.5f}" for v in march))
    assert (round(actual, 2), round(near, 2)) == (60.49, 78.71)
    assert list(march.round(2)) == [8.22, -7.66, 156.18]
    design = model["products"](x, m) * signs[1, :, None]
    stream = StringIO()
    with redirect_stdout(stream):
        model["fit"](dates, design, base, y, label="slopes", x=x)
    slopes = {r["held"]: np.asarray(r["beta"]).reshape(-1, 20)[K]
              for r in map(json.loads, stream.getvalue().splitlines())}
    low, high = np.zeros((2, len(dates)))
    worst = 0.
    total = 0
    print("held count current_beats_all box_first box_second both pooled (training dates sorted)")
    for day, test in days.items():
        left, right = [ix for other, ix in days.items() if day != other]
        pool = np.r_[left, right]
        pairs = (x[left, None, :] + x[None, right, :]) / 2
        timing = pairs[:, :, xcol].ravel()
        box = []
        for i in test:
            outside = [misses(speeds[i], speeds[source]) for source in (left, right, pool)]
            box.append([outside[0] == 0, outside[1] == 0, max(outside[:2]) == 0, outside[2] == 0])
            z = timing * m[i, mcol] * signs[1, i]
            raw = base[i] + z[:, None] * slopes[day]
            raw[:, :15] = np.maximum(raw[:, :15], 0)
            estimate = run["project"](raw)[:, Q]
            independently = np.array([donor_scalar.ascent(base[i].tolist(), slopes[day].tolist(),
                                                         float(value)) for value in z])
            worst = max(worst, np.max(abs(estimate - independently)))
            assert np.isfinite(estimate).all() and worst < TOL / 1000
            for key, pick in (("near", np.argmin), ("far", np.argmax)):
                loc = [pick(np.sum((speeds[source] - speeds[i]) ** 2, axis=1))
                       for source in (left, right)]
                assert abs(estimate.reshape(pairs.shape[:2])[tuple(loc)] - predictions[key][i]) < TOL / 1000
            delta = 1000 * abs(estimate - target[i]) - errors["authentic"][i]
            low[i], high[i] = delta.min(), delta.max()
            total += len(delta)
            if i == focus:
                print("focus substitute better tied worse total", np.sum(delta < -TOL),
                      np.sum(abs(delta) <= TOL), np.sum(delta > TOL), len(delta))
                print("focus advantage range mm %.8f %.8f" % (low[i], high[i]))
                print("focus motion coordinates outside first second pooled", *outside)
                print("focus timing outside pairs pooled",
                      misses(x[i, xcol], timing), misses(x[i, xcol], x[pool, xcol]))
        print(day, len(test), np.sum(low[test] > TOL), *np.sum(box, axis=0))
    for omit in (False, True):
        print("score", "omit focus" if omit else "full", "mm %.8f %.8f" %
              (average(low, omit), average(high, omit)))
    assert total == 3 * 3 * 41 * 24
    print("scalar checks", total, "worst gap mm %.3g" % (1000 * worst))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
