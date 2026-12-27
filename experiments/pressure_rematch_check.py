"""Independent chronological matcher and pressure outcome check."""

import numpy as np


def match(p, ages, controls, targets, blocked=()):
    used = set(map(int, blocked))
    pairs = []
    for target in targets:
        t = int(target)
        if any(abs(t - tick) < 330 for tick in used):
            continue
        options = []
        for control in controls:
            w = int(control)
            if w > t - 330:
                break
            if w - ages[w] == t - ages[t]:
                continue
            if any(abs(w - tick) < 330 for tick in used):
                continue
            age_gap = abs(ages[t] - ages[w])
            depth_gap = abs(p[t] - p[w])
            change_gap = abs((p[t] - p[t - 30]) - (p[w] - p[w - 30]))
            if age_gap <= 60 and depth_gap <= 5 and change_gap <= 3:
                options.append((age_gap / 60 + depth_gap / 5 + change_gap / 3, w))
        if options:
            _, w = min(options)
            pairs.append((t, w))
            used.update((t, w))
    return tuple(pairs)


def outcome(p, t):
    for j in range(t + 1, t + 121):
        if (p[j - 1] < 30 <= p[j] and p[j + 30] >= p[j] + 10
                and np.all(p[j:j + 31] >= 30)):
            return 1
    return 0


def selftest():
    p = np.zeros(3000, dtype=np.float64)
    ages = {400: 100, 500: 100, 1000: 100, 1500: 100}
    assert match(p, ages, [400, 500], [1000]) == ((1000, 400),)
    assert match(p, {400: 100, 800: 100, 1500: 100}, [400, 800], [1500], [400]) == ((1500, 800),)
    assert match(p, ages, [400, 500], [1000], [1000]) == ()
    assert match(p, {670: 40, 1000: 100}, [670], [1000]) == ((1000, 670),)
    assert match(p, {671: 40, 1000: 100}, [671], [1000]) == ()
    assert match(p, {400: 100, 1000: 700}, [400], [1000]) == ()
    q = p.copy()
    q[1000], q[970] = 5, 2
    assert match(q, {400: 40, 1000: 100}, [400], [1000]) == ((1000, 400),)
    q[1000] = np.nextafter(5.0, np.inf)
    assert match(q, {400: 40, 1000: 100}, [400], [1000]) == ()
    q = p.copy()
    q[1001:1032] = 30
    q[1031] = 40
    assert outcome(q, 1000) == 1
    q[1010] = 29
    assert outcome(q, 1000) == 0
    return True
