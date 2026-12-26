"""Independently replay S13 scores from fixed maps and cached features."""
import csv
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
CASES = ('binary', 'phase', 'saturated', 'shuffle', 'noise', 'binary_B',
         'phase_B', 'binary_early', 'phase_early')
ARMS = ('H', 'HL', 'D', 'DL', 'P')
TOL = 1e-8


def require(condition, message):
    if not condition:
        raise ValueError(message)


def edges(bits):
    return [i for i in range(1, 40) if bits[i] != bits[i - 1]]


def edge_f1(pred, truth):
    a, b = edges(pred), edges(truth)
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
            if abs(a[i - 1] - b[j - 1]) <= 1:
                dp[i][j] = max(dp[i][j], dp[i - 1][j - 1] + 1)
    return 2 * dp[-1][-1] / (len(a) + len(b)) if a or b else 1.0


def measures(values, reference):
    x = np.asarray(values, dtype=np.float64)
    p = np.asarray(reference, dtype=np.float64)
    x = x - x.mean()
    p = p - p.mean()
    sx, sp = float(x @ x), float(p @ p)
    valid = sx > 1e-12
    bits = ''.join('1' if v >= 0 else '0' for v in x) if valid else '1' * 40
    m2 = float(np.mean(x ** 2))
    kurt = float(np.mean(x ** 4) / m2 ** 2) if valid else 0.0
    cuts = len(edges(bits))
    # Correlation uses centered norms, distinct from the validity sum of squares.
    corr = float((x @ p) / (np.sqrt(sx) * np.sqrt(sp))) if np.sqrt(sx) > 1e-12 and np.sqrt(sp) > 1e-12 else 0.0
    return dict(bits=bits, valid=int(valid), cuts=cuts, kurtosis=kurt,
                called=int(valid and kurt <= 1.50 and 3 <= cuts <= 12), r=corr)


def integer(row, key, value, context):
    require(row[key] == str(value), f'{context}: {key}')


def number(row, key, value, context):
    try:
        actual = float(row[key])
    except (TypeError, ValueError):
        raise ValueError(f'{context}: invalid {key}') from None
    require(np.isfinite(actual) and abs(actual - value) <= TOL, f'{context}: {key}')


def main():
    with (ROOT / 's13-table.csv').open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        required = {'draw', 'case', 'arm', 'bits', 'valid', 'cuts', 'kurtosis',
                    'called', 'r', 'truth', 'accuracy', 'f1', 'recovery'}
        require(reader.fieldnames is not None and required <= set(reader.fieldnames), 'columns')
        require(len(reader.fieldnames) == len(set(reader.fieldnames)), 'duplicate columns')
        rows = list(reader)
    require(len(rows) == 1080, 'row count')
    table = {}
    for row in rows:
        try:
            draw = int(row['draw'])
        except (ValueError, TypeError):
            raise ValueError('invalid draw') from None
        key = (draw, row['case'], row['arm'])
        require(0 <= draw < 24 and key[1] in CASES and key[2] in ARMS, f'bad key {key}')
        require(key not in table, f'duplicate {key}')
        table[key] = row
    require(len(table) == 24 * len(CASES) * len(ARMS), 'coverage')
    with np.load(ROOT / 's13-maps.npz', allow_pickle=False) as archive:
        maps = {}
        for arm, dim in (('H', 1280), ('D', 32)):
            for fold in range(4):
                vals = tuple(np.asarray(archive[f'{arm}{fold}_{suffix}'], dtype=np.float64)
                             for suffix in ('b', 'x', 'y'))
                require(tuple(v.shape for v in vals) == ((dim, 8), (dim,), (4,)), 'map shape')
                require(all(np.isfinite(v).all() for v in vals), 'nonfinite map')
                maps[arm, fold] = vals
    truths = {}
    for draw in range(24):
        for case in CASES:
            with np.load(ROOT / 's13_cache' / f'{draw:02d}-{case}.npz', allow_pickle=False) as archive:
                features = {}
                for arm, dim in (('H', 1280), ('D', 32), ('P', 1)):
                    x = np.asarray(archive[arm], dtype=np.float64)
                    require(x.shape == (40, dim) and np.isfinite(x).all(), f'bad feature {draw} {case} {arm}')
                    features[arm] = x
            ref = features['P'][:, 0]
            values = {'P': ref}
            for arm in ('H', 'D'):
                beta, xm, ym = maps[arm, draw % 4]
                projected = (features[arm] - xm) @ beta
                aligned = projected[:, :4] + ym
                lagged = projected[:, 4:] + ym
                values[arm] = aligned[:, 0] - aligned[:, 3]
                values[arm + 'L'] = lagged[:, 0] - lagged[:, 3]
            for arm in ARMS:
                row = table[draw, case, arm]
                ctx = f'{draw}/{case}/{arm}'
                result = measures(values[arm], ref)
                require(row['bits'] == result['bits'], f'{ctx}: bits')
                for k in ('valid', 'cuts', 'called'):
                    integer(row, k, result[k], ctx)
                for k in ('kurtosis', 'r'):
                    number(row, k, result[k], ctx)
                if case.startswith('binary'):
                    truth = row['truth']
                    require(len(truth) == 40 and set(truth) <= {'0', '1'}, f'{ctx}: truth')
                    require(truths.setdefault(draw, truth) == truth, f'{ctx}: inconsistent truth')
                    acc = sum(a == b for a, b in zip(result['bits'], truth)) / 40
                    f1 = edge_f1(result['bits'], truth)
                    number(row, 'accuracy', acc, ctx)
                    number(row, 'f1', f1, ctx)
                    integer(row, 'recovery', int(result['called'] and acc >= .90 and f1 >= .80), ctx)
                else:
                    require(all(row[k] == '' for k in ('truth', 'accuracy', 'f1', 'recovery')),
                            f'{ctx}: unexpected labels')
    print('S13 independent replay passed: 1080 rows')


if __name__ == '__main__':
    main()
