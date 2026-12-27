"""Two-tag retention checks on the frozen S01 / S02 experiment."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import json
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError('Enable assertions')
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent/'tools'
PC = runpy.run_path(str(HERE/'pacific_corruption.py'))
ref = PC['ref']
bounds = runpy.run_path(str(HERE/'dup_verify.py'))['exact_bounds']


def pin(path, expected):
    assert sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == expected


def mapping(path, verbose):
    pin(TOOLS/'coda_pairs.py', '035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b')
    pin(TOOLS/'coda-pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rules = runpy.run_path(str(TOOLS/'coda_pairs.py'))
    train, test, _ = ref.read(path)
    assert (len(train), len(test), len(set(r[1] for r in test))) == (4541, 3482, 14)
    with open(path, encoding='utf-8-sig', newline='') as f:
        raw = dict(enumerate(csv.DictReader(f), 2))
    with (TOOLS/'coda-pairs.csv').open(encoding='utf-8', newline='') as f:
        links = [r for r in csv.DictReader(f) if r['table'] == 'DominicaCodas']
    rowkey = {i: int(r['codaNUM2018']) for i, r in raw.items()}
    remove, touched = set(), set()
    cases = Counter()
    eligible = {r[0] for r in test}
    for row in links:
        a, b = int(row['line']), int(row['other_line'])
        dates = [ref.dt.datetime.strptime(raw[j]['Date'].replace('-', '/'), '%d/%m/%Y')
                 for j in (a, b)]
        assert a != b and dates[0] == dates[1]
        reject = int(row['click_twice']) if int(row['click_twice'] or 0) else max(a, b)
        assert reject in (a, b)
        remove.add(reject)
        touched.update([a, b])
        cases[sum(rowkey[j] in eligible for j in (a, b))] += 1
    assert remove == rules['second']('DominicaCodas')
    listed = {rowkey[j] for j in touched}
    assert not listed.intersection(r[0] for r in train)
    drop = eligible.intersection(rowkey[j] for j in remove)
    optional = eligible & listed
    if verbose:
        print('train', len(train), 'listed train 0. Original test', len(test), 'dates 14')
        print('links', len(links), 'part links', sum(int(r['part']) != 0 for r in links),
              'endpoints', len(touched), 'canonical exclusions', len(remove))
        print('links by number of eligible endpoints', dict(sorted(cases.items())))
        print('eligible touched', len(optional), 'eligible removed', len(drop))
        for name, deleted in [('all', set()), ('canonical', drop), ('untouched', optional)]:
            keep = [r for r in test if r[0] not in deleted]
            print(name, len(keep), 'dates', len({r[1] for r in keep}),
                  'sizes', dict(sorted(Counter(r[2] for r in keep).items())))
    return train, test, drop, optional


def scores(train, rows, arm):
    pack = []
    for k, date, n, p in rows:
        o = ref.corrupt(k, p, arm)
        assert o[0] == 0 and o[-1] == 1
        pack.append((k, date, n, arm, o))
    bank = ref.bank(train, 'ordered')
    templates = {(n, k): p for n, k, p in ref.templates(train, 'ordered')}
    answers = PC['decode']([c[-1] for c in pack], bank)
    sample = {}
    for i, case in enumerate(pack):
        sample.setdefault(case[1:3], i)
    indices = sorted(sample.values())
    direct = dict(zip(indices, ref.decode([pack[i] for i in indices], bank)))
    expected = json.loads((HERE/'coda-unknown-corruption/result.json').read_bytes())['armpanels'][arm]
    losses = defaultdict(list)
    values = []
    for i, (r, a, case) in enumerate(zip(rows, answers, pack, strict=True)):
        k, date, n, p = r
        obs = case[-1]
        if i in direct:
            b = direct[i]
            assert a[1] == b[1] and a[3:] == b[3:] and abs(a[0]-b[0]) < 1e-8
            assert np.allclose(a[2], b[2], rtol=0, atol=1e-10)
        before = ref.metrics(p, obs, obs)
        after = ref.metrics(p, a[2], obs)
        assert PC['verify'].audit(p, obs, a, templates) == after
        cost = [F(int(x[-2]+x[-1]), n) for x in (before, after)]
        losses[date].append(cost)
        values.append((k, date, n, cost[0]-cost[1]))
    for date, daily in losses.items():
        for i, model in enumerate(('identity', 'ordered')):
            obs = mean(a[i] for a in daily)
            assert abs(float(obs)-expected['day'][model][date]['loss']) < 1e-8
    return values


def pacific(arm):
    p = HERE/'pc-primary.txt'
    pin(p, '8dc4b3eda108433c787a50568336b16ce03ff286d7456fa10f93c9977a673bf2')
    lines = p.read_text(encoding='utf-8').splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(arm+' '))
    offset = lines.index('true size, n, pooled loss identity ordered shuffled grid', start)+1
    nums, diff = {}, {}
    for line in lines[offset:offset+7]:
        size, n, base, loss, _, _ = line.split()
        size, n = int(size), int(n)
        den = n*size
        assert den < 1000000
        err = round(F(loss)*den)
        assert abs(F(loss)-F(err, den)) <= F(1, 2000000)
        nums[size] = n
        diff[size] = F(int(arm[-1]), size) - F(err, den)
    assert sum(nums.values()) == 17954
    return nums, diff


def fmt(seq):
    return ' '.join(f'{float(v):+.7f}' for v in seq)


def weighted(counts, costs):
    return sum(counts[n] * costs[n] for n in counts)/sum(counts.values())


def compare(values, drop, optional, pac):
    nums, fixed = pac
    print('rows, equal date S01, leave-date range | S01 mix: S01 S02 | S02 mix: S01 S02')
    for name, omit in [('original', set()), ('canonical', drop), ('untouched', optional)]:
        byday, bysize = defaultdict(list), defaultdict(list)
        for k, date, n, value in values:
            if k not in omit:
                byday[date].append(value)
                bysize[n].append(value)
        assert len(byday) == 14 and set(bysize) == set(nums)
        daily = [mean(v) for v in byday.values()]
        loo = [(sum(daily)-d)/(len(daily)-1) for d in daily]
        sizes = {n: len(v) for n, v in bysize.items()}
        local = {n: mean(v) for n, v in bysize.items()}
        print(name, sum(sizes.values()), fmt([mean(daily), min(loo), max(loo)]),
              '|', fmt([weighted(sizes, local), weighted(sizes, fixed)]),
              '|', fmt([weighted(nums, local), weighted(nums, fixed)]))


def envelope(values, optional, pac):
    nums, fixed = pac

    def interval(key, target):
        groups = defaultdict(lambda: ([], []))
        for r in values:
            groups[key(r)][r[0] in optional].append(target(r))
        assert all(a for a, _ in groups.values())
        return {k: bounds(a, b) for k, (a, b) in groups.items()}

    def combine(parts, weights):
        return [weighted(weights, {k: v[i] for k, v in parts.items()}) for i in range(2)]

    raw = lambda r: r[3]
    day = interval(lambda r: r[1], raw)
    print('S01 equal dates', fmt(combine(day, dict.fromkeys(day, 1))))
    print('S01 own pooled', fmt(interval(lambda r: 0, raw)[0]))
    print('S02 at variable S01 weights', fmt(interval(lambda r: 0, lambda r: fixed[r[2]])[0]))
    print('S01 at S02 weights', fmt(combine(interval(lambda r: r[2], raw), nums)))
    print('S02 own fixed', fmt([weighted(nums, fixed)]))


if __name__ == '__main__':
    path, mode = sys.argv[1:]
    train, test, drop, optional = mapping(path, mode == 'map')
    if mode == 'compare':
        for arm in ('erase1', 'erase2'):
            print(arm)
            compare(scores(train, test, arm), drop, optional, pacific(arm))
    elif mode == 'bounds':
        for arm in ('erase1', 'erase2'):
            print(arm)
            envelope(scores(train, test, arm), optional, pacific(arm))
    elif mode != 'map':
        raise ValueError(mode)
