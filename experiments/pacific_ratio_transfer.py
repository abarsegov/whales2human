"""Cross-archive test of the fixed T-4022 local-ratio forecast."""
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import json
import math
import re
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'short-long-motifs'
PAC = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def pin(path, expected):
    assert sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == expected


pin(SOURCE/'score.py', 'd8c93e206993cfb2b11926f1efff4e64758df1fb54404bcdd3927c6cb99c37e1')
parent = runpy.run_path(str(SOURCE/'score.py'))
Audit = runpy.run_path(str(HERE/'slx_verify.py'))['Audit']
MODELS = parent['MODELS']


def pacific(path, verbose):
    assert sha256(Path(path).read_bytes()).hexdigest() == PAC
    with open(path, encoding='utf-8-sig', newline='') as f:
        raw = list(csv.DictReader(f))
    seen, out, coarse, exclusions = set(), [], set(), Counter()
    for i, r in enumerate(raw, 1):
        try:
            day = datetime.strptime(r['date'], '%Y-%m-%d').date().isoformat()
        except ValueError:
            exclusions['no_date'] += 1
            continue
        if '1992-06-01' <= day <= '1993-04-30':
            ms = [1000 * float(v) for col, v in r.items()
                  if re.fullmatch(r'ICI\d+', col) and v not in ('', 'NA') and float(v) > 0]
            if ms and all(abs(x - 5 * round(x/5)) < .051 for x in ms):
                coarse.add(day)
        n = int(r['nclicks'])
        if not 6 <= n <= 10:
            exclusions['size'] += 1
            continue
        if 'NOISE' in r['coda_type'].upper():
            exclusions['noise'] += 1
            continue
        try:
            gaps = tuple(float(r[f'ICI{j}']) for j in range(1, n))
        except ValueError:
            exclusions['parse'] += 1
            continue
        if not all(math.isfinite(x) and x >= .015 for x in gaps):
            exclusions['gap'] += 1
            continue
        if (day, n, gaps) in seen:
            exclusions['same_vector'] += 1
            continue
        seen.add((day, n, gaps))
        out.append((i, day, n, r['loc'], gaps))
    assert len(out) + sum(exclusions.values()) == len(raw) and len(coarse) == 21
    fine = [r for r in out if r[1] not in coarse]
    assert len(fine) >= 100 and len(set(r[1] for r in fine)) >= 8
    if verbose:
        print('S02 rows', len(raw), 'excluded', dict(sorted(exclusions.items())), 'coarse dates', len(coarse))
        for label, rows in (('all', out), ('primary', fine)):
            print(label, 'codas', len(rows), 'gaps', sum(r[2]-5 for r in rows),
                  'dates', len({r[1] for r in rows}), 'locations', len({r[3] for r in rows}),
                  'text IDs', sum(not raw[r[0]-1]['coda_number'].isdigit() for r in rows))
            print('sizes', dict(sorted(Counter(r[2] for r in rows).items())))
    return out, fine


def copy_sets(path, train):
    tools = HERE.parent / 'tools'
    pin(tools/'coda-pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rules = runpy.run_path(str(tools/'coda_pairs.py'))
    with open(path, encoding='utf-8-sig', newline='') as f:
        keys = {i: int(r['codaNUM2018']) for i, r in enumerate(csv.DictReader(f), 2)}
    all_links = set(keys[i] for i in rules['other']('DominicaCodas'))
    second = set(keys[i] for i in rules['second']('DominicaCodas'))
    assert second <= all_links and not all_links.intersection(r[0] for r in train)
    return second, all_links


def fmt(a):
    return ' '.join(f'{v:+.7f}' for v in a)


def by_group(nums, keys):
    ix = defaultdict(list)
    for i, k in enumerate(keys):
        ix[k].append(i)
    return np.asarray([np.mean(nums[ix[k]], axis=0) for k in sorted(ix)])


class Model:
    def __init__(self, train):
        self.ordered = parent['fit'](train)
        self.decoys = [parent['fit'](train, b) for b in range(16)]
        self.prob = {}
        self.audit = Audit(train)

    def score(self, rows):
        out = []
        for k, date, n, site, g in rows:
            seq = []
            for j in range(3, n-1):
                # Features and checks see no later interval or coda length.
                available = g[:j+1]
                x, y = parent['features'](available, j)
                if x not in self.prob:
                    p = parent['predictions'](self.ordered, self.decoys, x)
                    self.prob[x] = np.stack([p[m] for m in MODELS])
                loss = -np.log2(self.prob[x][:, y])
                xa, ya, la = self.audit.score(available, j)
                assert tuple(xa) == x and ya == y and np.max(np.abs(loss-la)) < 1e-9
                seq.append((x, y, loss, x in self.ordered[3]))
            out.append((k, date, n, site, seq))
        return out


def aggregate(rows):
    averages = np.array([np.mean([x[2] for x in r[4][1:]], axis=0) for r in rows])
    return by_group(averages, [r[1] for r in rows])


def check_reference(train, rows, verbose):
    pin(SOURCE/'result.json', '005ca00bbed012daf7f6eb630ae8c0d98371116248b0004d9de4c35645121a11')
    frozen = json.loads((SOURCE/'result.json').read_bytes())['primary']
    days = sorted({r[1] for r in rows})
    assert (len(train), len({r[1] for r in train}), sum(r[2]-3 for r in train)) == (3670, 82, 6865)
    assert (len(rows), len(days), sum(r[2]-5 for r in rows)) == (284, 13, 779)
    assert days == sorted(frozen['day'])
    actual = aggregate(rows)
    expected = np.array([[frozen['day'][d][m]['loss'] for m in MODELS] for d in days])
    assert np.max(abs(actual-expected)) < 1e-9
    if verbose:
        print('S01 train 3670 codas, 6865 gaps, 82 dates. Test 284 codas, 779 gaps, 13 dates')
        print('All 78 date losses match T-4022. Model order', *MODELS)
        print('equal dates', fmt(actual.mean(axis=0)))


def describe(a):
    # Paired date resampling with the exact parent RNG; generate once per size.
    n = len(a)
    assert n >= 2
    if n not in DRAWS:
        DRAWS[n] = np.random.default_rng(20261228).integers(0, n, (10000, n))
    draw = DRAWS[n]
    ci = np.quantile(a[draw].mean(axis=1), [.025, .975])
    loo = (a.sum()-a)/(n-1)
    return [a.mean(), *ci, loo.min(), loo.max()]


DRAWS = {}


def panel(rows, label):
    v = aggregate(rows)
    print(label, 'codas', len(rows), 'fifth and later gaps', sum(r[2]-5 for r in rows),
          'dates', len(v), 'loss', *MODELS)
    print(fmt(v.mean(axis=0)))
    print('rival minus fragment, date interval, leave-one range, positive dates, pass')
    passes = []
    for m in parent['RIVALS']:
        delta = v[:, MODELS.index(m)]-v[:, 3]
        stats = describe(delta)
        passes.append(bool(stats[0] >= .10 and stats[1] > 0))
        print(m, fmt(stats), int(sum(delta > 0)), passes[-1])
    print('joint gate', all(passes))


def transfer(rows):
    panel(rows, 'S02 primary')
    classes = Counter(p[1] for r in rows for p in r[4][1:])
    print('pooled targets by class', [classes[i] for i in range(5)])
    ranks = [v for r in rows for v in r[4][1:]]
    missing = [v for v in ranks if not v[3]]
    assert all(abs(v[2][2]-v[2][3]) < 1e-12 for v in missing)
    print('unseen three-bin input, exact backoff to prefix', len(missing))


def paired(rows, label, detailed):
    pairs = [r[4][:2] for r in rows]
    dates = [r[1] for r in rows]
    diff = np.array([[loss[2]-loss[3] for _, _, loss, _ in seq] for seq in pairs])
    daily = by_group(diff, dates)
    print(label, 'paired codas', len(rows), 'dates', len(daily), 'mean, date interval, omit-one range')
    for i, name in enumerate(('gap four', 'gap five')):
        print(name, fmt(describe(daily[:, i])), 'unsupported', sum(not seq[i][3] for seq in pairs))
    delta = daily[:, 1]-daily[:, 0]
    print('five minus four', fmt(describe(delta)))
    if not detailed:
        return
    nd = Counter(dates)
    wt = [1/(len(nd)*nd[d]) for d in dates]
    cells = defaultdict(lambda: np.zeros((2, 2)))
    for w, seq, gain in zip(wt, pairs, diff):
        for j, (x, _, _, supported) in enumerate(seq):
            assert supported or abs(gain[j]) < 1e-12
            cells[x][j] += [w, w*gain[j]]
    within = mix = unmatched = 0.
    shared_cells = 0
    shared = np.zeros(2)
    for (p, a), (q, b) in cells.values():
        if p > 0 and q > 0:
            shared_cells += 1
            shared += [p, q]
            u, v = a/p, b/q
            within += .5*(p+q)*(v-u)
            mix += .5*(q-p)*(v+u)
        else:
            unmatched += b-a
    assert abs(delta.mean()-within-mix-unmatched) < 1e-10
    print('shared / union contexts', shared_cells, len(cells), 'shared mass by position', fmt(shared))
    print('change: within context, context frequencies, unmatched', fmt([within, mix, unmatched]))


def positions(dom, pac):
    for name, rows in [('S01', dom), ('S02', pac)]:
        paired(rows, name+' all long', False)
        paired([r for r in rows if r[2] >= 7], name+' both nonfinal', True)


def stress(dom, all_pacific, pac, second, linked):
    panel(all_pacific, 'S02 all dates')
    panel([r for r in dom if r[0] not in second], 'S01 canonical')
    panel([r for r in dom if r[0] not in linked], 'S01 no listed endpoints')
    for n in range(6, 11):
        panel([r for r in pac if r[2] == n], f'S02 size {n}')
    sites = sorted({r[3] for r in pac})
    omitted = np.array([aggregate([r for r in pac if r[3] != s]).mean(axis=0)
                        for s in sites])
    balanced = np.mean([aggregate([r for r in pac if r[3] == s]).mean(axis=0)
                        for s in sites], axis=0)
    print('S02 primary, equal locations then leave-one-location range, points only')
    for name in parent['RIVALS']:
        j = MODELS.index(name)
        diff = omitted[:, j] - omitted[:, 3]
        print(name, fmt([balanced[j]-balanced[3], diff.min(), diff.max()]))


if __name__ == '__main__':
    s01, s02, mode = sys.argv[1:]
    train, test, _, _ = parent['read'](s01)
    all_pacific, fine = pacific(s02, mode == 'check')
    second, linked = copy_sets(s01, train)
    model = Model(train)
    dom = model.score(test)
    check_reference(train, dom, mode == 'check')
    if mode == 'primary':
        transfer(model.score(fine))
    elif mode == 'position':
        positions(dom, model.score(fine))
    elif mode == 'stress':
        complete = model.score(all_pacific)
        ids = {r[0] for r in fine}
        stress(dom, complete, [r for r in complete if r[0] in ids], second, linked)
    elif mode != 'check':
        raise ValueError(mode)
