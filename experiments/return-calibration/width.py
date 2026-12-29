from fractions import Fraction as F


def check(E, L, family):
    """Bound w*(2E+(L-E)*s), where s=low+high and w=high-low.

    For free forecasts, 0 <= w <= min(s, 2-s), so at each s an
    extremum has w=0 or the upper bound. For fixed forecasts, clipping
    gives w=s, 1/5, or 2-s on the three respective s intervals.
    Each resulting expression is quadratic or linear; evaluating interval
    endpoints and any interior vertex gives exact global bounds.
    """
    E, L = F(E), F(L)
    a, b = 2 * E, L - E
    if family == 'free':
        segments = [(F(0), F(1), F(0), F(1)),
                    (F(1), F(2), F(2), F(-1))]
        values = [F(0)]
    elif family == 'fixed':
        segments = [(F(1, 10), F(1, 5), F(0), F(1)),
                    (F(1, 5), F(9, 5), F(1, 5), F(0)),
                    (F(9, 5), F(19, 10), F(2), F(-1))]
        values = []
    else:
        raise ValueError('unknown family')
    for lo, hi, c, d in segments:
        # (c+d*s)*(a+b*s) = A*s**2+B*s+C
        A, B, C = d*b, c*b+d*a, c*a
        points = [lo, hi]
        if A:
            vertex = -B / (2*A)
            if lo <= vertex <= hi:
                points.append(vertex)
        values.extend(A*x*x+B*x+C for x in points)
    return min(values), max(values)


if __name__ == '__main__':
    assert check(F(0), F(0), 'free') == (F(0), F(0))
    assert check(F(1), F(1), 'free') == (F(0), F(2))
    assert check(F(-1), F(-1), 'fixed') == (F(-2, 5), F(-1, 5))
    assert check(F(1), F(0), 'free') == (F(0), F(1))
    assert check(F(0), F(1), 'free') == (F(0), F(1))
    assert check(F(1), F(-1), 'free') == (F(-1, 2), F(1, 2))
    try:
        check(0, 0, 'bad')
    except ValueError:
        pass
    else:
        raise AssertionError('unknown family accepted')
    print('toy checks passed')
