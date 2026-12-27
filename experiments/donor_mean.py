"""DE-02. One fixed matching rule, observing only four speeds and date."""
from pathlib import Path
import sys

import numpy as np
import donor_envelope as de
from donor_scalar import ascent


def choose(point, left, right):
    # Donor order is unchanged. Right index varies fastest.
    avg = (left[:, None] + right[None, :]) * 0.5
    balance = ((avg - point) ** 2).sum(axis=2)
    original = (((left - point) ** 2).sum(axis=1)[:, None] +
                ((right - point) ** 2).sum(axis=1)[None, :])
    picked = [int(a.argmin()) for a in (original, balance)]
    # Disjoint dates imply a Cartesian product with no identity pairs.
    assert picked[0] == int(((left - point) ** 2).sum(axis=1).argmin() * len(right) +
                            ((right - point) ** 2).sum(axis=1).argmin())
    def distance(pair):
        return sum(((p + q) / 2. - x) ** 2 for p, q, x in zip(*pair, point))
    brute = [distance((l, r)) for l in left.tolist() for r in right.tolist()]
    assert picked[1] == min(range(len(brute)), key=brute.__getitem__)
    return picked, original.ravel(), balance.ravel(), de.misses(point, avg.reshape(-1, 4))


def main(source, parent, csv, mat):
    if not __debug__:
        raise ValueError("Enable assertions")
    run, model, speeds, data, days, predictions = de.restore(source, parent, de.Files(csv, mat))
    _, days_by_row, x, m, signs, _, baseline, _, y, *_ = data
    ix, im = divmod(de.K, m.shape[1])
    focus = days["078"][2]
    current = predictions["authentic"]
    target = y[:, de.Q]
    original = predictions["near"]
    observed = abs(current - target)
    def equal(v, omit=False):
        return np.mean([v[a[a != focus] if omit else a].mean() for a in days.values()])
    assert round(1000 * equal(observed), 2) == 60.49
    assert round(1000 * equal(abs(original - target)), 2) == 78.71
    assert list((1000 * (abs(original - target) - observed))[days["078"]].round(2)) == [8.22, -7.66, 156.18]
    selected = np.empty_like(x)
    moved = 0
    miss = np.zeros(len(target), int)
    distances = []
    details = {}
    for day, test in days.items():
        left, right = [idx for name, idx in days.items() if name != day]
        for i in test:
            pick, cost, cost2, miss[i] = choose(speeds[i], speeds[left], speeds[right])
            distances.append(np.sqrt(cost2[pick]))
            moved += int(pick[0] != pick[1])
            timing = ((x[left, None] + x[None, right]) / 2).reshape(-1, x.shape[1])
            selected[i] = timing[pick[1]]
            if i == focus:
                details = (cost, cost2, timing[:, ix], pick)
    estimates, bad = run["forecast"](model, data, 2, {"mean_motion": selected})
    assert not bad[de.K]
    changed = estimates["mean_motion"][:, 728]
    advantage = (abs(changed - target) - observed) * 1000
    print("changed selections", moved, "median mean mismatch m/s %.7f %.7f" %
          tuple(np.median(distances, axis=0)))
    print("held outside_mean_box cases current_advantage_mm")
    z = x[:, ix] * m[:, im] * signs[1]
    worst = 0.
    for day, test in days.items():
        print(day, np.count_nonzero(miss[test]), len(test), "%.8f" % advantage[test].mean())
        # Reconstruct only the selected slope using date means on training cases.
        train = [idx for name, idx in days.items() if name != day]
        assert all(np.all(days_by_row[idx] != day) for idx in train)
        cross = sum(np.mean(z[idx, None] * (y[idx] - baseline[idx]), axis=0) for idx in train)
        denom = sum(np.mean(z[idx] ** 2) for idx in train)
        slope = (0.8 * cross / denom).tolist()
        for i in test:
            def scalar(value):
                return ascent(baseline[i].tolist(), slope, float(value * m[i, im] * signs[1, i]))
            worst = max(worst, abs(scalar(selected[i, ix]) - changed[i]),
                        abs(scalar(x[i, ix]) - current[i]))
            if i == focus:
                cost, cost2, timings, pick = details
                all_pred = np.array([scalar(t) for t in timings])
                assert max(abs(all_pred[pick] - [original[i], changed[i]])) < de.TOL / 1000
                delta = (abs(all_pred - target[i]) - observed[i]) * 1000
                assert np.sum(delta <= de.TOL) == 36
                print("focus original and mean-match advantages mm %.8f %.8f" % tuple(delta[pick]))
                for name, c in (("separate", cost), ("mean", cost2)):
                    order = np.argsort(c, kind="stable")
                    rank = np.flatnonzero(delta[order] <= de.TOL)[0]
                    print(name, "first rank", rank + 1, "strictly closer", np.sum(c < c[order[rank]]))
    assert worst < de.TOL / 1000
    print("equal-date current advantage mm %.8f omit focus %.8f" %
          (equal(advantage), equal(advantage, True)))
    print("worst scalar discrepancy below 1e-7 mm")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
