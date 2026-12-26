from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ('U', 'V', 'H', 'HL', 'D', 'DL', 'P')
CAL = ('broad', 'flat', 'noise')
TEST = ('sharp', 'broad', 'flat', 'noise', 'sharp_B', 'broad_B', 'sharp_early', 'broad_early')
TRUTH_CASES = set(TEST) - {'flat', 'noise'}
TOL = 1e-8


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nums(s, cast):
    return [cast(v) for v in s.split()]


def scores(x):
    out = []
    for j in range(4, 37):
        z = x[j-4:j+4]
        total = np.square(z - z.mean(axis=0)).sum()
        within = sum(np.square(q - q.mean(axis=0)).sum() for q in (z[:4], z[4:]))
        out.append(0.0 if total <= 1e-12 else 1.0 - within / total)
    return np.asarray(out)


def f1(picks, truth):
    dp = [[0] * (len(truth) + 1) for _ in range(len(picks) + 1)]
    for i, p in enumerate(picks, 1):
        for j, t in enumerate(truth, 1):
            dp[i][j] = max(dp[i-1][j], dp[i][j-1], dp[i-1][j-1] + (abs(p-t) <= 1))
    return 2 * dp[-1][-1] / (len(picks) + len(truth))


def main():
    with (ROOT / 's14-table.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    expected = {(d, c, a) for d in range(43) for c in (CAL if d < 19 else TEST) for a in ARMS}
    require(len(rows) == 1743, 'row count')
    indexed = {}
    for row in rows:
        key = (int(row['draw']), row['case'], row['arm'])
        require(key in expected and key not in indexed, f'invalid or duplicate key {key}')
        indexed[key] = row
    require(set(indexed) == expected, 'coverage')
    archived = {}
    with np.load(ROOT / 's13-maps.npz', allow_pickle=False) as maps:
        for d in range(43):
            for case in (CAL if d < 19 else TEST):
                with np.load(ROOT / 's14_cache' / f'{d:02d}-{case}.npz', allow_pickle=False) as data:
                    features = {k: np.asarray(data[k], dtype=np.float64) for k in ('H', 'D', 'P')}
                for k, shape in (('H', (40, 1280)), ('D', (40, 32)), ('P', (40, 1))):
                    require(features[k].shape == shape and np.isfinite(features[k]).all(), f'{d} {case} {k} shape or finite')
                projections = {}
                for k, width in (('H', 1280), ('D', 32)):
                    prefix = f'{k}{d % 4}'
                    b = np.asarray(maps[prefix + '_b'], dtype=np.float64)
                    xm = np.asarray(maps[prefix + '_x'], dtype=np.float64)
                    ym = np.asarray(maps[prefix + '_y'], dtype=np.float64)
                    require(b.shape == (width, 8) and xm.shape == (width,) and ym.shape == (4,), f'{prefix} map shape')
                    projections[k] = (features[k] - xm) @ b + np.tile(ym, 2)
                for arm in ARMS:
                    if arm in ('U', 'V', 'P'):
                        x = features[{'U': 'H', 'V': 'D', 'P': 'P'}[arm]]
                    else:
                        z = projections[arm[0]]
                        a, b = (4, 7) if arm.endswith('L') else (0, 3)
                        x = (z[:, a] - z[:, b])[:, None]
                    key = (d, case, arm)
                    actual = np.asarray(nums(indexed[key]['scores'], float), dtype=np.float64)
                    require(actual.shape == (33,) and np.isfinite(actual).all() and np.all(np.abs(actual - scores(x)) <= TOL), f'{key} scores')
                    archived[key] = actual
    thresholds = {a: max(float(archived[d, c, a].max()) for d in range(19) for c in CAL) for a in ARMS}
    truths = {}
    for (d, case, arm), row in indexed.items():
        key = (d, case, arm)
        threshold = float(row['threshold'])
        require(np.isfinite(threshold) and abs(threshold - thresholds[arm]) <= TOL, f'{key} threshold')
        s = archived[key]
        chosen = []
        for j in sorted(range(4, 37), key=lambda j: (-s[j-4], j)):
            if s[j-4] > threshold and all(abs(j-p) >= 4 for p in chosen):
                chosen.append(j)
        chosen.sort()
        require(nums(row['picks'], int) == chosen, f'{key} picks')
        if d >= 19 and case in TRUTH_CASES:
            truth = nums(row['truth'], int)
            require(2 <= len(truth) <= 4 and truth == sorted(set(truth)) and all(4 <= t <= 36 for t in truth), f'{key} truth')
            if d in truths:
                require(truth == truths[d], f'{key} truth consistency')
            else:
                truths[d] = truth
            negatives = [j for j in range(4, 37) if all(abs(j-t) >= 3 for t in truth)]
            require(bool(negatives), f'{key} no eligible negative edges')
            auc = sum((s[t-4] > s[j-4]) + 0.5 * (s[t-4] == s[j-4]) for t in truth for j in negatives) / (len(truth) * len(negatives))
            for field, value in (('auc', auc), ('f1', f1(chosen, truth))):
                observed = float(row[field])
                require(np.isfinite(observed) and abs(observed-value) <= TOL, f'{key} {field}')
        else:
            require(all(not row[field].strip() for field in ('truth', 'auc', 'f1')), f'{key} unexpected truth/metrics')
    print(f'OK: {len(rows)} rows, all scores, thresholds, picks, truth and metrics verified')


if __name__ == '__main__':
    main()
