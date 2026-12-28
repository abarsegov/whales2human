"""Independent encounter-weighted residual and randomization-rank verifier."""


def evaluate(cube):
    if not isinstance(cube, list) or len(cube) < 2:
        raise ValueError("need an observed draw and at least one control")
    if not isinstance(cube[0], list) or not cube[0]:
        raise ValueError("need encounters")
    n = len(cube[0])
    for draw in cube:
        if not isinstance(draw, list) or len(draw) != n:
            raise ValueError("inconsistent encounter dimensions")
        for pair in draw:
            if (not isinstance(pair, list) or len(pair) != 2
                    or any(isinstance(x, bool) or not isinstance(x, (int, float)) for x in pair)
                    or pair[1] < 0):
                raise ValueError("each cell must contain a numerator and nonnegative count")
            if not all(__import__('math').isfinite(x) for x in pair):
                raise ValueError("values must be finite")
            if pair[1] == 0 and pair[0] != 0:
                raise ValueError("nonzero numerator without cases")
    true_cases = sum(pair[1] for pair in cube[0])
    null_cases = sum(pair[1] for draw in cube[1:] for pair in draw)
    if true_cases <= 0 or null_cases <= 0:
        raise ValueError("observed and controls must have cases")
    null_total = sum(pair[0] for draw in cube[1:] for pair in draw)
    fallback = null_total / null_cases
    expected = []
    for i in range(n):
        denom = sum(draw[i][1] for draw in cube[1:])
        expected.append(sum(draw[i][0] for draw in cube[1:]) / denom if denom else fallback)
    residuals = [pair[0] - expected[i] * pair[1] for i, pair in enumerate(cube[0])]
    total = sum(residuals)
    effect = total / true_cases
    all_cases = sum(pair[1] for draw in cube for pair in draw)
    all_total = sum(pair[0] for draw in cube for pair in draw)
    all_fallback = all_total / all_cases
    rank_expected = []
    for i in range(n):
        denom = sum(draw[i][1] for draw in cube)
        rank_expected.append(sum(draw[i][0] for draw in cube) / denom if denom else all_fallback)
    stats = [sum(pair[0] - rank_expected[i] * pair[1] for i, pair in enumerate(draw))
             / max(1, sum(pair[1] for pair in draw)) for draw in cube]
    rank = sum(abs(value) >= abs(stats[0]) - 1e-12 for value in stats) / len(stats)
    loo = [(total - residuals[i]) / (true_cases - pair[1])
           for i, pair in enumerate(cube[0])
           if pair[1] > 0 and true_cases - pair[1] > 0]
    return float(effect), float(rank), loo


if __name__ == '__main__':
    effect, rank, loo = evaluate([[[6, 2], [2, 1]], [[2, 2], [0, 1]], [[4, 2], [2, 1]]])
    assert abs(effect - 4 / 3) < 1e-12
    assert abs(rank - 2 / 3) < 1e-12
    assert all(abs(a - b) < 1e-12 for a, b in zip(loo, [1, 1.5])) and len(loo) == 2
    assert evaluate([[[1, 1]], [[-1, 1]]]) == (2.0, 1.0, [])
    assert evaluate([[[2, 1], [1, 1]], [[0, 0], [2, 2]]])[0] == 0.5
    for bad in ([], [[[0, 0]], [[1, 1]]], [[[1, 1]], [[0, 0]]], [[[1, 1]], []]):
        try:
            evaluate(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid cube accepted')
    print('cmv_verify: fixtures passed')
