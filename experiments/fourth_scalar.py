import math
from collections import Counter


def predict(dates, current, reference, weights, motion, baseline, targets, mode, refit):
    if mode not in ('actual', 'previous', 'middle'):
        raise ValueError('unknown mode')

    def feature(i, selected):
        ref = math.log(reference[i][3] / reference[i][2])
        observed = math.log(current[i][3] / current[i][2])
        value = observed if selected == 'actual' else ref if selected == 'previous' else 0.0
        return motion[i] * (value - weights[i] * ref)

    result = []
    for held in range(len(dates)):
        train = [i for i, day in enumerate(dates) if day != dates[held]]
        counts = Counter(dates[i] for i in train)
        train_mode = mode if refit else 'actual'
        xs = [feature(i, train_mode) for i in train]
        denominator = sum(x * x / counts[dates[i]] for i, x in zip(train, xs))
        slopes = []
        for j in range(20):
            numerator = sum(x * (targets[i][j] - baseline[i][j]) / counts[dates[i]]
                            for i, x in zip(train, xs))
            slopes.append(0.8 * numerator / denominator if denominator > len(counts)*1e-12 else 0.0)
        x = feature(held, mode)
        cumulative = [baseline[held][j] + slopes[j] * x for j in range(20)]
        cumulative[:15] = [max(0.0, v) for v in cumulative[:15]]
        upward = 0.0
        for second in range(4):
            increments = [cumulative[block * 5 + second] -
                          (cumulative[block * 5 + second - 1] if second else 0.0)
                          for block in range(4)]
            down = max(0.0, (increments[0] + increments[2] + increments[3]) / 3.0)
            up = max(0.0, (increments[1] + increments[2] - increments[3]) / 3.0)
            if up > down:
                upward += up
        result.append(upward)
    return result
