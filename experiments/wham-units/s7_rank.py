"""Synthetic trajectory retrieval scoring with held-out receiver measurements.

Each query is compared with four windows from a separate record at
its own start offset. Targets are used only after predictor choices are fixed.
"""
import numpy as np

_EPS = 1e-12


def _array(value, name, dimension=None):
    a = np.asarray(value)
    if a.dtype.kind != 'f' or a.ndim != 3 or a.shape[:2] != (4, 40):
        raise ValueError(f'{name} must be a floating array of shape [4,40,d]')
    if a.shape[2] < 1 or (dimension is not None and a.shape[2] != dimension):
        raise ValueError(f'{name} has an invalid final dimension')
    if not np.isfinite(a).all():
        raise ValueError(f'{name} must contain only finite values')
    a = np.array(a, dtype=np.float64, copy=True)
    if not np.isfinite(a).all():
        raise ValueError(f'{name} must be representable as finite float64')
    return a


def _represent(trajectory, mode):
    # Scaling before mean subtraction avoids overflow and preserve the original
    # norm threshold by restoring scale only in the threshold comparison.
    scale = np.max(np.abs(trajectory))
    if scale == 0:
        return np.zeros(trajectory.size if mode == 'shape' else trajectory.shape[1])
    t = trajectory / scale
    v = ((t - t.mean(axis=0)).ravel() if mode == 'shape' else t.mean(axis=0))
    vscale = np.max(np.abs(v))
    if vscale == 0:
        return np.zeros_like(v)
    z = v / vscale
    norm = np.sqrt(np.dot(z, z))
    if scale <= (_EPS / norm) / vscale:
        return np.zeros_like(v)
    return z / norm


def _cosines(q, candidates, mode):
    a = _represent(q, mode)
    b = np.stack([_represent(c, mode) for c in candidates])
    return np.clip(b @ a, -1.0, 1.0)


def _score(target_similarities, selected):
    # Compare each selected candidate with the other three, never with itself.
    ranks = []
    for k in selected:
        other = np.delete(target_similarities, k)
        ranks.append(np.mean((target_similarities[k] > other).astype(float)
                             + 0.5 * (target_similarities[k] == other)))
    return float(np.mean(ranks)), float(np.mean(target_similarities[selected] >= 0.80))


def evaluate(query, library, target_query, target_library):
    """Return mean rank percentile and >=0.80 target-cosine hit fraction.

    Predictor arrays have shape (4, 40, d), target arrays (4, 40, 2).
    For each of 4 query windows and 33 starts, choose among the 4 library
    windows at the same start. Exact predictor ties receive fractional weight.
    Shape centers every eight-bin trajectory independently; level uses its
    uncentered temporal mean. The reverse control preserves predictor choices
    and reverses only each target-library eight-bin trajectory.
    """
    query = _array(query, 'query')
    library = _array(library, 'library', query.shape[2])
    target_query = _array(target_query, 'target_query', 2)
    target_library = _array(target_library, 'target_library', 2)
    result = {}
    for mode in ('shape', 'level'):
        scores, reverse_scores = [], []
        for i in range(4):
            for j in range(33):
                pred = _cosines(query[i, j:j+8], library[:, j:j+8], mode)
                selected = np.flatnonzero(pred == pred.max())
                target = _cosines(target_query[i, j:j+8], target_library[:, j:j+8], mode)
                scores.append(_score(target, selected))
                if mode == 'shape':
                    reverse = _cosines(target_query[i, j:j+8],
                                       target_library[:, j:j+8][:, ::-1], mode)
                    reverse_scores.append(_score(reverse, selected))
        rank, hit = np.mean(scores, axis=0)
        result[mode] = {'rank': float(rank), 'hit': float(hit)}
        if mode == 'shape':
            rank, hit = np.mean(reverse_scores, axis=0)
            result[mode].update(reverse_rank=float(rank), reverse_hit=float(hit))
    return result


def _selfcheck():
    zero = np.zeros((4, 40, 2))
    got = evaluate(zero, zero, zero, zero)
    assert got == {'shape': {'rank': .5, 'hit': 0., 'reverse_rank': .5, 'reverse_hit': 0.},
                   'level': {'rank': .5, 'hit': 0.}}
    rng = np.random.default_rng(711)
    x = rng.normal(size=(4, 40, 2))
    got = evaluate(x, x, x, x)
    assert got['shape']['rank'] == 1. and got['shape']['hit'] == 1.
    assert got['level']['rank'] == 1. and got['level']['hit'] == 1.
    # With all predictors tied, rank is exactly chance for arbitrary targets.
    got = evaluate(zero, zero, x, x)
    assert got['shape']['rank'] == .5 and got['level']['rank'] == .5
    assert got['shape']['reverse_rank'] == .5
    for bad in (np.zeros((4, 39, 2)), np.zeros((4, 40, 0)),
                np.zeros((4, 40, 2), dtype=int), np.full((4,40,2), np.nan)):
        try:
            evaluate(bad, zero, zero, zero)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('Synthetic in-memory selfchecks passed.')


if __name__ == '__main__':
    _selfcheck()
