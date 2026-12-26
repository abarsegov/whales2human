"""Independent donor-weight census of carry's inside-panel substitutions."""
import collections
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import numpy as np


def main(root):
    root = Path(root).resolve()
    sys.modules['lander'] = ModuleType('lander')
    spec = importlib.util.spec_from_file_location('carry', root / 'gulf-water' / 'carry.py')
    carry = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(carry)
    source = carry.Pairs(carry.INSIDE)
    files = {}
    for name in carry.INSIDE:
        files.update({k: v for k, v in carry.F.read(root / 'aeon' / (name + '.csv.gz'))[0].items()
                      if k[1][:5] in carry.PLACE and k[1][:5] != 'aeon1'})
    pool = [(d[:-8], name.split('.')[0], w[:, 1].mean())
            for (name, d), tracks in files.items() for w in tracks if len(w) >= 4]
    assert len(pool) == len(source.pool)
    assert np.allclose([p[2] for p in pool], source.pool[:, 0], rtol=0, atol=1e-10)
    counts = collections.Counter()
    by_route = collections.defaultdict(float)
    total = tv_sum = 0.0
    for (name, day), _, _, _, near in source.rows:
        target = (day[:-8], name.split('.')[0])
        old = [list(map(int, side)) for side in near]
        assert all(0 <= i < len(pool) and pool[i][0] == target[0] for side in old for i in side)
        new = [[i for i in side if pool[i][:2] == target] for side in old]
        old_n = sum(bool(side) for side in old)
        new_n = sum(bool(side) for side in new)
        counts['pairs'] += 1
        counts['old_empty_sides'] += 2 - old_n
        counts['new_empty_sides'] += 2 - new_n
        counts['old_usable_pairs'] += bool(old_n)
        counts['new_usable_pairs'] += bool(new_n)
        counts['lost_pairs'] += bool(old_n and not new_n)
        counts['mixed_sides'] += sum(any(pool[i][:2] != target for i in side) for side in old)
        counts['old_donor_side_support'] += sum(map(len, old))
        counts['new_donor_side_support'] += sum(map(len, new))
        if not old_n:
            continue
        weights = {}
        restricted = {}
        for side, donors in enumerate(old):
            for i in donors:
                weight = 1.0 / (old_n * len(donors))
                weights[side, i] = weight
                if pool[i][:2] != target:
                    total += weight
                    by_route[(target, pool[i][:2])] += weight
        if new_n:
            for side, donors in enumerate(new):
                for i in donors:
                    restricted[side, i] = 1.0 / (new_n * len(donors))
            assert abs(sum(weights.values()) - 1) < 1e-10
            assert abs(sum(restricted.values()) - 1) < 1e-10
            tv_sum += sum(abs(weights.get(k, 0) - restricted.get(k, 0))
                          for k in weights.keys() | restricted.keys()) / 2
    assert counts['lost_pairs'] == counts['old_usable_pairs'] - counts['new_usable_pairs']
    assert abs(total - sum(by_route.values())) < 1e-9
    assert 0 <= total <= counts['old_usable_pairs']
    assert 0 <= tv_sum <= counts['new_usable_pairs'] + 1e-9
    for key in sorted(counts):
        print(f'{key}: {counts[key]}')
    print(f'expected_cross_instrument: {total:.10f}')
    print(f'cross_instrument_probability: {total / counts["old_usable_pairs"]:.10f}')
    print(f'mean_tv_surviving_pairs: {tv_sum / counts["new_usable_pairs"]:.10f}')
    for (target, origin), value in sorted(by_route.items()):
        print(f'route {target[0]}/{target[1]} <- {origin[0]}/{origin[1]}: {value:.10f}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python -I ss_check.py EXPERIMENTS_DIR')
    main(sys.argv[1])
