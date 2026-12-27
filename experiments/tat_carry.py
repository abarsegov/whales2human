"""Post-score persistence check, keeping the original schedules and X unchanged."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import third_arrival as tat

PIN = "94b4ed80308adaf246bb2e34522e5ed422b0b33f883cc4f3b64e408c8fc06e65"


def carry(cache, file):
    baseline = np.load(file, allow_pickle=False)
    assert sha256(baseline.tobytes()).hexdigest() == PIN
    names, _ = tat.inventory()
    i, predictions = 0, []
    for year in tat.YEARS:
        for name, data in tat.records(cache, year, names[year]):
            day, length = names[year][name]
            t, az = data[:2]
            for row in tat.schedule(data, length):
                b, g, a, k, hit = row
                cutoff = b+(b-a)+4
                beam = t[tat.distance(az, k) < 6]
                y = tat.occupied(beam, cutoff, 20)
                x = tat.features(data, row)
                assert np.array_equal(baseline[i], [year, day, *x, y])
                i += 1
                if year == 2023:
                    continue
                count = tat.occupied(beam, cutoff-30, 30)
                starts = np.searchsorted(beam, cutoff+np.arange(-30, 1))
                assert count == np.count_nonzero(np.diff(starts))
                predictions.append(count*(20/30))
    assert i == len(baseline)
    print("All", i, "panel rows match", PIN)
    model = tat.Forecast(file)
    results = model.compare(model.y, model.hit)
    _, _, pred0, pred1 = results[0]
    errors = (np.asarray(predictions)-model.y[~model.train])**2
    simple = np.bincount(model.ix, weights=model.w*errors)
    values = np.column_stack((simple, results[0][0]))
    for j, prediction in enumerate([pred0, pred1], 1):
        test = (prediction-model.y[~model.train])**2
        np.testing.assert_allclose(values[:, j], np.bincount(model.ix, weights=test*model.w))
    for label, mask in zip(("2022", "2024", "pooled"), [*model.seasons, np.ones(len(values), bool)]):
        loss = values[mask].mean(axis=0)
        print(label, "daily MSE persistence %.6f history %.6f history+hit %.6f" % tuple(loss),
              "gains %+.6f%% %+.6f%%" % tuple(100*(1-loss[1:]/loss[0])))
    weekly = np.column_stack([np.bincount(model.wix, weights=a) for a in values.T])
    boot = tat.draws(model)
    for j, label in enumerate(("history", "history+hit"), 1):
        pair = weekly[:, [0, j]]
        lo, hi = np.percentile(tat.gain(boot @ pair), [2.5, 97.5])
        drop = tat.gain(pair.sum(axis=0)-pair)
        both = all(tat.gain(values[mask].sum(axis=0)[[0, j]]) > 0 for mask in model.seasons)
        print(label, "gain interval [%+.6f,%+.6f]" % (lo, hi),
              "deletions [%+.6f,%+.6f]" % (min(drop), max(drop)),
              "beats persistence", bool(both and lo > 0))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=Path("clicks"))
    p.add_argument("--rows", type=Path, default=Path("local-rows.npy"))
    options = p.parse_args()
    carry(options.cache, options.rows)
