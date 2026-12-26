"""Independently verify the compact S27 archive and its four CSV reports.

Run from any directory without -O. Files live beside this script.
This checks retained summaries. Source rendering, model and prior manifests require separate checks.
"""
from pathlib import Path
import csv
import re
import numpy as np

ROOT = Path(__file__).resolve().parent
VIEWS = ('A', 'B', 'E')
CASES = ('binary', 'p1', 'p3', 'p7', 'p11', 'p15', 'p19', 'noise')
ARMS = ('H', 'HR', 'D', 'P')
HASH = re.compile(r'^[0-9a-f]{64}$')
if not __debug__:
    raise RuntimeError('Assertions required. Run without -O.')

def names(a, expected):
    assert a.ndim == 1 and tuple(map(str, a.tolist())) == expected

def hashes(a, label):
    assert a.shape == (24, 3, 8), (label, a.shape)
    assert a.dtype.kind in 'US', (label, a.dtype)
    assert all(HASH.fullmatch(str(x)) for x in a.flat), label

def verify_csv(filename, header, rows):
    with (ROOT / filename).open(newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        assert next(reader) == header, filename
        actual = list(reader)
    assert len(actual) == len(rows), (filename, len(actual), len(rows))
    # Keys permit arbitrary row ordering but do not allow duplicates or omissions.
    nkeys = 2 if filename in ('s27-collisions.csv', 's27-summary.csv') else (1 if filename == 's27-bounds.csv' else 3)
    expected = {tuple(map(str, row[:nkeys])): row for row in rows}
    assert len(expected) == len(rows)
    seen = set()
    for row in actual:
        assert len(row) == len(header), (filename, row)
        key = tuple(row[:nkeys])
        assert key in expected and key not in seen, (filename, key)
        seen.add(key)
        for got, want in zip(row[nkeys:], expected[key][nkeys:]):
            if isinstance(want, (int, np.integer)):
                assert re.fullmatch(r'-?\d+', got) and int(got) == want, (filename, key, got, want)
            else:
                val = float(got)
                assert np.isfinite(val) and abs(val - float(want)) <= 1e-12, (filename, key, got, want)
    assert seen == set(expected)

with np.load(ROOT / 's27-data.npz', allow_pickle=False) as archive:
    a = {k: archive[k] for k in archive.files}
names(a['views'], VIEWS)
names(a['cases'], CASES)
names(a['arms'], ARMS)
codes, tracks, relative = a['codes'], a['tracks'], a['relative']
assert codes.shape == (24, 3, 8, 14, 575) and codes.dtype.kind in 'iu'
assert np.all((codes >= 0) & (codes <= 1023))
assert tracks.shape == (24, 3, 8, 4, 40) and tracks.dtype == np.float64
assert np.isfinite(tracks).all()
assert relative.shape == (24, 3, 8) and np.isfinite(relative).all() and np.all(relative >= 0)
assert np.all(relative[:, :, 0] == 0)
for key in ('input', 'raw32', 'H', 'D', 'interior'):
    hashes(a[key], key)
for key in ('input', 'raw32'):
    assert np.unique(a[key]).size == 576, key
assert np.array_equal(a['interior'][:, 0, :], a['interior'][:, 2, :])

y = tracks - tracks.mean(axis=-1, keepdims=True)
rms = np.sqrt(np.mean(y * y, axis=-1))
assert np.isfinite(rms).all()
s = np.zeros_like(rms)
np.divide(np.mean(np.abs(y), axis=-1), rms, out=s, where=rms > 1e-12)
assert np.isfinite(s).all()
collisions, bounds, ranks, summaries = [], [], [], []
for ci, case in enumerate(CASES[1:], 1):
    diffs = codes[:, :, ci] != codes[:, :, 0]
    n4 = np.count_nonzero(diffs[:, :, :4], axis=(-2, -1))
    n14 = np.count_nonzero(diffs, axis=(-2, -1))
    eq4, eq14 = n4 == 0, n14 == 0
    assert np.all(~eq14 | eq4)
    for key in ('H', 'D'):
        assert np.all(~eq4 | (a[key][:, :, ci] == a[key][:, :, 0])), (case, key)
    assert np.all(~eq4[..., None, None] | (tracks[:, :, ci, :3] == tracks[:, :, 0, :3])), case
    for vi, view in enumerate(VIEWS):
        collisions.append((case, view, int(eq4[:, vi].sum()), int(eq14[:, vi].sum()),
                           int((eq4[:, vi] & ~eq14[:, vi]).sum()),
                           float(np.median(n4[:, vi])), float(np.median(n14[:, vi])),
                           float(np.median(relative[:, vi, ci]))))
    any4, all4 = int(eq4.any(axis=1).sum()), int(eq4.all(axis=1).sum())
    any14, all14 = int(eq14.any(axis=1).sum()), int(eq14.all(axis=1).sum())
    bounds.append((case, any4, all4, any14, all14, 24-any4, 24-all4))
    for ai, arm in enumerate(ARMS):
        binary, other = s[:, :, 0, ai], s[:, :, ci, ai]
        win, loss = binary > other + 1e-10, other > binary + 1e-10
        tie = ~(win | loss)
        for vi, view in enumerate(VIEWS):
            ranks.append((arm, case, view, float(np.median(binary[:, vi])), float(np.median(other[:, vi])),
                          int((binary[:, vi] >= .97).sum()), int((other[:, vi] >= .97).sum()),
                          int(win[:, vi].sum()), int(loss[:, vi].sum()), int(tie[:, vi].sum())))
        if case != 'noise':
            bc, oc = binary >= .97, other >= .97
            ba, reject = bc.all(axis=1), (~oc).all(axis=1)
            wins, losses = int(win.all(axis=1).sum()), int(loss.all(axis=1).sum())
            paired = int((ba & reject).sum())
            noise = s[:, :, 7, ai] >= .97
            worst_noise = int(noise.sum(axis=0).max())
            worst_other = int(oc.sum(axis=0).max())
            sensitivity = int(wins >= 20)
            screen = int(ba.sum() >= 20 and worst_noise <= 3 and worst_other <= 3 and paired >= 20)
            summaries.append((arm, case, int(ba.sum()), int(reject.sum()), wins, losses, paired,
                              worst_noise, worst_other, sensitivity, screen))
verify_csv('s27-collisions.csv', 'case view equal4 equal14 tail_only median4 median14 median_relative'.split(), collisions)
verify_csv('s27-bounds.csv', 'case any4 all4 any14 all14 single_max fusion_max'.split(), bounds)
verify_csv('s27-ranks.csv', 'arm case view median_binary median_other binary_calls other_calls wins losses ties'.split(), ranks)
verify_csv('s27-summary.csv', 'arm case binary_all reject_all wins_all losses_all paired worst_noise worst_other sensitivity screen'.split(), summaries)
print('PASS compact archive invariants and all CSV rows. Source, model and prior manifests checked separately.')
