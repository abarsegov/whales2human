"""OTV-03. Exclude catalog links and move paired lags with all fits frozen."""
from collections import Counter
import sys

import otv_forecast as fc
import numpy as np


def control(archive, d, tags, flags):
    rng = np.random.Generator(np.random.PCG64(738027))
    engine = fc.Transfer(archive, d, 0)
    error = engine.score()
    rot = np.array([[0., 1., 0.], [.8, 0., .6], [.6, 0., -.8]])
    assert np.max(abs(rot@rot.T-np.eye(3))) < 1e-12
    assert np.max(abs(engine.score(rotate=rot)-error)) < 1e-9
    print("part n", fc.LABELS, "vs_typical_pct")
    full = fc.average(d, error)
    fc.show("all", len(d.day), full)
    for j in (2, 0):
        keep = ~flags[:, j]
        n = Counter(d.group[keep])
        if keep.any():
            block = fc.average(d, error, keep)
            fc.show(("no_any" if j else "no_current"), keep.sum(), block)
            print("group counts", sorted(n.items()))
        if j == 2:
            enough = sum(v >= 5 for v in n.values()) >= 2
            robust = enough and fc.gain(block) > 0
    plant = fc.Transfer(archive, d, 0, planted=True)
    synthetic = fc.average(d, plant.score())
    fc.show("plant", len(d.day), synthetic)
    shifts = []
    for _ in range(199):
        lag = d.lag.copy()
        for tag in sorted(set(tags)):
            ix = np.flatnonzero(tags == tag)
            n = len(ix)
            lag[ix] = np.roll(d.lag[ix], rng.integers(1, n) if n > 1 else 0, axis=0)
            assert Counter(map(tuple, lag[ix])) == Counter(map(tuple, d.lag[ix]))
        trial = engine.score(lag=lag)
        assert np.max(abs(trial[:, [0, 1, 2, 4]]-error[:, [0, 1, 2, 4]])) < 1e-10
        loss = fc.average(d, trial)
        shifts.append([fc.gain(loss), fc.gain(loss, 7)])
    print("rule observed shifted_median rank190 max at_least_of_199")
    ordered = np.sort(np.array(shifts), axis=0)
    for j, col in enumerate((3, 7)):
        v = ordered[:, j]
        actual = fc.gain(full, col)
        print(("actual" if j == 0 else "phase"),
              *(f"{x:+.6f}" for x in (actual, v[99], v[189], v[-1])), sum(v >= actual))
    print("strict_support strict_gain_gate rank_gate plant_gate", enough, robust,
          fc.gain(full) > ordered[189, 0], fc.gain(synthetic) >= 10)
    print("PASS fixed axis rotation, paired shifts, control inputs unchanged")


if __name__ == "__main__":
    assert __debug__
    control(*fc.prepare(*sys.argv[1:]))
