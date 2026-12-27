"""Independent scalar projection of cumulative travel forecasts."""


def _project(d, u, travel, net):
    down = max(0.0, (d + travel + net) / 3.0)
    up = max(0.0, (u + travel - net) / 3.0)
    down_error = ((d - down) ** 2 + u ** 2 + (travel - down) ** 2
                  + (net - down) ** 2)
    up_error = (d ** 2 + (u - up) ** 2 + (travel - up) ** 2
                + (net + up) ** 2)
    return (down, 0.0) if down_error <= up_error else (0.0, up)


def ascent(base, slope, z):
    """Return projected ascent over the first four forecast intervals."""
    if len(base) != 20 or len(slope) != 20:
        raise ValueError("base and slope must each contain 20 values")
    cumulative = [base[k] + slope[k] * z for k in range(20)]
    cumulative[:15] = [max(0.0, value) for value in cumulative[:15]]
    previous = [0.0] * 4
    result = 0.0
    for step in range(5):
        current = [cumulative[group * 5 + step] for group in range(4)]
        increments = [current[group] - previous[group] for group in range(4)]
        _, up = _project(*increments)
        if step < 4:
            result += up
        previous = current
    return float(result)


def selfcheck():
    assert _project(1, 1, 1, 0) == (2 / 3, 0.0)
    assert _project(-1, -2, -3, 0) == (0.0, 0.0)
    assert _project(0, 3, 3, -3) == (0.0, 3.0)
    assert _project(3, 0, 3, 3) == (3.0, 0.0)
    cumulative = ([0] * 5 + [1, 2, 3, 4, 20]
                  + [1, 2, 3, 4, 20] + [-1, -2, -3, -4, -20])
    assert ascent(cumulative, [0] * 20, 0) == 4.0
    negative = [-1] * 15 + [0] * 5
    assert ascent(negative, [0] * 20, 0) == 0.0
    assert ascent([0] * 20, cumulative, 1) == 4.0
    print("selfcheck passed")


if __name__ == "__main__":
    selfcheck()
