"""FL81. Construct sign-reversed prefixes and check the whole opportunity panel."""
from dataclasses import replace
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import decode, load_inputs


def same_panel(original, altered, reverse):
    if len(original) != len(altered):
        return False
    for c, d in zip(original, altered):
        if replace(c, features=None) != replace(d, features=None):
            return False
        if c.features is None or d.features is None:
            if c.features != d.features:
                return False
            continue
        if any(abs(x - y) > 1e-10 for x, y in zip(c.features[:10], d.features[:10])):
            return False
        if c.y is not None:
            sign = -1 if c.date in reverse else 1
            if abs(c.features[-1] * sign - d.features[-1]) > 1e-10:
                return False
    return True


def alternatives(call, h):
    assert call.role > 1
    t = call.times
    p, q = t[h - 2] - t[h - 3], t[h - 1] - t[h - 2]
    shift = q - p * p / q
    for start in range(h - 2):
        yield {(call.line, j): t[j] + shift for j in range(start, h - 1)}


def merge(changes):
    joint = {}
    for part in changes:
        for key, value in part.items():
            if joint.setdefault(key, value) != value:
                return None
    return joint


def replay(s, data, plan):
    groups, linked, conflicts = data
    touched = {line for line, _ in plan}
    altered = []
    for group in groups:
        new = []
        for call in group:
            if call.line not in touched:
                new.append(call)
                continue
            assert call.role > 1
            times = [plan.get((call.line, i), t) for i, t in enumerate(call.times)]
            if any(not D('.001') <= y - x <= 3 for x, y in zip(times, times[1:])):
                return None
            if call.tag == 'sw106a' and times[-1] >= s.TAG_OFF:
                return None
            new.append(replace(call, times=times))
        altered.append(new)
    return s.opportunities(altered, linked, conflicts)


def witness(s, data, cases, day, rows):
    lookup = {c.line: c for g in data[0] for c in g}
    for parts in product(*(alternatives(lookup[c.a], c.h) for c in rows)):
        plan = merge(parts)
        if plan is None:
            continue
        rebuilt = replay(s, data, plan)
        if rebuilt is not None and same_panel(cases, rebuilt, {day}):
            return plan
    return None


def main(args):
    s, panel, data = load_inputs(args)
    cases = s.opportunities(*data)
    groups = s.date_groups(panel)
    dates = sorted(groups)
    free = {day for day in dates if not any(decode(c.features[:10]) for c in groups[day])}
    assert len(free) == 4
    built = {}
    for day in sorted(free):
        plan = witness(s, data, cases, day, groups[day])
        print(day, 'rows', len(groups[day]), 'witness', plan is not None)
        if plan is not None:
            built[day] = plan
    moments = s.moments(groups)
    baselines = {}
    obs = s.analyze(panel, baselines=baselines, stats=moments)['gain']
    counts = dict(all=[], compatible=[], reconstructed=[])
    maximum = 0
    for pattern in product((-1, 1), repeat=len(dates)):
        if pattern[0] == -1:
            continue
        pair = []
        for factor in [1, -1]:
            signs = {d: v * factor for d, v in zip(dates, pattern)}
            reverse = {d for d in dates if signs[d] < 0}
            result = s.analyze(panel, signs, baselines, moments, details=True)
            gain = result['gain']
            pair.append([c['added'] for c in result['cases']])
            counts['all'].append(gain)
            if reverse <= free:
                counts['compatible'].append(gain)
                if reverse <= built.keys():
                    joint = merge(built[d] for d in reverse)
                    assert joint is not None
                    other = replay(s, data, joint)
                    assert other is not None and same_panel(cases, other, reverse)
                    recalc = s.analyze(other, details=True)
                    assert abs(recalc['gain'] - gain) < 1e-10
                    assert all(abs(x['added'] - y['added']) < 1e-10 for x, y in
                               zip(recalc['cases'], result['cases']))
                    counts['reconstructed'].append(recalc['gain'])
        maximum = max(maximum, max(abs(x-y) for x, y in zip(*pair)))
    assert maximum < 1e-12
    assert len(counts['reconstructed']) == 2 ** len(built)
    assert len(counts['compatible']) == 16
    assert sum(x >= obs - 1e-12 for x in counts['all']) == 398
    print('largest complementary prediction difference %.3g s' % maximum)
    print('observed %.9f ms' % (1000 * obs))
    for name, values in counts.items():
        scale = 2 if name == 'all' else 1
        above = sum(x >= obs - 1e-12 for x in values)
        print(name, 'at least observed', above, 'of', len(values),
              'classes', above // scale, 'of', len(values) // scale,
              'gain range %.9f to %.9f ms' % (min(values)*1000, max(values)*1000))
    print('Timing realizations from', len(counts['reconstructed']), 'to', len(counts['compatible']))


if __name__ == '__main__':
    main(sys.argv[1:])
