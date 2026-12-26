import numpy as np


def check(a, train, test):
    """Independently score central-five original versus reversed-gap trains."""
    a = np.asarray(a, dtype=float)
    train = np.asarray(train, dtype=float)
    test = np.asarray(test, dtype=float)
    if a.ndim != 2 or a.shape[1] != 3 or len(a) < 3:
        raise ValueError("a must have shape (N, 3), N >= 3")
    if train.ndim != 2 or test.ndim != 2 or train.shape[1] != 48 or test.shape[1] != 48 or len(train) < 2:
        raise ValueError("train and test must have 48 marks per row; train needs at least two rows")
    if not all(np.isfinite(x).all() for x in (train, test)):
        raise ValueError("inputs must be finite")
    if np.any(np.diff(train, axis=1) < 0) or np.any(np.diff(test, axis=1) < 0):
        raise ValueError("marks must be in time order")

    samples = np.diff(a, n=2, axis=0)
    grid = np.arange(1, len(a) - 1, dtype=float)

    def features(times):
        positions = 10 * times[..., None] + np.arange(-2, 3)
        if positions.size and (positions.min() < grid[0] or positions.max() > grid[-1]):
            raise ValueError("interpolation exceeds second-difference support")
        values = np.stack([np.interp(positions, grid, samples[:, k]) for k in range(3)], axis=-1)
        values = values.reshape(*times.shape, 15)
        norms = np.linalg.norm(values, axis=-1, keepdims=True)
        if not np.isfinite(values).all():
            raise ValueError("nonfinite value used")
        return (values / np.where(norms > 0, norms, 1)).mean(axis=1)

    differences = features(train) - (features(train - 17) + features(train + 17)) / 2
    mean = differences.mean(axis=0)
    centered = differences - mean
    covariance = centered.T @ centered / len(train)
    ridge = 0.1 * np.trace(covariance) / 15
    matrix = covariance + ridge * np.eye(15)
    try:
        L = np.linalg.cholesky(matrix)
        weight = np.linalg.solve(L.T, np.linalg.solve(L, mean))
    except np.linalg.LinAlgError as exc:
        raise ValueError("training covariance is singular") from exc
    scale = np.sqrt(weight @ matrix @ weight)
    if not np.isfinite(scale) or scale == 0:
        raise ValueError("training direction is undefined")
    weight /= scale

    central = test[:, 21:26]
    reverse = central[:, :1] + central[:, -1:] - central[:, ::-1]
    votes = []
    for shift in (0, -17, 17):
        delta = (features(central + shift) - features(reverse + shift)) @ weight
        votes.append(np.where(delta > 1e-10, 1.0, np.where(delta < -1e-10, 0.0, 0.5)))
    return np.stack(votes, axis=1)
