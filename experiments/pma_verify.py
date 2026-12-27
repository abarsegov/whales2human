"""Independent exhaustive verifier for pace-mark edits; synthetic checks only."""
import itertools
import math
import numpy as np

LIMIT = 2_000_000


def choices(track, t0, edges):
    start_us = (t0 - 20) * 1_000_000
    stop_us = t0 * 1_000_000
    vertices = [row[1] for row in track if start_us <= row[0] < stop_us]
    if len(vertices) != len(set(vertices)):
        raise ValueError('duplicate click ID in edit window')
    graph = {v: set() for v in vertices}
    for a, b in edges:
        if a not in graph or b not in graph or a == b:
            raise ValueError('edges must join distinct IDs in the edit window')
        graph[a].add(b)
        graph[b].add(a)
    components = []
    remaining = set(vertices)
    while remaining:
        seed = remaining.pop()
        component, pending = {seed}, [seed]
        while pending:
            v = pending.pop()
            new = graph[v] & remaining
            remaining.difference_update(new)
            component.update(new)
            pending.extend(new)
        components.append(sorted(component))
    options = []
    count = 1
    for component in components:
        masks = []
        for bits in itertools.product((False, True), repeat=len(component)):
            kept = {v for v, keep in zip(component, bits) if keep}
            if all(v in kept or graph[v] & kept for v in component):
                masks.append(kept)
                if len(masks) > LIMIT:
                    raise OverflowError('more than 2,000,000 admissible patterns')
        count *= len(masks)
        if count > LIMIT:
            raise OverflowError('more than 2,000,000 admissible patterns')
        options.append(masks)
    result, valid, invalid = set(), 0, 0
    for combination in itertools.product(*options):
        kept = set().union(*combination) if combination else set()
        times = [float(t) / 1_000_000.0 for t, cid, _ in track
                 if not (start_us <= t < stop_us) or cid in kept]
        medians = []
        for start in (t0 - 20, t0 - 10):
            gaps = [right - left for left, right in zip(times, times[1:])
                    if start <= right < start + 10 and left >= start - 2
                    and 0.25 <= right - left <= 2.0]
            if len(gaps) < 3:
                break
            medians.append(math.log(float(np.median(gaps))))
        if len(medians) == 2:
            valid += 1
            result.add(tuple(medians))
        else:
            invalid += 1
    return result, valid, invalid


def fit(train, test):
    """Return held-out change predictions and M1's unstandardized added slope."""
    train_data, train_dates = train
    test_data, test_dates = test
    train_data = np.asarray(train_data, dtype=float)
    test_data = np.asarray(test_data, dtype=float)
    dates = np.asarray(train_dates)
    if train_data.ndim != 2 or train_data.shape[1] != 4 or test_data.ndim != 2 or test_data.shape[1] != 4 or len(dates) != len(train_data) or len(test_dates) != len(test_data):
        raise ValueError('expected n by 4 matrices and matching dates')
    _, inv, counts = np.unique(dates, return_inverse=True, return_counts=True)
    weights = np.minimum(1.0, 10.0 / counts[inv])
    weights *= len(weights) / weights.sum()
    pred = []
    slope = None
    for n_features in (2, 3):
        x = train_data[:, :n_features].copy()
        xt = test_data[:, :n_features].copy()
        if n_features == 3:
            x[:, 2] = np.clip(x[:, 2], -0.5, 0.5)
            xt[:, 2] = np.clip(xt[:, 2], -0.5, 0.5)
        mean = np.average(x, axis=0, weights=weights)
        sd = np.sqrt(np.average((x - mean) ** 2, axis=0, weights=weights))
        sd = np.maximum(sd, 1e-8)
        design = np.column_stack((np.ones(len(x)), (x - mean) / sd))
        test_design = np.column_stack((np.ones(len(xt)), (xt - mean) / sd))
        penalty = np.column_stack((np.zeros(n_features), np.sqrt(20.0) * np.eye(n_features)))
        augmented = np.vstack((design * np.sqrt(weights)[:, None], penalty))
        target = np.r_[train_data[:, 3] * np.sqrt(weights), np.zeros(n_features)]
        beta = np.linalg.lstsq(augmented, target, rcond=None)[0]
        pred.append(test_design @ beta)
        if n_features == 3:
            slope = beta[3] / sd[2]
    return np.column_stack(pred), float(slope)


def _test():
    track = [(i * 1_000_000, i, {}) for i in range(25)]
    base, n, bad = choices(track, 25, [])
    assert n == 1 and bad == 0 and base == {(0.0, 0.0)}
    chain, n, bad = choices(track, 25, [(10, 11), (11, 12)])
    assert (n, bad) == (5, 0) and chain == {(0.0, 0.0)}
    # The 50 ms gap is too short, but retaining one endpoint changes its neighbors.
    stamps = [0, 1000, 1050, 2125, 3500, 10000, 11000, 12000, 13000]
    close = [(t * 1000, i, {}) for i, t in enumerate(stamps)]
    bridged, n, bad = choices(close, 20, [(1, 2)])
    assert (n, bad) == (3, 0)
    np.testing.assert_allclose(np.exp(sorted(bridged)), [[1.075, 1.0], [1.125, 1.0]], rtol=1e-12)
    # Three consecutive 1 s intervals leave too few after either deletion.
    sparse = [(i * 1_000_000, i, {}) for i in (0, 1, 2, 3, 10, 11, 12, 13)]
    exact, n, bad = choices(sparse, 20, [(1, 2)])
    assert (n, bad) == (1, 2) and exact == {(0., 0.)}
    rng = np.random.default_rng(9)
    data = rng.normal(size=(40, 4))
    data[:, 3] = 0.7 + data[:, 0] - 2 * data[:, 2]
    dates = np.repeat(np.arange(4), 10)
    predictions, slope = fit((data, dates), (data[:5], dates[:5]))
    assert predictions.shape == (5, 2) and np.isfinite(predictions).all() and slope < 0
    # Constant inputs must remain finite under the standard-deviation floor.
    constant = np.ones((12, 4))
    pred, slope = fit((constant, np.zeros(12)), (constant[:2], np.zeros(2)))
    assert np.allclose(pred, 1) and abs(slope) < 1e-10
    print('pma_verify: synthetic checks passed')


if __name__ == '__main__':
    _test()
