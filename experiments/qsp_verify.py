"""Scalar verification of static quiet-support matching criteria."""

from bisect import bisect_left
from math import isfinite


def _clear(starts, time):
    i = bisect_left(starts, time)
    return ((i == len(starts) or starts[i] - time > 60)
            and (i == 0 or time - starts[i - 1] > 60))


def matches(pc, pl, shift, starts_c, starts_l, tcue, depth, gap, speed, times):
    """Return sorted listener times satisfying the static criteria."""
    result = []
    for t in times:
        caller_t = t - shift
        if abs(t - tcue) <= 40 or not _clear(starts_l, t) or not _clear(starts_c, caller_t):
            continue
        ci, li, prev = round(10 * caller_t), round(10 * t), round(10 * (t - 20))
        if min(ci, li, prev) < 0 or ci >= len(pc) or max(li, prev) >= len(pl):
            continue
        c, l, old = pc[ci], pl[li], pl[prev]
        if not all(isfinite(x) for x in (c, l, old)):
            continue
        distance = abs(c - l)
        if (c >= 5 and l >= 5 and distance >= 10
                and abs(l - depth) <= 20 and abs(distance - gap) <= 20
                and abs((l - old) / 20 - speed) <= 0.1):
            result.append(t)
    return sorted(result)


def _test():
    pc, pl = [30.0] * 3001, [10.0] * 3001
    def check(expected, **kwargs):
        args = dict(pc=pc, pl=pl, shift=3, starts_c=[], starts_l=[],
                    tcue=0, depth=10, gap=20, speed=0, times=[100])
        args.update(kwargs)
        assert matches(**args) == expected, kwargs

    check([100])
    check([], tcue=60)
    check([100], tcue=59)
    check([], starts_l=[40])
    check([100], starts_l=[39])
    check([], starts_c=[37])
    check([100], starts_c=[36])
    check([], times=[10, 301])
    check([100], depth=30, gap=40, speed=0.1)
    check([], depth=30.01)
    check([], gap=40.01)
    check([], speed=0.101)
    check([50, 100, 200], times=[100, 200, 50], tcue=0)
    check([], pc=[float('nan')] * 3001)
    check([], pl=[float('inf')] * 3001)
    check([], pc=[4.99] * 3001)
    check([], pc=[19.99] * 3001)
    check([100], pc=[20.0] * 3001, gap=10)
    check([100], pc=[5.0] * 3001, pl=[15.0] * 3001, depth=15, gap=10)
    print('qsp_verify: tests passed')


if __name__ == '__main__':
    _test()
