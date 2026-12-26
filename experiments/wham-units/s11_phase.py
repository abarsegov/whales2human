"""Deterministic S10 smooth-tempo phases and permutation statistics."""

import itertools
import numpy as np


def trajectories(i):
    """Return the four unjittered smooth-tempo phase trajectories."""
    if isinstance(i, (bool, np.bool_)) or not isinstance(i, (int, np.integer)) or not 19 <= i <= 35:
        raise ValueError('i must be an integer in 19..35')
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122701, int(i), 0])))
    count = int(rng.integers(9, 13))
    third = count // 3
    bag = np.array([1] * third + [3] * third + [2] * (count - 2 * third), dtype=np.int64)
    result = np.empty((4, 40), dtype=np.float64)
    for s in range(4):
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122701, int(i), s + 1])))
        rng.integers(1, 39 - 2 * count)
        rng.permutation(bag)
        rng.integers(1, 4, size=160, dtype=np.int64)
        rng.integers(1, 4, size=160, dtype=np.int64)
        rng.integers(0, 2)
        period = rng.uniform(3., 5.)
        phi = rng.uniform(0., 2. * np.pi)
        offset = int(rng.integers(-400, 401))
        t = 6. + (np.arange(40) + .5) * .1 - offset / 16000.
        result[s] = 2. * np.pi * t / period + phi
    return result


def phase_metrics(angles, starts, length):
    """Compute observed phase coherence and its 24-assignment reference."""
    angles = np.asarray(angles, dtype=np.float64)
    starts = np.asarray(starts)
    if angles.shape != (4, 40) or not np.isfinite(angles).all():
        raise ValueError('angles must be a finite (4, 40) array')
    if starts.shape != (4,) or starts.dtype.kind not in 'iu':
        raise ValueError('starts must contain four integers')
    if isinstance(length, (bool, np.bool_)) or not isinstance(length, (int, np.integer)) or length <= 0:
        raise ValueError('length must be a positive integer')
    if np.any(starts < 0) or np.any(starts > 40 - length):
        raise ValueError('windows must fit in the trajectories')
    def score(assigned):
        windows = np.stack([angles[k, int(start):int(start) + length] for k, start in enumerate(assigned)])
        return float(np.mean([np.cos(windows[a] - windows[b]).mean() for a in range(4) for b in range(a + 1, 4)]))
    phase = score(starts)
    scores = np.array([score(p) for p in itertools.permutations(starts)])
    rank = (np.count_nonzero(scores < phase - 1e-12) + .5 * np.count_nonzero(np.abs(scores - phase) <= 1e-12)) / 24.
    return {'phase': phase, 'phase_ref': float(scores.mean()), 'phase_rank': float(rank)}


if __name__ == '__main__':
    toy = np.zeros((4, 40))
    metrics = phase_metrics(toy, [0, 1, 2, 3], 4)
    assert np.isclose(metrics['phase'], 1.) and np.isclose(metrics['phase_ref'], 1.)
    assert metrics['phase_rank'] == .5
    engineering = trajectories(35)
    assert engineering.shape == (4, 40) and np.isfinite(engineering).all()
    assert np.all(np.diff(engineering, axis=1) > 0)
    assert np.array_equal(engineering, trajectories(35))
    print('Toy and engineering index 35 checks passed.')
