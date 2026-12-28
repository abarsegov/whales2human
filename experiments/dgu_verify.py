"""Independent date-level leave-one-date-out depth-gain verifier."""


def _date_loss(date, w):
    return sum((y - (p + w * (f - p))) ** 2 for y, p, f in date) / len(date)


def _best_weight(training):
    """Fit the quadratic training loss from values at 0, .5, and 1."""
    l0 = sum(_date_loss(d, 0.0) for d in training) / len(training)
    lm = sum(_date_loss(d, 0.5) for d in training) / len(training)
    l1 = sum(_date_loss(d, 1.0) for d in training) / len(training)
    # q(w) = a*w*w + b*w + c, recovered independently by interpolation.
    c = l0
    a = 2.0 * (l1 + l0 - 2.0 * lm)
    b = l1 - l0 - a
    if abs(a) < 1e-15:
        candidate = 0.0 if l0 <= l1 else 1.0
    else:
        candidate = -b / (2.0 * a)
    return min(1.0, max(0.0, candidate))


def verify(dates):
    """Return leave-one-date-out weights and projection-MSE gains."""
    if not dates or any(not date for date in dates):
        raise ValueError("dates must contain only nonempty dates")
    weights, gains = [], []
    for held, date in enumerate(dates):
        training = [d for i, d in enumerate(dates) if i != held]
        if not training:
            raise ValueError("at least two dates are required")
        w = _best_weight(training)
        baseline = _date_loss(date, 0.0)
        gain = baseline - _date_loss(date, w)
        weights.append(w)
        gains.append(gain)
    return weights, gains


def _close(xs, ys, tol=1e-9):
    return len(xs) == len(ys) and all(abs(x - y) <= tol for x, y in zip(xs, ys))


def _fixtures():
    # Held-out dates select the endpoint w=0 when training favors projection.
    dates = [
        [(1.0, 0.0, 1.0), (1.0, 0.0, 1.0)],
        [(0.0, 0.0, 1.0)],
        [(0.5, 0.0, 1.0), (0.5, 0.0, 1.0), (0.5, 0.0, 1.0)],
    ]
    ws, gs = verify(dates)
    assert _close(ws, [0.25, 0.75, 0.5])
    assert _close(gs, [0.4375, -0.5625, 0.25])

    # Interior optimum, unequal date sizes, and all-uninformative forecasts.
    interior = [
        [(0.25, 0.0, 1.0), (0.25, 0.0, 1.0)],
        [(0.25, 0.0, 1.0)],
        [(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)],
    ]
    ws, _ = verify(interior)
    assert _close(ws, [0.25, 0.25, 0.25])
    uninformative = [[(2.0, 2.0, 2.0)], [(3.0, 3.0, 3.0)]]
    assert _close(verify(uninformative)[0], [0.0, 0.0])

    # Changing only held-out y changes its gain, never its selected weight.
    base = [[(0.0, 0.0, 0.0)], [(1.0, 0.0, 1.0)], [(0.5, 0.0, 1.0)]]
    changed = [base[0], base[1], [(9.5, 0.0, 1.0)]]
    assert verify(base)[0][2] == verify(changed)[0][2]
    assert verify(base)[1][2] != verify(changed)[1][2]


if __name__ == "__main__":
    _fixtures()
    print("dgu_verify: fixtures passed")
