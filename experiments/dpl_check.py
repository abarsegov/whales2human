"""Independent numerical checks; self-tests use invented data only."""

from decimal import Decimal, ROUND_FLOOR, localcontext

import numpy as np


def clock(onset, gap1, gap2, fs):
    with localcontext() as ctx:
        ctx.prec = 50
        start = Decimal(onset)
        first = Decimal(gap1)
        deadline = start + 2 * first
        second = Decimal(gap2) if gap2 and gap2.strip() else Decimal("NaN")
        valid = second.is_finite() and second > 0
        event = start + first + second if valid else None
        return (deadline, bool(valid and event <= deadline),
                bool(valid and event <= deadline - Decimal("0.010")),
                int((deadline * Decimal(str(fs))).to_integral_value(rounding=ROUND_FLOOR)))


def curve(p, fs):
    values = np.asarray(p, dtype=float).reshape(-1)
    t = (np.arange(values.size, dtype=float) - (values.size - 1) / 2) / float(fs)
    t2 = t * t
    s2 = np.sum(t2)
    denominator = np.sum(t2 * t2) - s2 * s2 / values.size
    if s2 == 0 or denominator <= 0:
        raise ValueError("At least three samples at a positive rate are required")
    velocity = np.sum(t * values) / s2
    acceleration = 2 * (np.sum(t2 * values) - s2 * np.mean(values)) / denominator
    return float(velocity), float(acceleration)


def forecast(x, y, w, Xtest):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float).reshape(-1)
    weights = np.asarray(w, dtype=float).reshape(-1)
    test = np.asarray(Xtest, dtype=float)
    weights = weights / weights.sum()
    mean = np.sum(weights[:, None] * x, axis=0)
    sd = np.sqrt(np.sum(weights[:, None] * (x - mean) ** 2, axis=0))
    sd = np.where(sd < 1e-12, 1.0, sd)
    design = np.column_stack((np.ones(x.shape[0]), (x - mean) / sd))
    penalty = np.column_stack((np.zeros(x.shape[1]), np.eye(x.shape[1]) * 0.1))
    augmented = np.vstack((np.sqrt(weights)[:, None] * design, penalty))
    target = np.concatenate((np.sqrt(weights) * y, np.zeros(x.shape[1])))
    coef = np.linalg.lstsq(augmented, target, rcond=None)[0]
    return np.column_stack((np.ones(test.shape[0]), (test - mean) / sd)) @ coef


if __name__ == "__main__":
    assert clock("1.001", "0.1", "0.1", "1000") == (Decimal("1.201"), True, False, 1201)
    assert clock("0", "0.1", "0.09", "100")[1:3] == (True, True)
    assert clock("0", "0.1", "", "100")[1:3] == (False, False)
    t = (np.arange(6) - 2.5) / 5
    assert np.allclose(curve(3 + 2 * t - 4 * t * t / 2, 5), [2, -4])
    x = np.array([[0., 1.], [1., 1.], [2., 1.]])
    result = forecast(x, np.array([1., 3., 5.]), np.ones(3), x)
    assert np.allclose(result, 3 + np.array([-2., 0., 2.]) / 1.01)
    print("Synthetic checks passed")
