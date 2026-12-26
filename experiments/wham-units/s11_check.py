"""Independently check frozen S10 proposal arithmetic against the S11 table."""
import csv
import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CASES = ('repeat', 'receiver', 'earlier', 'shuffle', 'regular', 'smooth', 'noise')
ARMS = ('H', 'D', 'E')
PAIRS = tuple(itertools.combinations(range(4), 2))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b, label):
    require(np.isfinite(a) and np.isfinite(b) and abs(a - b) <= 1e-9, label)


def load(draw, case):
    tag, view = ('repeat', case) if case in ('receiver', 'earlier') else (case, 'clean')
    with np.load(ROOT / 's10_cache' / f'{draw:02d}-{tag}-{view}.npz', allow_pickle=False) as data:
        return {arm: np.array(data[arm], dtype=np.float64) for arm in ARMS}


def normalized(x):
    x = x - x.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(x, axis=2, keepdims=True)
    return np.divide(x, norm, out=np.zeros_like(x), where=norm > 1e-12)


def starts(text, length):
    values = tuple(map(int, text.split()))
    require(len(values) == 4 and all(0 <= x <= 40 - length for x in values), 'starts')
    return values


def score(x, loc, length):
    windows = [x[i, s:s + length] for i, s in enumerate(loc)]
    return sum(float(np.sum(windows[a] * windows[b])) for a, b in PAIRS) / (6 * np.sqrt(length))


def energy_score(signs, loc, length):
    windows = [signs[i, s:s + length] for i, s in enumerate(loc)]
    return sum(float(np.sum(windows[a] * windows[b])) for a, b in PAIRS) / (6 * length)


def main():
    sums = {arm: [None, None, 0, 0] for arm in ('H', 'D')}
    for draw in range(19):
        data = load(draw, 'shuffle')
        energy = data['E'][:, :, 0]
        mask = energy > energy.mean(axis=1, keepdims=True)
        for arm in ('H', 'D'):
            z = normalized(data[arm])
            values = sums[arm]
            high, low = z[mask].sum(axis=0), z[~mask].sum(axis=0)
            values[0] = high if values[0] is None else values[0] + high
            values[1] = low if values[1] is None else values[1] + low
            values[2] += int(mask.sum())
            values[3] += int((~mask).sum())
    axes = {}
    for arm, (high, low, nh, nl) in sums.items():
        require(nh > 0 and nl > 0, 'empty calibration group')
        delta = high / nh - low / nl
        norm = np.linalg.norm(delta)
        require(np.isfinite(norm) and norm > 1e-12, 'undefined calibration axis')
        axes[arm] = delta / norm

    choices = json.loads((ROOT / 's10-choices.json').read_text(encoding='utf8'))
    frozen = {}
    for choice in choices:
        if 19 <= choice['draw'] <= 34:
            key = choice['draw'], choice['case'], choice['arm']
            require(key not in frozen, 'duplicate frozen choice')
            frozen[key] = choice
    expected = set(itertools.product(range(19, 35), CASES, ARMS))
    require(set(frozen) == expected, 'frozen coverage')
    with (ROOT / 's11-table.csv').open(encoding='utf8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 336, 'table row count')
    seen = set()
    cache = {}
    for row in rows:
        draw, case, arm = int(row['draw']), row['case'], row['arm']
        key = draw, case, arm
        require(key in expected and key not in seen, 'table coverage')
        seen.add(key)
        choice = frozen[key]
        length = int(row['length'])
        require(length == choice['length'] and 12 <= length <= 28, 'length')
        loc = starts(row['starts'], length)
        require(list(loc) == choice['starts'] and int(row['called']) == choice['called'], 'choice')
        close(float(row['prominence']), float(choice['prominence']), 'frozen prominence')
        if (draw, case) not in cache:
            cache[draw, case] = load(draw, case)
        data = cache[draw, case]
        if arm in axes:
            left, right = starts(row['left'], length), starts(row['right'], length)
            z = normalized(data[arm])
            q = z @ axes[arm]
            r = z - q[:, :, None] * axes[arm]
            axis = score(q, loc, length) - (score(q, left, length) + score(q, right, length)) / 2
            rest = score(r, loc, length) - (score(r, left, length) + score(r, right, length)) / 2
            close(axis, float(row['axis']), 'axis')
            close(rest, float(row['rest']), 'rest')
            close(axis + rest, float(row['prominence']), 'decomposition')
        else:
            require(all(not row[k].strip() for k in ('axis', 'rest', 'left', 'right')), 'E decomposition')
        signs = normalized(data['E'])[:, :, 0]
        actual = energy_score(signs, loc, length)
        permutations = np.array([energy_score(signs, p, length) for p in itertools.permutations(loc)])
        rank = (np.count_nonzero(permutations < actual - 1e-12) +
                .5 * np.count_nonzero(np.abs(permutations - actual) <= 1e-12)) / 24
        close(actual, float(row['energy']), 'energy')
        close(float(permutations.mean()), float(row['energy_ref']), 'energy reference')
        close(float(rank), float(row['energy_rank']), 'energy rank')
    require(seen == expected, 'missing table rows')
    print('336 rows: frozen choices, decomposition and energy arithmetic verified')


if __name__ == '__main__':
    main()
