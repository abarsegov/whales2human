"""DP-01 to DP-04. Reproduce #3469's corrected clock, then add a nonwearer cue.
Run with python -I as documented in pause-companion.md. Prints only aggregates.
"""
import csv
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
stage = int(sys.argv[1])
assert stage in range(1, 5)
src, s19, clall, manifest, *roots = map(Path, sys.argv[2:])
parent = src / 'experiments' / 'caller-pause-resume'


def check(path, digest):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == digest, path.name


check(parent / 'score.py', 'dc4753b63008f3cc14f942284dce46c3220546309d90f224ca331195adf5a74f')
check(parent / 'second_review_fixes.py', 'e2cc322d218ad121f449a9ff9bc9177e170f74cce5a936e5d7fd782f65541fb2')
check(src / 'tools' / 's06.py', '2737ccf887ca7988ea297f1a6b48e485a00d0368657151fd19e0b559d72805a9')
check(s19, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
check(clall, '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
check(manifest, '3bf36002d487e7430a9bde3a47778656185f793c4be49ffa91f29e1d9d981072')
pins = json.loads(manifest.read_text())
assert len(pins) == 22
paths = []
for name, digest in pins.items():
    f = next(root / name for root in roots if (root / name).is_file())
    check(f, digest)
    paths.append(str(f.resolve()))

sys.path.insert(0, str(parent.resolve()))
import score as p
import second_review_fixes as correction

# Let the pinned loader see just the 22 named tracks, even across folders.
sys.path.insert(0, str((src / 'tools').resolve()))
import s06 as _s06
with patch.object(p.glob, 'glob', return_value=paths):
    D = p.depths('.', str(src))
R = p.rows(s19)
tags = sorted(set(D) & set(R))
assert len(tags) == 22 and {t[:8] for t in tags} == p.DEV | p.LATER
K = p.clicks(clall, tags)
D, K = correction.sensor_clock(D, K)
result = p.run(D, R, K, tags)
later = result['lat']
parent_totals = (len(later['y']), int(later['o'].sum()),
                 int(later['o'] @ later['y']), round(float(result['g'].sum()), 2))
assert parent_totals == (1578, 47, 4, -5.34), 'parent mismatch'
print('DP-01 corrected #3469: tracks, dates, later rows, own rows, restarts, gain (nats)')
print(len(tags), len(p.DEV | p.LATER), *parent_totals)
if stage == 1:
    sys.exit()

per = result['per']


def sample(group):
    use = [(t, per[t]) for t in tags if t in group]
    a = p.assemble(use)
    a['date'] = np.array([tag[:8] for tag in a['tag']])
    a['h'] = a['X'][:, 6].astype(bool)
    a['middle'] = ((np.expm1(a['X'][:, 4]) >= 19.5) &
                   (a['X'][:, 0] * 100 + 1e-9 >= .8 * np.exp(a['X'][:, 5])))
    keys = [(tag, last) for tag, rs in use for t, last, *_ in rs]
    assert len(keys) == len(a['y'])
    # Exact last-detection times, never rounded to make a grouping identifier.
    index = {}
    a['pause'] = np.array([index.setdefault(k, len(index)) for k in keys])
    return a


def first(a, middle=False):
    ix = np.flatnonzero(a['h'] & (a['middle'] if middle else True))
    return ix[np.unique(a['pause'][ix], return_index=True)[1]]


def five(tag, t):
    k = regular[tag]
    gaps = np.diff(k[k.searchsorted(t, 'right'):k.searchsorted(t + 30, 'right')])
    streak = 0
    for g in gaps:
        streak = streak + 1 if .3 <= g <= 2 else 0
        if streak >= 4:
            return 1
    return 0


def support(name, a):
    h = a['h']
    print(name, 'rows, pauses, H rows, H rows positive', len(h), len(set(a['pause'])),
          h.sum(), int(a['y'][h].sum()))
    counts = []
    for mid in (False, True):
        ix = first(a, mid)
        n, yes = len(ix), int(a['y'][ix].sum())
        dates = len(set(a['date'][ix]))
        train = sum(five(a['tag'][i], a['t'][i]) for i in ix)
        print('  first' + (' in middle' if mid else ''), 'n, dates, positive, five, own',
              n, dates, yes, train, int(a['o'][ix].sum()))
        counts.append((n, yes, train, dates))
    (n, y, z, dates), (m, v, w, _) = counts
    return (n, y, m, v, z, w), n >= 20 and dates >= 3 and min(y, n - y) >= 5


regular = {t: correction.regular(R[t], K[t][:, 0]) for t in tags}
dev = {t for t in tags if t[:8] in p.DEV}
lat = set(tags) - dev
train, test = sample(dev), sample(lat)
print('DP-02 distinct support')
support('development', train)
counts, gate = support('later', test)
print('support gate', gate)
if stage == 2:
    sys.exit()

def score(a, b):
    def design(q):
        return np.c_[q['X'][:, :6], q['o']]
    X = design(a)
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd == 0] = 1
    X, Z = (X - mu) / sd, (design(b) - mu) / sd
    wr = p.fit(X, a['y'])
    wf = p.fit(np.c_[X, a['h']], a['y'])
    g = p.loglik(wf, np.c_[Z, b['h']], b['y']) - p.loglik(wr, Z, b['y'])
    return g, wf[-1]


def equal(b, g, keep=None):
    if keep is None:
        keep = np.ones(len(g), bool)
    k = b['pause'][keep]
    n = np.bincount(k)
    return (np.bincount(k, weights=g[keep])[n > 0] / n[n > 0]).mean()


def show(label, a, b):
    g, coef = score(a, b)
    gain = equal(b, g)
    print(label, 'rows dev/later, later pauses, coef H, total, per pause',
          len(a['h']), len(g), len(set(b['pause'])), f'{coef:.6f}', f'{g.sum():+.6f}', f'{gain:+.9f}')
    return g, gain


print('DP-03 natural log gains' + ('' if gate else ' (diagnostic only)'))
g, gain = show('primary', train, test)
ix = first(test)
for name, use in [('first H', ix), ('first H without own', ix[test['o'][ix] == 0])]:
    print(name, 'count, mean', len(use), f'{g[use].mean():+.9f}' if len(use) else 'unavailable')
print('total H, no H', *(f'{g[mask].sum():+.6f}' for mask in (test['h'], ~test['h'])))
dates = sorted(set(test['date'][ix]))
bydate = [equal(test, g, test['date'] == d) for d in dates]
omit = [equal(test, g, test['date'] != d) for d in dates]
print('exposed dates, positive', len(dates), sum(x > 0 for x in bydate))
if omit:
    print('omit exposed date, range', f'{min(omit):+.9f}', f'{max(omit):+.9f}')
assert 'sw15_061b' in dev
_, without = show('without 061b', sample(dev - {'sw15_061b'}), test)

ids = {t: set() for t in tags}
with s19.open(encoding='utf-8') as f:
    for r in csv.DictReader(f):
        tag = 'sw' + r['Date'][-2:] + '_' + r['Tag'].removeprefix('sw')
        if tag in ids and r['Focal'] and float(r['Focal']) == 1:
            assert r['IDN']
            ids[tag].add(r['IDN'])
assert all(len(s) == 1 for s in ids.values())
newlat = {t for t in lat if t[:8] != 'sw15_091'}
held = set.union(*(ids[t] for t in newlat))
newdev = {t for t in dev if t[:8] != 'sw15_090' and ids[t].isdisjoint(held)}
print('strict dev/later tracks, includes 9999', len(newdev), len(newlat),
      any('9999' in ids[t] for t in newdev | newlat))
strict_train, strict_test = sample(newdev), sample(newlat)
print('strict H first exposures dev/later', len(first(strict_train)), len(first(strict_test)))
_, strict = show('strict', strict_train, strict_test)
win = (gate and gain >= .005 and sum(x > 0 for x in bydate) >= 3
       and min(omit) > 0 and without > 0 and strict > 0)
print('verdict', 'insufficient support' if not gate else 'passes' if win else 'misses')
if stage == 3:
    sys.exit()

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dp_verify import verify
verify(D, R, K, per, p.DEV, p.LATER, counts + (g.sum(), gain))
