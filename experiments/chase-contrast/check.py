"""Independent nominal-case audit using the pinned brief-chase checker."""
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'brief-chase' / 'check.py'
DIGEST = 'f4178016f1f735803c1c116832fe911bfb71115d0e131c76b92c26701c8ae235'


def load_parent():
    source = PARENT.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(source).hexdigest() != DIGEST:
        raise ValueError('parent checker hash mismatch')
    spec = importlib.util.spec_from_file_location('verified_prefix_checker', PARENT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clamp(x):
    return min(Fraction(1), max(Fraction(0), x))


def forecasts(labels, short, stale):
    counts = Counter(row[0] for row in labels)
    p = [Fraction(counts[j] + 1, 28) for j in range(3)]
    d = Fraction(int(short) * 25 - sum(row[1] for row in labels), 250)
    old = Fraction(int(stale) * 25 - sum(row[2] for row in labels), 250)

    def shift(delta, target):
        actual = max(-p[target], min(p[0], delta))
        q = p.copy()
        q[0] -= actual
        q[target] += actual
        return q

    def fixed(delta):
        h = p[1] + p[2]
        q = clamp(p[1] / h + delta)
        return [p[0], h * q, h * (1 - q)]

    return [p, shift(d, 1), shift(d, 2), shift(old, 1), fixed(d), fixed(old)]


def main():
    parent = load_parent()
    events, pressure = parent.tables()
    for tag, minutes in pressure.items():
        times = [row[0] for row in minutes]
        if len(times) != len(set(times)):
            raise ValueError('duplicate minute time: ' + tag)
    rows = sorted(parent.independent(events, pressure))
    if len(rows) != 398:
        raise ValueError(f'expected 398 cases, got {len(rows)}')
    reconstructed = []
    for index, locators, features, (short, stale, ended) in rows:
        group, tag, t = index
        full = parent.prefix(events[tag, 'RC'], float('inf'))
        found = [(start, end) for start, end, n in full if n == locators[2]]
        if len(found) != 1:
            raise ValueError('B RC locator is not unique')
        _, end = found[0]
        if ended != (end <= t + 15000):
            raise ValueError('end classification mismatch')
        marked = any(abs(start - end) <= 1000 for start, _, _ in
                     parent.prefix(events[tag, 'BUZZ'], float('inf')))
        label = (1 if marked else 2) if ended else 0
        reconstructed.append((index, locators, features, label, short, stale))
    if (sum(r[4] for r in reconstructed), sum(r[3] != 0 for r in reconstructed),
        sum(r[3] == 1 for r in reconstructed)) != (63, 129, 74):
        raise ValueError('nominal totals mismatch')
    raw = subprocess.check_output([sys.executable, '-I', '-B', str(HERE / 'score.py'), '--cases'], text=True)
    reported = json.loads(raw)
    if not isinstance(reported, list) or len(reported) != len(reconstructed):
        raise ValueError('scorer case count mismatch')
    by_key = {}
    for case in reported:
        key = (case['group'], case['b'], case['time'])
        if key in by_key:
            raise ValueError('duplicate scorer case')
        by_key[key] = case
    losses = defaultdict(lambda: [[], [], []])
    for index, locators, x, label, short, stale in reconstructed:
        case = by_key.pop(index)
        if (case['rows'] != list(locators) or case['label'] != label or
            type(case['short']) is not bool or case['short'] != short or
            type(case['stale']) is not bool or case['stale'] != stale):
            raise ValueError('case metadata mismatch')
        choices = []
        for order, (other, _, z, y, s, old) in enumerate(reconstructed):
            if other[0] != index[0]:
                choices.append((math.fsum(abs(a - b) for a, b in zip(x, z, strict=True)),
                                other, order, (y, s, old)))
        choices.sort(key=lambda v: (v[0], v[1], v[2]))
        if len(choices) < 25:
            raise ValueError('insufficient neighbors')
        vectors = forecasts([v[3] for v in choices[:25]], short, stale)
        observed = case['pred']
        if len(observed) != 6 or any(len(v) != 3 for v in observed):
            raise ValueError('invalid forecast shape')
        for expected, actual in zip(vectors, observed, strict=True):
            if any(not math.isfinite(float(a)) or abs(float(e) - float(a)) > 1e-12
                   for e, a in zip(expected, actual, strict=True)):
                raise ValueError('forecast mismatch')
        for bucket, vector in zip(losses[index[0]], (vectors[0], vectors[4], vectors[5]), strict=True):
            bucket.append(sum((vector[j] - int(label == j)) ** 2 for j in range(3)))
    if by_key or set(losses) != set(range(6)):
        raise ValueError('case matching or group count mismatch')
    means = [sum((sum(losses[g][k]) / len(losses[g][k]) for g in range(6)), Fraction()) / 6
             for k in range(3)]
    print('398 nominal cases verified. Equal-group losses (shared, fixed, fixed-old) ' +
          ' '.join(f'{float(v):.8f}' for v in means))


if __name__ == '__main__':
    main()
