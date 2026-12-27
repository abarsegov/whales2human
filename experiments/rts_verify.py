"""Global scalar clipped least-squares verifier (angles in degrees)."""

import math


def minimum(rows):
    """Return (weighted squared error, nonnegative minimizing step).

    Each row is (truth, baseline, residual, positive weight). Weights need
    not sum to one. Raises OverflowError if a required step is not finite.
    """
    data = []
    breaks = {0.0}
    for row in rows:
        try:
            y, a, r, w = (float(v) for v in row)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("each row must contain four finite numbers") from exc
        if not all(map(math.isfinite, (y, a, r, w))):
            raise ValueError("row values must be finite")
        if not (0 <= y <= 180 and 0 <= a <= 180 and -1 <= r <= 1 and w > 0):
            raise ValueError("row outside permitted range")
        data.append((y, a, r, w))
        if r > 0 and a < 180:
            t = (180 - a) / r
        elif r < 0 and a > 0:
            t = -a / r
        else:
            continue
        if not math.isfinite(t):
            raise OverflowError("clipping step exceeds floating-point range")
        breaks.add(t)
    if not data:
        raise ValueError("at least one row is required")

    points = sorted(breaks)

    def loss(step):
        return math.fsum(w * (min(180.0, max(0.0, a + step * r)) - y) ** 2
                         for y, a, r, w in data)

    best_step = 0.0
    best_loss = loss(0.0)

    def consider(step):
        nonlocal best_step, best_loss
        value = loss(step)
        if value < best_loss:
            best_loss, best_step = value, step

    # Between consecutive saturation times the objective is quadratic.
    # Recompute its derivative from all rows, instead of updating state.
    for i, left in enumerate(points):
        consider(left)
        right = points[i + 1] if i + 1 < len(points) else math.inf
        active = []
        for y, a, r, w in data:
            if r > 0 and a < 180:
                t = (180 - a) / r
            elif r < 0 and a > 0:
                t = -a / r
            else:
                continue
            if t > left:
                active.append((y, a, r, w))
        if not active:
            continue
        scale = max(abs(r) for _, _, r, _ in active)
        denominator = math.fsum(w * (r / scale) ** 2 for _, _, r, w in active)
        numerator = math.fsum(w * (r / scale) * (a - y) for y, a, r, w in active)
        if denominator == 0:
            raise OverflowError("weights are too small for floating-point arithmetic")
        vertex = (-numerator / denominator) / scale
        if math.isfinite(vertex) and left < vertex < right:
            consider(vertex)
    return best_loss, best_step


def _test():
    def close(a, b):
        assert math.isclose(a, b, rel_tol=1e-11, abs_tol=1e-10), (a, b)

    value, step = minimum([(60, 40, 0.5, 1)])
    close(value, 0); close(step, 40)
    value, step = minimum([(180, 0, 1, 1)])
    close(value, 0); close(step, 180)  # flat tail
    value, step = minimum([(20, 30, 0, 1)])
    close(value, 100); close(step, 0)
    value, step = minimum([(180, 0, 1, .5), (0, 180, -1, .5)])
    close(value, 0); close(step, 180)  # tied breakpoints
    value, step = minimum([(0, 0, 1, .5), (180, 0, .1, .5)])
    close(step, 18 / 1.01); close(value, (step ** 2 + (180 - .1 * step) ** 2) / 2)
    value, step = minimum([(90, 0, 1e-200, 1)])
    close(step / 1e200, 90); close(value, 0)
    for rows in ([], [(0, 0, 0, 0)], [(181, 0, 0, 1)], [(0, 0, 2, 1)],
                 [(float('nan'), 0, 0, 1)], [(0, 0, 0)]):
        try:
            minimum(rows)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid rows accepted")
    print("rts_verify: synthetic tests passed")


if __name__ == "__main__":
    _test()
