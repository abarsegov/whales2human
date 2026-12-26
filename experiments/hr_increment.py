"""HR-05 and HR-06. Increment over timing, geometry and measurement quality."""
from pathlib import Path
import sys
import numpy as np

from hr_pairs import load, quality
from hr_return import ledger, windows, auc, fmt


def features(r):
    a, b = r.a, r.b
    change = float(abs(a.delay - b.delay))
    u, v = quality(a), quality(b)
    return [float(b.start - a.end), change, change / float(b.start - a.start),
            abs(float(b.delay)), a.scatter, b.scatter, u, v, np.sqrt(u * v), r.sound]


def sigmoid(z):
    return np.exp(-np.logaddexp(0., -z))


def predict(train, target, test):
    # Minimize total log loss + 2 times squared slope norm.
    assert 0 < target.sum() < len(target)
    avg = train.mean(0)
    sd = train.std(0)
    sd[sd < 1e-10] = 1.
    x = np.column_stack((np.ones(len(target)), (train - avg) / sd))
    penalty = np.r_[0., np.full(train.shape[1], 4.)]
    beta = np.zeros(x.shape[1])
    for _ in range(60):
        p = sigmoid(x @ beta)
        grad = x.T @ (p - target) + penalty * beta
        if np.max(abs(grad)) < 1e-9:
            break
        h = (x.T * (p * (1 - p))) @ x + np.diag(penalty)
        beta -= np.linalg.solve(h, grad)
    else:
        raise ArithmeticError('failed to converge')
    return sigmoid(beta[0] + ((test - avg) / sd) @ beta[1:]), beta[-1]


def fold(x, y, blocks, block):
    test = blocks == block
    train = ~test
    base, _ = predict(x[train, :-1], y[train], x[test, :-1])
    extra, sign = predict(x[train], y[train], x[test])
    pred = np.column_stack((np.full(test.sum(), y[train].mean()), base, extra))
    return pred, sign


def render(v):
    return ' '.join(f'{x:.5f}' for x in v)


def compare(name, rows, detail=False, check=False):
    x = np.array([features(r) for r in rows])
    y = np.array([int(r.status == 'A') for r in rows])
    assert np.isfinite(x).all()
    blocks = np.array([r.block for r in rows])
    scores, signs, ranks = [], [], []
    yhat = np.zeros((len(y), 3))
    for block in np.unique(blocks):
        k = blocks == block
        prediction, sign = fold(x, y, blocks, block)
        if check:
            swapped = y.copy()
            swapped[k] = 1 - y[k]
            again, coef = fold(x, swapped, blocks, block)
            assert np.array_equal(prediction, again) and sign == coef
        yhat[k] = prediction
        metrics = ((prediction - y[k, None]) ** 2).mean(0)
        scores.append(metrics)
        signs.append(sign)
        part = [r for r in rows if r.block == block]
        idx = {r.lines(): i for i, r in enumerate(part)}
        assert len(idx) == len(part)
        rank = [auc(part, lambda r: prediction[idx[r.lines()], j]) for j in (1, 2)]
        if rank[0] is not None:
            ranks.append(rank)
        if detail:
            print(block, 'n/A', k.sum(), y[k].sum(), 'Brier', render(metrics),
                  'voice slope', fmt(sign), 'within AUC', *map(fmt, rank))
    avg = np.mean(scores, axis=0)
    pooled = ((yhat - y[:, None]) ** 2).mean(0)
    wins = sum(t[2] < t[1] for t in scores)
    positive = sum(s > 0 for s in signs)
    passes = (min(avg[:2]) - avg[2] >= .01 and min(pooled[:2]) > pooled[2]
              and wins >= 4 and positive * 2 >= len(scores))
    print(name, 'n/blocks', len(y), len(scores), 'Brier order: prevalence nuisance plus-sound')
    print('equal blocks', render(avg), 'equal rows', render(pooled))
    print('gain over nuisance', render([avg[1]-avg[2], pooled[1]-pooled[2]]),
          'blocks improved', wins, 'slopes positive', positive, 'passes HR05', bool(passes))
    print('informative', len(ranks), 'within AUC nuisance plus-sound',
          render(np.mean(ranks, axis=0)) if ranks else 'NA')
    if check:
        print('held labels changed, same predictions in all folds')
    return len(scores) >= 3 and avg[1] > avg[2] and pooled[1] > pooled[2]


def disjoint(rows):
    used = set()
    for r in rows:
        if not used.intersection(r.lines()):
            used.update(r.lines())
            yield r


if __name__ == '__main__':
    root, voices, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    clear, _, blocks = load(root, voices)
    minutes = windows(root)

    def cases(long):
        return [r for r in ledger(clear, blocks, minutes, long) if r.status in ('A', 'B')]

    rows = cases(True)
    if mode == 'increment':
        compare('long', rows, detail=True)
    elif mode == 'challenge':
        compare('long replay', rows, check=True)
        flags = [
            compare('omit July 19', [r for r in rows if r.block != '2017-07-19'], check=True),
            compare('disjoint', list(disjoint(rows)), check=True),
            compare('catalogue consecutive', [r for r in rows if r.c.ordinal == r.a.ordinal + 2], check=True)
        ]
        print('positive gain in all three controls', bool(all(flags)))
        compare('short diagnostic', cases(False), check=True)
    else:
        raise ValueError(mode)
