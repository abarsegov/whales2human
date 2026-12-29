"""Independent exact projection certificate and group-held-out ridge prediction."""
from fractions import Fraction
import math
import numpy as np


def _array(x, name, ndim):
    a = np.asarray(x, dtype=float)
    if a.ndim != ndim or not np.isfinite(a).all():
        raise ValueError(f"{name} must be a finite {ndim}-dimensional array")
    return a


def _groups(g, n):
    a = np.asarray(g)
    if a.shape != (n,) or not all(isinstance(x, str) for x in a.tolist()):
        raise ValueError("g must contain one string label per row")
    return a, sorted(set(a.tolist()))


def _fraction(x):
    return Fraction.from_float(float(x))


def _outward(q, upward):
    """Return the nearest binary64 on the specified enclosing side."""
    try:
        f = float(q)
    except OverflowError:
        f = math.copysign(math.inf, 1 if q >= 0 else -1)
    if math.isinf(f):
        if (f > 0) == upward:
            return f
        return math.nextafter(f, 0.0)
    fq = Fraction.from_float(f)
    if (upward and fq < q) or (not upward and fq > q):
        return math.nextafter(f, math.inf if upward else -math.inf)
    return f


def _spd_solve(A, b):
    """Exact LDL' decomposition, rejecting every non-positive pivot."""
    k = len(b)
    L = [[Fraction(int(i == j)) for j in range(k)] for i in range(k)]
    D = []
    for j in range(k):
        d = A[j][j] - sum(L[j][r] ** 2 * D[r] for r in range(j))
        if d <= 0:
            raise ValueError("weighted A must be positive definite")
        D.append(d)
        for i in range(j + 1, k):
            L[i][j] = (A[i][j] - sum(L[i][r] * L[j][r] * D[r]
                                      for r in range(j))) / d
    y = []
    for i in range(k):
        y.append(b[i] - sum(L[i][j] * y[j] for j in range(i)))
    z = [y[i] / D[i] for i in range(k)]
    x = [Fraction(0)] * k
    for i in reversed(range(k)):
        x[i] = z[i] - sum(L[j][i] * x[j] for j in range(i + 1, k))
    return x


def check(E, u, g, lam, v=None):
    """Return (outward upper, outward lower) exact binary64-input bounds.

    Labels are sorted lexicographically to align nonnegative mixture weights.
    A positive definite mixture is mandatory, even for a zero cue moment.
    A zero mixture cue moment has upper bound zero. A zero group projection
    denominator contributes zero to the lower bound (conservative convention).
    """
    E = _array(E, "E", 2)
    if E.shape[1] != 4 or len(E) == 0:
        raise ValueError("E must have shape (n, 4), n > 0")
    n = len(E)
    u = _array(u, "u", 1)
    if u.shape != (n,):
        raise ValueError("u must have length n")
    g, labels = _groups(g, n)
    lam = _array(lam, "lam", 1)
    if lam.shape != (len(labels),) or np.any(lam < 0) or not np.any(lam > 0):
        raise ValueError("lam must have one nonnegative weight per label and positive total")
    if v is not None:
        v = _array(v, "v", 1)
        if v.shape != (4,):
            raise ValueError("v must have length four")
        v = list(map(_fraction, v))
    moments = []
    for label in labels:
        indices = np.flatnonzero(g == label)
        rows = [[_fraction(x) for x in E[i]] for i in indices]
        cues = [_fraction(u[i]) for i in indices]
        count = len(rows)
        A = [[sum(row[i] * row[j] for row in rows) / count
              for j in range(4)] for i in range(4)]
        b = [sum(row[i] * cue for row, cue in zip(rows, cues)) / count
             for i in range(4)]
        s = sum(cue * cue for cue in cues) / count
        moments.append((A, b, s))
    weights = list(map(_fraction, lam))
    A = [[sum(w * m[0][i][j] for w, m in zip(weights, moments))
          for j in range(4)] for i in range(4)]
    b = [sum(w * m[1][i] for w, m in zip(weights, moments)) for i in range(4)]
    s = sum(w * m[2] for w, m in zip(weights, moments))
    x = _spd_solve(A, b)
    upper = sum(bi * xi for bi, xi in zip(b, x)) / s if s else Fraction(0)
    lower = Fraction(0)
    if v is not None:
        gains = []
        for A, b, s in moments:
            denominator = sum(v[i] * A[i][j] * v[j]
                              for i in range(4) for j in range(4))
            numerator = 2 * sum(v[i] * b[i] for i in range(4)) - s
            gains.append(numerator / denominator if denominator else Fraction(0))
        lower = max(Fraction(0), min(gains))
    return _outward(upper, True), _outward(lower, False)


def _ridge_predict(train, target, test):
    center = train.mean(axis=0)
    sd = train.std(axis=0, ddof=0)
    keep = sd >= 1e-9
    Z = (train[:, keep] - center[keep]) / sd[keep]
    T = (test[:, keep] - center[keep]) / sd[keep]
    target_center = target.mean(axis=0)
    k = Z.shape[1]
    if k == 0:
        return np.broadcast_to(target_center, (len(test), target.shape[1])).copy()
    # Dividing the data block by sqrt(n) implements mean squared residual.
    design = np.vstack((Z / math.sqrt(len(train)), math.sqrt(0.1) * np.eye(k)))
    rhs = np.vstack(((target - target_center) / math.sqrt(len(train)),
                     np.zeros((k, target.shape[1]))))
    coef = np.linalg.lstsq(design, rhs, rcond=None)[0]
    return T @ coef + target_center


def crossfit(X, Y, c, g):
    """Leave each string-labelled group out; return base, cue p, direct with_c.

    All outcomes retain their raw scales; only training predictors are scaled.
    Ridge penalty is 0.1, with an unpenalized intercept and equal row weights.
    """
    X, Y, c = _array(X, "X", 2), _array(Y, "Y", 2), _array(c, "c", 1)
    n = len(X)
    if n == 0 or Y.shape != (n, 4) or c.shape != (n,):
        raise ValueError("expected X (n,p), Y (n,4), c (n,), n > 0")
    if not np.all((c == 0) | (c == 1)):
        raise ValueError("c must be binary")
    g, labels = _groups(g, n)
    if len(labels) < 2:
        raise ValueError("crossfit requires at least two groups")
    base, p, with_c = np.empty_like(Y), np.empty(n), np.empty_like(Y)
    augmented = np.column_stack((X, c))
    for label in labels:
        test = g == label
        train = ~test
        joint = _ridge_predict(X[train], np.column_stack((Y[train], c[train])), X[test])
        base[test], p[test] = joint[:, :4], np.clip(joint[:, 4], 0, 1)
        with_c[test] = _ridge_predict(augmented[train], Y[train], augmented[test])
    if not all(np.isfinite(a).all() for a in (base, p, with_c)):
        raise ValueError("ridge computation produced nonfinite predictions")
    return base, p, with_c


def _tests():
    E = np.vstack((np.eye(4), np.eye(4)))
    g = np.array(["b"] * 4 + ["a"] * 4)
    u = E[:, 0].copy()
    assert check(E, u, g, [1, 3], [1, 0, 0, 0]) == (1.0, 1.0)
    assert check(E, u, g, [2, 6]) == (1.0, 0.0)
    assert check(E, np.zeros(8), g, [1, 1]) == (0.0, 0.0)
    assert check(E, u, g, [1, 1], np.zeros(4)) == (1.0, 0.0)
    for q in (Fraction(1, 3), Fraction(-1, 3), Fraction(1, 10**400)):
        assert Fraction.from_float(_outward(q, False)) <= q
        assert Fraction.from_float(_outward(q, True)) >= q
    for bad_E, bad_lam in ((np.zeros((8, 4)), [1, 1]), (E, [0, 0]), (E, [-1, 2])):
        try:
            check(bad_E, u, g, bad_lam)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid certificate accepted")
    # Closed form for centered binary predictor: coefficient shrinks by 1/1.1.
    c = np.tile([0., 1., 0., 1.], 2)
    X = np.ones((8, 2))
    scales = np.array([1., 2., -3., 4.])
    Y = c[:, None] * scales
    base, p, direct = crossfit(X, Y, c, g)
    np.testing.assert_allclose(base, np.tile(0.5 * scales, (8, 1)))
    np.testing.assert_allclose(p, 0.5)
    np.testing.assert_allclose(direct, (0.5 + (c - 0.5) / 1.1)[:, None] * scales)
    # Held-out target changes cannot affect their own fold predictions.
    changed = Y.copy()
    changed[g == "a"] += 123
    changed_base, changed_p, changed_direct = crossfit(X, changed, c, g)
    np.testing.assert_array_equal(changed_base[g == "a"], base[g == "a"])
    np.testing.assert_array_equal(changed_p[g == "a"], p[g == "a"])
    np.testing.assert_array_equal(changed_direct[g == "a"], direct[g == "a"])
    # Nonconstant X exercises standardization, multi-column fitting and raw scales.
    X2 = np.column_stack((c * 7 + 2, np.ones(8)))
    fitted, _, _ = crossfit(X2, Y, c, g)
    np.testing.assert_allclose(fitted, direct)
    print("fl45-check: exact certificates, outward rounding and crossfit tests passed")


if __name__ == "__main__":
    _tests()
