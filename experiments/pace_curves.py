"""PC. Independent tempo calibration audit of T-3419. See pace-curves.md."""
import csv
import gzip
import hashlib
import io
import math
import runpy
import subprocess
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import fmean

BASE = 'daba796b52be127cec3c4bf828cc6f364b9f493f'
MANIFEST = 'f821fe3b45e2707cd6738b919ae27395f3efdae0ba608242ef6d65cc04001526'
LEDGER = 'be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5'


def checked(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('input digest mismatch')
    return data


def published(root, folder):
    files = list(csv.DictReader(checked((folder / 'inputs.csv').read_bytes(),
                                        MANIFEST).decode().splitlines()))
    assert len(files) == 74 and len(set(f['file'] for f in files)) == len(files)
    cmd = ['git', '-C', str(root), 'cat-file', '--batch']
    keys = [f"{BASE}:experiments/{r['file']}\n" for r in files]
    pipe = io.BytesIO(subprocess.check_output(cmd, input=''.join(keys).encode()))
    data = {}
    for f in files:
        _, kind, size = pipe.readline().split()
        assert kind == b'blob'
        src = checked(pipe.read(int(size)), f['sha256'])
        assert pipe.read(1) == b'\n'
        if f['file'].startswith('whale-minutes/minutes/'):
            data[Path(f['file']).name.split('.')[0]] = src
    assert len(data) == 24
    return data


def delta(a, b):
    return (b - a + 1800) % 3600 - 1800


def outcomes(track, m):
    pair = [track.get(m + i) for i in (2, 3)]
    if any(r is None or r[1] is None for r in pair):
        return 'missing'
    if min(r[0] for r in pair) < 12:
        return 'sparse'
    change = delta(pair[0][1], pair[1][1])
    return 'tie' if change in (0, -1800) else str(int(change > 0))


def pace(a, b):
    return (1 if a > b else -1 if a < b else 0, Fraction(max(a, b), min(a, b)))


def history(track, m):
    (n, x, a), (k, y, b) = track[m - 1], track[m]
    assert min(n, k) >= 12 and min(a, b) > 0 and None not in (x, y)
    return x, y, max(-1., min(delta(x, y) / 20, 1.)), pace(a, b)


def fixed(votes):
    return .1 * fmean(side * speed * min(1., math.log(float(ratio)) / math.log(1.1))
                      for side, speed, ratio in votes)


def issue(entry, tracks):
    rec, f = entry['rec'], entry['file']
    m, subject = int(entry['m']), int(entry['B'])
    track = tracks[f, subject]
    x, y, drift, own_pace = history(track, m)
    angular, votes = [], []
    for col, side in (('minus', -1), ('plus', 1)):
        if entry[col] == '':
            continue
        other = int(entry[col])
        assert other != subject
        old, now, d, change = history(tracks[f, other], m)
        for diff in (delta(x, old), delta(y, now)):
            assert 150 <= side * diff <= 1650
        angular.append(d * math.cos(math.radians(delta(y, now) / 10)))
        votes.append((side, *change))
    rotation = [v[1:] for v in votes[1:]] + [own_pace]
    rotated = [(v[0], *u) for v, u in zip(votes, rotation, strict=True)]
    own = .5 + .2 * drift
    p = own + .1 * fmean(angular)
    pred = {'motion': p, 'cue': p + fixed(votes), 'rotated': p + fixed(rotated),
            'reverse': p - fixed(votes), 'own': own}
    for k, prob in pred.items():
        assert abs(float(entry[k]) - prob) < 1e-11, k
    result = outcomes(track, m)
    assert result == entry['y']
    site = 'NEC' if rec.isdigit() else rec[:3]
    net = 'AEON' if site in ('NEC', 'AE2') or rec == 'WIL2020-371' else 'ADEON'
    return dict(block=entry['block'], day=f[:8], site=site, net=net, p=p, pred=pred,
                true=votes, rotation=rotated, result=result)


def prepare(root, folder):
    data = published(root, folder)
    records = list(csv.DictReader(checked((folder / 'decisions.csv').read_bytes(),
                                          LEDGER).decode().splitlines()))
    assert len(records) == 641 == len({(r['rec'], r['file'], r['m'], r['B']) for r in records})
    previous, blocks = None, {}
    for day in sorted(set(r['file'][:8] for r in records)):
        current = date.fromisoformat(day)
        if previous is None or (current - previous).days > 2:
            anchor = day
        blocks[day] = anchor
        previous = current
    rows = []
    for rec in sorted(data):
        selected = [r for r in records if r['rec'] == rec]
        needed = {r['file'] for r in selected}
        tracks = defaultdict(dict)
        for r in csv.DictReader(io.StringIO(gzip.decompress(data[rec]).decode())):
            if r['recording'] not in needed:
                continue
            items = tracks[r['recording'], int(r['whale'])]
            m = int(r['minute'])
            assert m not in items
            bearing = round(float(r['bearing']) * 10) if r['bearing'] else None
            items[m] = int(r['clicks']), bearing, round(1000 * float(r['interval'] or 0))
        for entry in selected:
            assert entry['block'] == blocks[entry['file'][:8]]
            rows.append(issue(entry, tracks))
    missing = Counter(r['result'] for r in rows if r['result'] not in ('0', '1'))
    assert missing == {'missing': 309, 'sparse': 11, 'tie': 17}
    ok = [r for r in rows if r['result'] in ('0', '1')]
    sizes = Counter(r['day'] for r in ok)
    days = Counter(blocks[d] for d in sizes)
    assert (len(rows), len(ok), len(sizes), len(days)) == (641, 304, 67, 46)
    for r in ok:
        r['y'] = int(r['result'])
        r['w'] = 1 / (46 * days[r['block']] * sizes[r['day']])
    assert abs(math.fsum(r['w'] for r in ok) - 1) < 1e-13
    return ok


def mean(rows, fun):
    return math.fsum(r['w'] * fun(r) for r in rows) / math.fsum(r['w'] for r in rows)


def replay(rows, verbose):
    expected = dict(motion=.233302, cue=.239530, rotated=.233217, reverse=.239282, own=.232913)
    if verbose:
        print('74 pinned files, 24 minute tables, 641 issues, 309 missing, 11 sparse, 17 tied')
        print('304 scored, 67 dates, 46 blocks. Two neighbours',
              sum(len(r['true']) == 2 for r in rows))
    for key, reported in expected.items():
        loss = mean(rows, lambda r: (r['pred'][key] - r['y']) ** 2)
        assert round(loss, 6) == reported, (key, loss)
        if verbose:
            print(key, '%.9f' % loss)


def fit(points, cap):
    """Pool adjacent violating weighted means, with one atom per exact ratio."""
    tied = defaultdict(list)
    for strength, target, weight in points:
        tied[strength].append((target, weight))
    levels = sorted(tied)
    pools = []
    for i, x in enumerate(levels):
        mass = math.fsum(w for _, w in tied[x])
        total = math.fsum(t * w for t, w in tied[x])
        lo = i
        while pools and pools[-1][3] / pools[-1][2] > total / mass:
            lo, _, w, s = pools.pop()
            mass += w
            total += s
        pools.append((lo, i + 1, mass, total))
    return {x: min(cap, max(0., total / mass))
            for start, end, mass, total in pools for x in levels[start:end]}


def group_points(rows, key='true', reverse=1, split=False):
    points = defaultdict(list)
    for r in rows:
        if len(r[key]) != 1:
            continue
        side, speed, ratio = r[key][0]
        if speed:
            target = reverse * side * speed * (r['y'] - r['p'])
            points[(speed, side if split else 0)].append((ratio, target, r['w']))
    return points


def upper(rows, cap=.10, reverse=1, split=False):
    points = group_points(rows, reverse=reverse, split=split)
    denom = math.fsum(r['w'] for r in rows)
    totals = {-1: 0., 1: 0.}
    for (speed, _), group in points.items():
        f = fit(group, cap)
        totals[speed] += math.fsum(w * f[x] * (2 * t - f[x]) for x, t, w in group)
    # Relax all restrictions except the cap on double-neighbour issues.
    two = math.fsum(r['w'] * (v*v - max(0., v-cap)**2)
                    for r in rows if len(r['true']) == 2
                    for v in [abs(r['y'] - r['p'])])
    parts = (totals[1] / denom, totals[-1] / denom, two / denom)
    return math.fsum(parts), parts


CONFIGS = {'primary': (.10, 1, False), 'cap20': (.20, 1, False),
           'reverse': (.10, -1, False), 'split-side': (.10, 1, True)}


def bound_report(rows):
    print('single counts by sign (1 faster):', sorted(Counter(
          r['true'][0][1] for r in rows if len(r['true']) == 1).items()))
    print('double-neighbour case weight %.9f' % mean(rows, lambda r: len(r['true']) == 2))
    print('rule, ceiling, faster, slower, doubles, refitted block deletion min/max, above gate count')
    for name, spec in CONFIGS.items():
        total, parts = upper(rows, *spec)
        omit = [upper([r for r in rows if r['block'] != b], *spec)[0]
                for b in sorted(set(r['block'] for r in rows))]
        print(name, *('%.9f' % x for x in (total, *parts, min(omit), max(omit))),
              sum(v >= .010 for v in omit))


def train(rows, key):
    model = {}
    for (speed, _), group in group_points(rows, key).items():
        curve = fit(group, .10)
        model[speed] = sorted(curve), curve
    return model


def adjust(arms, model):
    amounts = []
    for side, speed, ratio in arms:
        if speed in model:
            values, curve = model[speed]
            j = bisect_right(values, ratio)
            amount = curve[values[j - 1]] if j else 0.
        else:
            amount = 0.
        amounts.append(amount * side * speed)
    return fmean(amounts)


def folds(rows, key):
    for held in sorted(set(r[key] for r in rows)):
        test = [r for r in rows if r[key] == held]
        blocked = set(r['block'] for r in test)
        # The site challenge also purges any time blocks shared with the test site.
        trainset = [r for r in rows if r[key] != held and r['block'] not in blocked]
        assert trainset and not blocked.intersection(r['block'] for r in trainset)
        assert not set(r['day'] for r in test).intersection(r['day'] for r in trainset)
        yield held, trainset, test


def predict(rows, key):
    out = []
    for held, trainset, test in folds(rows, key):
        real = train(trainset, 'true')
        rotated = train(trainset, 'rotation')
        for r in test:
            b = r['p']
            out.append(dict(r, fixed=r['pred']['cue'], reassigned=r['pred']['rotated'],
                            trained=b + adjust(r['true'], real),
                            control=b + adjust(r['rotation'], rotated)))
    assert len(out) == len(rows)
    return out


def scores(label, rows):
    loss = [mean(rows, lambda r: (r['y'] - r[key]) ** 2)
            for key in ('p', 'fixed', 'reassigned', 'trained', 'control')]
    print(label, len(rows), *('%.9f' % x for x in loss + [loss[0]-loss[3], loss[4]-loss[3]]))


def transfer(rows):
    print('test n | p fixed fixed_rot fit fit_rot | p-fit fit_rot-fit')
    by_block = predict(rows, 'block')
    scores('blocks', by_block)
    for key in sorted(set(r['net'] for r in rows)):
        scores(key, [r for r in by_block if r['net'] == key])
    by_site = predict(rows, 'site')
    scores('sites', by_site)
    for key in sorted(set(r['site'] for r in rows)):
        scores(key, [r for r in by_site if r['site'] == key])


def verify(rows):
    check = runpy.run_path(str(Path(__file__).with_name('pace_verify.py')))['verify']
    for name, (cap, reverse, split) in CONFIGS.items():
        groups = group_points(rows, reverse=reverse, split=split)
        count, n, error, toys = check(fit, list(groups.values()), cap)
        assert n == 297
        print(name, 'groups, points, toys, max discrepancy', count, n, toys, '%.2g' % error)
        curves = {k: fit(g, cap) for k, g in groups.items()}
        gains = []
        # Reconstruct the Brier difference in the original coordinates.
        for r in rows:
            p, y = r['p'], r['y']
            if len(r['true']) == 2:
                after = min((y - u)**2 for u in (p - cap, p, p + cap))
            else:
                side, speed, ratio = r['true'][0]
                value = curves[speed, side if split else 0][ratio] if speed else 0.
                towards = (side > 0) == (speed > 0)
                q = p + (value if towards else -value) * reverse
                assert -.00000001 <= q <= 1.00000001
                after = (y - q)**2
            gains.append((r['block'], r['day'], (p-y)**2 - after))
        # Re-average by explicit groups, without using the fitting weights here.
        a = defaultdict(list)
        b = defaultdict(list)
        for block, day, g in gains:
            a[block, day].append(g)
        for (block, day), values in a.items():
            b[block].append(fmean(values))
        direct = fmean(fmean(v) for v in b.values())
        assert abs(direct - upper(rows, cap, reverse, split)[0]) < 1e-12
    # Side and tempo sign, ties, insufficient training range, exact and weaker strengths.
    for side in (-1, 1):
        for old, new, speed in [(110, 100, 1), (100, 110, -1), (110, 110, 0)]:
            r = pace(old, new)
            assert r == (speed, Fraction(11, 10) if speed else Fraction(1))
            model = {s: ([Fraction(11, 10)], {Fraction(11, 10): .08}) for s in (-1, 1)}
            assert adjust([(side, *r)], model) == side * speed * .08
            assert adjust([(side, *pace(101, 100))], model) == 0.
    # The full held-out fold cannot affect the fitted maps, even if its labels are flipped.
    for key in ('block', 'site'):
        tests = 0
        for held, trainset, test in folds(rows, key):
            blinded = [dict(r, y=1-r['y']) if r[key] == held else r for r in rows]
            blocks = {r['block'] for r in blinded if r[key] == held}
            other = [r for r in blinded if r['block'] not in blocks]
            assert len(other) == len(trainset)
            for name in ('true', 'rotation'):
                assert train(trainset, name) == train(other, name)
            tests += len(test)
        assert tests == len(rows)
        print(key, 'held out exactly once and label isolation checked', tests)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    stage, root, folder = sys.argv[1:]
    rows = prepare(Path(root), Path(folder))
    replay(rows, stage == '1')
    if stage == '2':
        bound_report(rows)
    elif stage == '3':
        transfer(rows)
    elif stage == '4':
        verify(rows)
    elif stage != '1':
        raise ValueError(stage)
