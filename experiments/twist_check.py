"""Independent piecewise-polynomial check of two weighted profile moments."""
import math


def verify(t, b, amp):
    t, b, amp = list(t), list(b), list(amp)
    if (len(t) < 2 or len(t) != len(b) or len(amp) != 3
            or t[0] != 0 or t[-1] < 0.9
            or any(not math.isfinite(x) for x in t + b + amp)
            or any(x <= 0 for x in b)
            or any(y <= x for x, y in zip(t, t[1:]))):
        raise ValueError("invalid times, positive weights, or amplitudes")
    # Each segment is amplitude times smooth(x), or 1-smooth(x),
    # with x measured from its start and scaled by its own duration.
    segments = [(0., .12, amp[0], False), (.12, .33, amp[1], True),
                (.33, .54, amp[1], False), (.54, .72, amp[2], True),
                (.72, .90, amp[2], False)]
    sums = [[], []]
    for start, end, amplitude, rising in segments:
        duration = end - start
        for i in range(len(t) - 1):
            left, right = max(start, t[i]), min(end, t[i + 1])
            if right <= left:
                continue
            slope = (b[i + 1] - b[i]) / (t[i + 1] - t[i])
            weight = b[i] + slope * (left - t[i])
            x = (left - start) / duration
            q = 1.0 / duration
            # Expand the cubic in z = time - left.
            smooth = [3*x*x - 2*x*x*x, (6*x - 6*x*x)*q,
                      (3 - 6*x)*q*q, -2*q*q*q]
            p = [amplitude * (v if rising else -v) for v in smooth]
            if not rising:
                p[0] += amplitude
            prod = [0.0] * 5
            for j, value in enumerate(p):
                prod[j] += value * weight
                prod[j + 1] += value * slope
            width = right - left
            base = math.fsum(c * width**(j + 1) / (j + 1)
                             for j, c in enumerate(prod))
            first = left * base + math.fsum(c * width**(j + 2) / (j + 2)
                                            for j, c in enumerate(prod))
            sums[0].append(base)
            sums[1].append(first)
    return math.fsum(sums[0]), math.fsum(sums[1])


if __name__ == '__main__':
    # Exact moments of 1-smooth(x): (1/2, 3/20, 1/15);
    # symmetric smooth bump: (1/2, 1/4, 17/120).
    def moments(a):
        total = [0.0, 0.0, 0.0]
        for start, d, v, m in [(0., .12, a[0], (1/2, 3/20, 1/15)),
                               (.12, .42, a[1], (1/2, 1/4, 17/120)),
                               (.54, .36, a[2], (1/2, 1/4, 17/120))]:
            total[0] += v*d*m[0]
            total[1] += v*d*(start*m[0] + d*m[1])
            total[2] += v*d*(start*start*m[0] + 2*start*d*m[1] + d*d*m[2])
        return total
    for amplitude in ([1., 1., 1.], [2., -3., .7], [0., 0., 0.]):
        m = moments(amplitude)
        for times in ([0., 1.], [0., .03, .12, .27, .4, .54, .67, .9, 1.]):
            for slope in (0., 2., -.5):
                got = verify(times, [1 + slope*x for x in times], amplitude)
                expected = (m[0] + slope*m[1], m[1] + slope*m[2])
                assert all(abs(x-y) < 1e-12 for x, y in zip(got, expected)), (got, expected)
    print('Synthetic analytic tests passed.')
