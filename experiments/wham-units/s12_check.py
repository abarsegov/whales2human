from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parent
CASES = ('binary', 'phase', 'saturated', 'shuffle', 'noise', 'binary_B', 'phase_B', 'binary_early', 'phase_early')
ARMS = ('H', 'D', 'P')
BINARY = ('binary', 'binary_B', 'binary_early')
TOL = 1e-8


def close(actual, expected):
    assert np.isfinite(float(actual)) and abs(float(actual) - expected) <= TOL, (actual, expected)


def integer(value, expected):
    assert value.strip() in (str(expected), str(float(expected)), '+' + str(expected)), (value, expected)


def transitions(bits):
    return [i for i in range(1, 40) if bits[i] != bits[i - 1]]


def transition_f1(pred, truth):
    a, b = transitions(pred), transitions(truth)
    dp = np.zeros((len(a) + 1, len(b) + 1), dtype=int)
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            dp[i, j] = max(dp[i - 1, j], dp[i, j - 1], dp[i - 1, j - 1] + (abs(x - y) <= 1))
    return 2 * int(dp[-1, -1]) / (len(a) + len(b)) if a or b else 1.0


def main():
    with (ROOT / 's12-table.csv').open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    indexed = {}
    for row in rows:
        key = (int(row['draw']), row['case'], row['arm'])
        assert key not in indexed, key
        indexed[key] = row
    expected = {(d, c, a) for d in range(24) for c in CASES for a in ARMS}
    assert set(indexed) == expected, 'Missing, duplicate, or unexpected records'
    results = {}
    for d in range(24):
        truths = []
        for c in CASES:
            with np.load(ROOT / 's12_cache' / f'{d:02d}-{c}.npz', allow_pickle=False) as data:
                for arm, width in (('H', 1280), ('D', 32), ('P', 1)):
                    row = indexed[d, c, arm]
                    x = np.asarray(data[arm], dtype=np.float64)
                    assert x.shape == (40, width) and np.isfinite(x).all(), (d, c, arm)
                    x = x - x.mean(axis=0)
                    _, s, vt = np.linalg.svd(x, full_matrices=False)
                    loading = vt[0].copy()
                    if loading[np.argmax(np.abs(loading))] < 0:
                        loading *= -1
                    valid = s[0] ** 2 > 1e-12 and s[0] ** 2 > (s[1] ** 2 if len(s) > 1 else 0) + 1e-10 * s[0] ** 2
                    score = x @ loading
                    bits = ''.join('1' if v >= 0 else '0' for v in score) if valid else '1' * 40
                    cuts = len(transitions(bits)) if valid else 0
                    k = np.mean(score ** 4) / np.mean(score ** 2) ** 2 if valid else 0.0
                    called = bool(valid and k <= 1.5 and 3 <= cuts <= 12)
                    assert row['bits'] == bits, (d, c, arm, 'bits')
                    integer(row['valid'], int(valid))
                    integer(row['cuts'], cuts)
                    integer(row['called'], int(called))
                    close(row['kurtosis'], k)
                    truth = row['truth']
                    if c in BINARY:
                        assert len(truth) == 40 and set(truth) <= {'0', '1'}, (d, c, arm, 'truth')
                        truths.append(truth)
                        matches = sum(x == y for x, y in zip(bits, truth))
                        orientation = 1 if matches >= 20 else -1
                        acc = max(matches, 40 - matches) / 40
                        f1 = transition_f1(bits, truth)
                        integer(row['oriented'], orientation)
                        close(row['accuracy'], acc)
                        close(row['f1'], f1)
                        results[d, c, arm] = (called, acc, f1, orientation, loading)
                    else:
                        assert all(not row[k] for k in ('truth', 'accuracy', 'f1', 'oriented', 'transfer')), (d, c, arm)
        assert len(set(truths)) == 1, (d, 'truth alignment')
    for d in range(0, 24, 2):
        for c in BINARY:
            for arm in ARMS:
                a, b = results[d, c, arm], results[d + 1, c, arm]
                transferred = int(a[0] and b[0] and a[1] >= .90 and b[1] >= .90 and a[2] >= .80 and b[2] >= .80 and np.dot(a[4], b[4]) * a[3] * b[3] > 1e-12)
                for draw in (d, d + 1):
                    integer(indexed[draw, c, arm]['transfer'], transferred)
    print(f'PASS: {len(rows)} records')


if __name__ == '__main__':
    main()
