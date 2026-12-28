"""Small exact-arithmetic checks for the older-minute forecast comparison."""

from fractions import Fraction


Q = Fraction


def check_pair(rows):
    """Return (rival MSE - measured MSE, rival MSE, measured MSE).

    Rows are (date, outcome, rival prediction, measured prediction).  Rows
    are averaged within each date, and dates are weighted equally.
    """
    if not rows:
        raise ValueError("rows must not be empty")
    dates = sorted({date for date, *_ in rows})
    per_date = []
    for date in dates:
        part = [r for r in rows if r[0] == date]
        rival = measured = delta = Q(0)
        for _, y, r, m in part:
            y, r, m = map(Q, (y, r, m))
            rival_loss, measured_loss = (r - y) ** 2, (m - y) ** 2
            identity = (r - m) * (r + m - 2 * y)
            assert rival_loss - measured_loss == identity
            rival += rival_loss
            measured += measured_loss
            delta += identity
        n = Q(len(part))
        assert delta == rival - measured
        per_date.append((rival / n, measured / n))
    rival = sum((x[0] for x in per_date), Q(0)) / len(per_date)
    measured = sum((x[1] for x in per_date), Q(0)) / len(per_date)
    return rival - measured, rival, measured


def check_memory(now, prior):
    """Return exact (M, S) forecasts under the fixed depth-refresh rule."""
    v, u, d = (Q(now[k]) for k in ("last_rate", "rate_before", "depth_m"))
    x, z = d / 500, min(d, 300) / Q(300)
    common = 215 + 323 * v + 187 * u - 35 * x - 69 * z - 83 * x * x

    def forecast(depth, speed):
        return (common + 10 * speed + 128 * (depth - d) / 500) / 1000

    static = forecast(Q(prior["neighbours_depth_m"]), Q(prior["neighbours_rate"]))
    substituted = forecast(Q(prior["depth_m"]), Q(prior["last_rate"]))
    return static, substituted


def _test():
    rows = [
        ("20240102", "1", "2", "3"),
        ("20240102", "2", "2", "1"),
        ("20240101", "0", "1", "0"),
        ("20240101", "3", "1", "2"),
    ]
    assert check_pair(rows) == (Q(0), Q(3, 2), Q(3, 2))
    uneven = [("A", "0", "3", "0"),
              ("B", "0", "1", "0"), ("B", "0", "1", "0")]
    assert check_pair(uneven) == (Q(5), Q(5), Q(0))
    now = {"depth_m": "0", "last_rate": "0", "rate_before": "0"}
    prior = {
        "neighbours_depth_m": "0", "neighbours_rate": "0",
        "depth_m": "500", "last_rate": "1",
    }
    m, s = check_memory(now, prior)
    assert m == Q(215, 1000)
    assert s == Q(215 + 10 + 128, 1000)
    print("olm_verify: synthetic checks passed")


if __name__ == "__main__":
    _test()
