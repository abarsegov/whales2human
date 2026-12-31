"""FL82. A second feasibility check for the one date left open in FL81."""
from dataclasses import replace
from decimal import Decimal as D
from itertools import product, islice
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import decode, load_inputs
from witness import same_panel, witness, merge

MS, TOL = D('.001'), D('1e-8')
DAY = '2015-04-01'


def contradiction(a, b):
    if any(abs(x-y) < MS-TOL for x in a[-3:] for y in b[-3:]):
        return 'coincident suffix'
    if len(b) >= 4:
        for i in range(1, 4):
            delta = b[-2] - a[-i]
            if abs(delta) < TOL:
                break
            if delta > 0:
                if len(a)-i+1 >= 3 and a[-i] > b[-3]+TOL and delta > D('.025')+TOL:
                    return 'earlier decision'
                break
    return None


def starts(old, fixed, low, high):
    n = len(old)-3
    if n == 0:
        if low <= fixed[0] <= high:
            yield fixed[0]
        return
    low, high = max(low, fixed[0]-3*n), min(high, fixed[0]-MS*n)
    if high < low:
        return
    seen = set()
    for x in [old[0], (high+low)/2] + [low+i*MS for i in range(201)]:
        if low <= x <= high and x not in seen:
            yield x
            seen.add(x)
            if len(seen) == 201:
                return


def fills(old, fixed, x):
    n = len(old)-3
    seen = set()
    for mode in ('original', 'equal', 'proportional'):
        if mode == 'original':
            if old[0] != x:
                continue
            head = old[:n]
        elif mode == 'equal':
            head = [x+i*(fixed[0]-x)/n for i in range(n)]
        else:
            head = [x+(v-old[0])*(fixed[0]-x)/(old[-3]-old[0]) for v in old[:n]]
        seq = head + fixed
        if tuple(seq) not in seen and all(MS <= y-z <= 3 for z, y in zip(seq, seq[1:])):
            seen.add(tuple(seq))
            yield seq


def window(end, code):
    return (end-D(code+1)/10 if code < 20 else D('-Infinity'), end-D(code)/10)


def propose(c, a, b, fixed):
    for x in starts(a, fixed, *window(b[-1], c.features[6])):
        for y in starts(b, b[-3:], *window(x, c.features[5])):
            if y >= x:
                continue
            for av, bv in product(fills(a, fixed, x), fills(b, b[-3:], y)):
                yield av, bv


def alter(s, data, changes):
    groups, linked, conflicts = data
    touched = {line for line, _ in changes}
    new = []
    for group in groups:
        rows = []
        for c in group:
            if c.line in touched:
                seq = [changes.get((c.line, i), x) for i, x in enumerate(c.times)]
                assert all(MS <= y-z <= 3 for z, y in zip(seq, seq[1:]))
                c = replace(c, times=seq)
            rows.append(c)
        new.append(rows)
    return s.opportunities(new, linked, conflicts)


def examine(s, data, cases, c):
    calls = {v.line: v for group in data[0] for v in group}
    a, b = calls[c.a].times[:c.h], calls[c.b].times[:c.k]
    assert c.date == DAY and calls[c.b].role == 1 and calls[c.a].role > 1
    p, q = a[-2]-a[-3], a[-1]-a[-2]
    fixed = [a[-1]-p*p/q-p, a[-1]-p*p/q, a[-1]]
    assert not contradiction(a, b)
    reason = contradiction(a[:-3] + fixed, b)
    if reason is not None:
        print('opposite sign excluded by', reason)
        return None, True
    count = 0
    for count, (av, bv) in enumerate(islice(propose(c, a, b, fixed), 20000), 1):
        aa = replace(calls[c.a], times=av)
        bb = replace(calls[c.b], times=bv)
        if any(abs(x-y) <= MS for x in av for y in bv):
            continue
        if any(list(s.find_candidate(bb, k, [aa], D('.025'))) for k in range(2, len(bv)-1)):
            continue
        changes = {(line, j): x for line, seq in [(c.a, av), (c.b, bv)] for j, x in enumerate(seq)}
        rebuilt = alter(s, data, changes)
        if same_panel(cases, rebuilt, {c.date}):
            print('opposite sign constructed after', count, 'trials')
            return changes, False
    print('inconclusive after', count, 'trials')
    return None, False


def main(args):
    s, panel, data = load_inputs(args)
    cases = s.opportunities(*data)
    groups = s.date_groups(panel)
    free = sorted(day for day in groups if not any(decode(c.features[:10]) for c in groups[day]))
    assert len(free) == 4 and DAY in free and len(groups[DAY]) == 1
    built = {d: witness(s, data, cases, d, groups[d]) for d in free if d != DAY}
    assert all(w is not None for w in built.values())
    extra, excluded = examine(s, data, cases, groups[DAY][0])
    if extra is not None:
        built[DAY] = extra
    observed = s.analyze(panel)['gain']
    gains = []
    largest = 0
    for mask in product([0, 1], repeat=len(built)):
        reverse = {day for day, flip in zip(built, mask) if flip}
        changes = merge(built[d] for d in reverse)
        assert changes is not None
        new = alter(s, data, changes)
        assert same_panel(cases, new, reverse)
        formal = s.analyze(panel, signs={d:-1 for d in reverse}, details=True)
        result = s.analyze(new, details=True)
        for c, d in zip(formal['cases'], result['cases']):
            largest = max(largest, *(abs(c[k]-d[k]) for k in ('base', 'added')))
        assert largest < 1e-10 and abs(result['gain']-formal['gain']) < 1e-10
        gains.append(result['gain'])
    print('witnessed', len(gains), 'upper', 2**(len(free)-int(excluded)))
    print('maximum refitted prediction error %.4g s' % largest)
    print('at least observed', sum(v >= observed-1e-12 for v in gains), 'of', len(gains))
    print('range %.9f to %.9f ms' % (1000*min(gains), 1000*max(gains)))


if __name__ == '__main__':
    main(sys.argv[1:])
