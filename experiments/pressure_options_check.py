import numpy as np


def solve(p, ages, controls, targets, outcomes, compress=False):
    """Enumerate feasible assignments and summarize counts and minimum costs."""
    targets = list(targets)
    if not targets:
        return {0: (1, 0.0)}
    if len(targets) > 3:
        raise ValueError('at most three targets are supported')
    if any(abs(a - b) < 330 for i, a in enumerate(targets) for b in targets[i + 1:]):
        return {}
    controls = np.asarray(controls, dtype=np.int64)
    options = []
    for t in targets:
        w = controls[controls <= t - 330]
        if len(w):
            w = w[np.array([all(abs(int(x) - z) >= 330 for z in targets) for x in w], dtype=bool)]
        if len(w):
            age = np.array([ages[int(x)] for x in w], dtype=float)
            agegap = np.abs(age - ages[t])
            depthgap = np.abs(p[t] - p[w])
            changegap = np.abs((p[t] - p[t - 30]) - (p[w] - p[w - 30]))
            keep = ((w - age != t - ages[t]) & (agegap <= 60) &
                    (depthgap <= 5) & (changegap <= 3))
            w, age, agegap, depthgap, changegap = (x[keep] for x in
                (w, age, agegap, depthgap, changegap))
            costs = agegap / 60 + depthgap / 5 + changegap / 3
            if compress:
                best = {}
                for i, tick in enumerate(w):
                    ascent = tick - age[i]
                    key = (float(costs[i]), int(tick))
                    if ascent not in best or key < best[ascent][0]:
                        best[ascent] = (key, i)
                indices = sorted(v[1] for v in best.values())
                w, costs = w[indices], costs[indices]
        else:
            costs = np.array([], dtype=float)
        if not len(w):
            return {}
        options.append((w, costs))

    result = {}
    def add(k, count, cost):
        if count:
            old = result.get(int(k), (0, float('inf')))
            result[int(k)] = (old[0] + int(count), min(old[1], float(cost)))

    # Enumerate the first two axes and vectorize the final axis. No ordering
    # assumption is imposed on controls associated with different targets.
    last_w, last_cost = options[-1]
    last_y = np.array([outcomes[int(w)] for w in last_w], dtype=np.int8)
    def visit(axis, selected, subtotal, positives):
        if axis == len(options) - 1:
            mask = np.ones(len(last_w), dtype=bool)
            for w in selected:
                mask &= np.abs(last_w - w) >= 330
            for y in (0, 1):
                chosen = mask & (last_y == y)
                if np.any(chosen):
                    add(positives + y, np.count_nonzero(chosen), subtotal + np.min(last_cost[chosen]))
            return
        ticks, costs = options[axis]
        for w, cost in zip(ticks, costs):
            if all(abs(int(w) - v) >= 330 for v in selected):
                visit(axis + 1, selected + [int(w)], subtotal + float(cost), positives + outcomes[int(w)])
    visit(0, [], 0.0, 0)
    return result


def selftest():
    p = np.zeros(2500, dtype=np.float64)
    ages = {x: 0 for x in (100, 101, 430, 760, 1090, 1420)}
    y = {100: 1, 101: 0, 430: 0, 760: 0}
    assert solve(p, ages, [], [], {}) == {0: (1, 0.0)}
    # 330-second separation is allowed; 329 is not, and the positive is feasible.
    got = solve(p, ages, [100, 101, 430, 760], [1090, 1420], y)
    assert got == {0: (4, 0.0), 1: (4, 0.0)}, got
    # Same ascent and equal cost: retain the earlier second, independent of outcome.
    ages2 = {100: 0, 101: 1, 1090: 0.5}
    got = solve(p, ages2, [100, 101], [1090], {100: 1, 101: 0}, True)
    assert got == {1: (1, 0.5 / 60)}, got
    return True
