import csv
import gzip
import importlib.util
import math
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('sizes_reference', ROOT / 'two-sizes' / 'sizes.py')
sizes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sizes)


def wrap(v):
    return (v + 180.0) % 360.0 - 180.0


def reference():
    with (ROOT / 'two-sizes' / 'ranged.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    with gzip.open(ROOT / 'two-ends' / 'ends.csv.gz', 'rt', newline='') as f:
        ends = list(csv.DictReader(f))
    assert all(0 <= int(r['row']) < len(ends) for r in rows)
    result = {}
    for outcome in ('depth', 'sideways'):
        selected = [r for r in rows if r[outcome] and r.get('clear', '1') == '1']
        w = sizes.Whales(outcome, str(ROOT / 'two-sizes' / 'ranged.csv'))
        z = w.plain()
        assert len(selected) == len(z)
        pairs = {}
        for kind in ('same', 'other'):
            ii, jj = w.pairs(1, 45, kind)
            pairs[kind] = [(int(i), int(j)) for i, j in zip(ii, jj)
                           if abs(math.degrees(np.angle(np.exp(1j * (w.a[i] - w.a[j]))))) > 60]
        common_targets = set(j for _, j in pairs['same']) & set(j for _, j in pairs['other'])
        common_dates = set(w.date[j] for _, j in pairs['same']) & set(w.date[j] for _, j in pairs['other'])

        def score(name, ps):
            counts = Counter(j for _, j in ps)
            numerator = denominator = 0.0
            for i, j in ps:
                c = math.cos(w.a[i] - w.a[j]) if outcome == 'sideways' else 1.0
                weight = 1 / counts[j]
                numerator += weight * c * z[i] * z[j]
                denominator += weight * c * c * (z[i] ** 2 + z[j] ** 2) / 2
            result[outcome + '_' + name] = (len(ps), len(counts), len({w.date[j] for _, j in ps}), float(numerator / denominator) if denominator else float('nan'))
        for kind, ps in pairs.items():
            score(kind, ps)
            score(kind + '_common', [(i,j) for i,j in ps if j in common_targets])
            score(kind + '_days', [(i,j) for i,j in ps if w.date[j] in common_dates])
        if outcome == 'sideways':
            selected_ends = [ends[int(r['row'])] for r in selected]
            assert all(r['file'] == e['file'] and r['deployment'] == e['deployment'] for r,e in zip(selected, selected_ends))
            def bearing(e, endpoint):
                return math.degrees(math.atan2(float(e['y' + endpoint]), float(e['x' + endpoint])))
            turn_within = [wrap(bearing(e, '1') - bearing(e, '0')) for e in selected_ends]
            meaningful = [(v, w.raw[i]) for i,v in enumerate(turn_within) if abs(v) > .5 and w.raw[i] != 0]
            assert sum(a*b > 0 for a,b in meaningful) / len(meaningful) > .5
            all_i, all_j = w.pairs(1, 45, 'other')
            directed = [(int(i),int(j),wrap(bearing(selected_ends[j], '0') - bearing(selected_ends[i], '1')) * np.sign(w.raw[i])) for i,j in zip(all_i, all_j)]
            for name, lo, hi in [('behind5', -90, -5), ('behind12', -90, -12), ('ahead5', 5, 90)]:
                score(name, [(i,j) for i,j,turn in directed if lo < turn < hi])
    return result


if __name__ == '__main__':
    for key, value in reference().items():
        print(key, value)
