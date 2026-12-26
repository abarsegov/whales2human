"""Small leave-one-day-out weighted regression check for partner speed."""

from __future__ import annotations

import numpy as np


def predict(rows: list[tuple[str, float, float, float, float, float]]) -> np.ndarray:
    """Return four leave-one-day-out predictions in the input row order.

    Each training day has total weight one (and therefore each row on that
    day has equal weight).  The four nested designs are ``h``, ``j,g``,
    ``j,g,h`` and ``j,g,h,h*d``; all regress the residual ``y-j`` through the
    origin.
    """
    n = len(rows)
    out = np.empty((n, 4), dtype=float)
    if n == 0:
        return out

    arr = np.asarray(rows, dtype=object)
    days = np.asarray(arr[:, 0], dtype=object)
    j = np.asarray(arr[:, 1], dtype=float)
    g = np.asarray(arr[:, 2], dtype=float)
    h = np.asarray(arr[:, 3], dtype=float)
    d = np.asarray(arr[:, 4], dtype=float)
    y = np.asarray(arr[:, 5], dtype=float)
    unique_days = list(dict.fromkeys(days.tolist()))

    for held_day in unique_days:
        test = days == held_day
        train = ~test
        train_days = days[train]
        counts = {day: int(np.sum(train_days == day)) for day in unique_days if day != held_day}
        weights = np.asarray([1.0 / counts[day] for day in train_days], dtype=float)
        residual = y[train] - j[train]
        designs = (
            np.column_stack((h[train],)),
            np.column_stack((j[train], g[train])),
            np.column_stack((j[train], g[train], h[train])),
            np.column_stack((j[train], g[train], h[train], h[train] * d[train])),
        )
        test_designs = (
            np.column_stack((h[test],)),
            np.column_stack((j[test], g[test])),
            np.column_stack((j[test], g[test], h[test])),
            np.column_stack((j[test], g[test], h[test], h[test] * d[test])),
        )
        for model, (x_train, x_test) in enumerate(zip(designs, test_designs)):
            beta, *_ = np.linalg.lstsq(
                x_train * np.sqrt(weights)[:, None],
                residual * np.sqrt(weights),
                rcond=1e-10,
            )
            out[test, model] = np.maximum(0.0, j[test] + 0.8 * (x_test @ beta))
    return out


if __name__ == "__main__":
    # The held-out target is deliberately changed: predictions must not move.
    rows = []
    for day in ("a", "b", "c"):
        for k in range(4):
            j = 3.0 + 0.1 * k
            h = 0.5 + 0.2 * k
            g = 0.25 * k
            d = 1.0 + 0.1 * k
            rows.append((day, j, g, h, d, j + 2.0 * h))
    first = predict(rows)
    changed = list(rows)
    changed[0] = (*changed[0][:5], 10_000.0)
    second = predict(changed)
    assert np.allclose(first[0], second[0])
    # Other days learn the noiseless h coefficient exactly in model A.
    assert np.allclose(first[0, 0], max(0.0, rows[0][1] + 0.8 * 2.0 * rows[0][3]))
    print("speed_scalar check passed")
