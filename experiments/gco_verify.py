"""Independent fixed-boundary permutation and weighted ridge verifier."""
from itertools import permutations
from numbers import Integral
import numpy as np


def exhaustive(gaps):
    """Return observed contrast, permutation mean, and whether contrast varies."""
    v = tuple(gaps)
    if not 4 <= len(v) <= 10 or any(isinstance(x, (bool, np.bool_)) or not isinstance(x, Integral) or x <= 0 for x in v) or len(set(v)) < 2:
        raise ValueError("Expected four to ten positive integer gaps with variation")
    v = tuple(map(int, v))
    n = len(v)
    pairs = sum(abs(v[i] - v[j]) for i in range(n) for j in range(i + 1, n))
    def adjacent(seq):
        return sum(abs(a - b) for a, b in zip(seq, seq[1:]))
    scores = [adjacent(v[:2] + p + v[-1:]) for p in set(permutations(v[2:-1]))]
    scale = (n * (n - 1) // 2) / ((n - 1) * pairs)
    return float(adjacent(v) * scale - 1), float(sum(scores) * scale / len(scores) - 1), len(set(scores)) > 1


def predict(train, y, weights, test):
    """Fit weighted standardized ridge regression with unpenalized intercept."""
    train, y, weights, test = (np.asarray(a, dtype=float) for a in (train, y, weights, test))
    if train.ndim != 2 or test.ndim != 2 or train.shape[1] != test.shape[1] or y.shape != (train.shape[0],) or weights.shape != y.shape or not len(y):
        raise ValueError("Incompatible input shapes")
    if not all(np.all(np.isfinite(a)) for a in (train, y, weights, test)) or np.any(weights < 0) or not np.isclose(weights.sum(), 1., rtol=1e-10, atol=1e-12):
        raise ValueError("Inputs must be finite and weights must sum to one")
    mean = weights @ train
    sd = np.sqrt(weights @ ((train - mean) ** 2))
    keep = sd > 1e-10
    z = np.clip((train[:, keep] - mean[keep]) / sd[keep], -3, 3)
    zt = np.clip((test[:, keep] - mean[keep]) / sd[keep], -3, 3)
    x = np.column_stack((np.ones(len(y)), z))
    xt = np.column_stack((np.ones(len(test)), zt))
    penalty = np.zeros((keep.sum(), x.shape[1]))
    penalty[:, 1:] = 0.5 * np.eye(keep.sum())
    root = np.sqrt(weights)
    coef = np.linalg.lstsq(np.vstack((root[:, None] * x, penalty)), np.concatenate((root * y, np.zeros(keep.sum()))), rcond=None)[0]
    return np.clip(xt @ coef, 0, 1), float(coef[-1]) if len(keep) and keep[-1] else 0.0


def _self_test():
    c, avg, varies = exhaustive([1, 2, 1, 3, 4, 2])
    assert varies and abs(c) < 1e-12 and abs(avg - 2 / 21) < 1e-12
    assert not exhaustive([1, 2, 2, 2])[2]
    assert not exhaustive([1, 1, 2, 2, 2])[2]
    for invalid in ([1, 1, 1, 1], [1, 2, 3], [1, 2, 0, 3], [1, 2, 3, 1.0]):
        try:
            exhaustive(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid gaps accepted")
    x = np.array([[-1., 5.], [1., 5.]])
    p, last = predict(x, np.array([0., 1.]), np.array([.5, .5]), np.array([[-1., 5.], [1., 5.], [100., 5.]]))
    assert np.allclose(p, [.1, .9, 1.]) and last == 0
    p, last = predict(x[:, :1], np.array([0., 1.]), np.array([.5, .5]), x[:, :1])
    assert np.allclose(p, [.1, .9]) and abs(last - .4) < 1e-12
    p, last = predict(np.array([[3.], [3.]]), np.array([0., 1.]), np.array([.25, .75]), np.array([[7.]]))
    assert np.allclose(p, [.75]) and last == 0
    print("gco_verify synthetic checks passed")


if __name__ == "__main__":
    _self_test()
