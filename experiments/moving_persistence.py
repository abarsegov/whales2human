"""MD-02. Changes relative to continuing B's last minute twice."""
from collections import defaultdict, namedtuple
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moving_depth as md

Row = namedtuple('Row', 'r side sure recent cell values')
LABELS = ('old', 'oldP', 'oldDiff', 'symmetric', 'symP', 'symDiff', 'firstDiff', 'lastDiff')


def calculate(tracks, cases):
    rows = []
    for r, v in md.outcomes(tracks, cases, 0):
        a, b, i = tracks[r.a], tracks[r.b], r.i
        p, q = [md.aligned(a, b.t[i+k]) for k in (0, 2)]
        old = a.z[r.j]
        prev, start, finish = b.z[[i-1, i, i+2]]
        step = start - prev
        proj = start + 2*step
        assert np.sign(old-start)*step >= 10
        side = int(np.sign((p[0] - start)*step))
        sure = all((level - start)*step < 0 for level in p[1:])
        assert not sure or side == -1
        mechanical = md.decompose(start, proj, prev, old, p, q)
        assert abs(mechanical[6]) < 1e-9
        diff = v - mechanical
        for k, level in [(5,old), (3,p[0]), (4,q[0])]:
            assert abs(diff[k] - (abs(proj-level) - abs(finish-level))) < 1e-9
        assert abs(diff[4] - v[6]) < 1e-9 and abs(diff[1] - np.mean(diff[3:5])) < 1e-9
        recent = int(b.marks[i-3:i].max() > 0)
        cell = (r.b, int(np.sign(step)), recent, 2*abs(step) >= abs(old-start))
        values = np.array([v[5],mechanical[5],diff[5],v[1],mechanical[1],
                           diff[1],diff[3],diff[4]])
        rows.append(Row(r, side, sure, recent, cell, values))
    return rows


def counts(rows):
    return [sum(y.r.mark == x for y in rows) for x in [0, 1]]


def split(rows):
    return [y for y in rows if y.r.mark], [y for y in rows if not y.r.mark]


def delta(rows):
    marked, unmarked = split(rows)
    return (np.mean([r.values for r in marked], axis=0) -
            np.mean([r.values for r in unmarked], axis=0))


def describe(name, rows, detail=False):
    print(name, 'n', counts(rows), 'pooled', md.fmt(delta(rows)))
    vals = []
    for names in md.PAIRS:
        pair = names[0][:3]
        part = [y for y in rows if y.r.pair == pair]
        if not min(counts(part)):
            print(pair, counts(part), 'no contrast')
            continue
        v = delta(part)
        vals.append(v)
        if detail:
            print(pair, counts(part), md.fmt(v))
    if vals:
        print(name, 'equal pairs', len(vals), md.fmt(np.mean(vals, axis=0)))
    return np.array(vals)


def reversal(label, rows):
    print(label, 'N / away / ties / both flanks away, each [unmarked, marked]')
    for g in ['all', *(p[0][:3] for p in md.PAIRS)]:
        v = [y for y in rows if g == 'all' or y.r.pair == g]
        print(g, counts(v), counts([y for y in v if y.side == -1]),
              counts([y for y in v if y.side == 0]), counts([y for y in v if y.sure]))


def overlap(rows):
    means = []
    total = 0
    for names in md.PAIRS:
        pair = names[0][:3]
        cells = defaultdict(list)
        for y in rows:
            if y.r.pair == pair:
                cells[y.cell].append(y)
        kept = [c for c in cells.values() if min(counts(c))]
        if not kept:
            print(pair, 'no shared cell of', len(cells))
            continue
        w = [min(counts(c)) for c in kept]
        shared = np.average([delta(c) for c in kept], weights=w, axis=0)
        print(pair, 'shared', len(kept), 'of', len(cells), 'represented',
              counts([y for c in kept for y in c]), 'weight', sum(w), md.fmt(shared))
        means.append(shared)
        total += int(sum(w) >= 5)
    print('overlap pairs with weight >=5', total, 'enough', total >= 3)
    if means:
        print('overlap equal pairs', len(means), md.fmt(np.mean(means, axis=0)))


def main(path):
    if not __debug__:
        raise ValueError('assertions required')
    tracks = md.read(path)
    cases = md.collect(tracks)
    rows = calculate(tracks, cases)
    assert counts(rows) == [131,108]
    reversal('nominal', rows)
    print('marked minus unmarked m, P is linear continuation, Diff = observed minus P')
    print(*LABELS)
    ds = describe('primary', rows, True)
    assert len(ds) == 4
    avg = ds.mean(axis=0)
    omitted = (ds.sum(axis=0) - ds)/3
    print('omit sparse 244/245', md.fmt(omitted[1]))
    print('persistence reproduced sign switch with and without 244/245',
          all(x[1] > 0 and x[4] < 0 for x in [avg, omitted[1]]))
    print('drop pair symDiff', md.fmt(omitted[:,5]), 'consistent negative',
          bool(sum(ds[:,5] < 0) >= 3 and max(omitted[:,5]) < 0))
    describe('heading toward', [y for y in rows if y.side == 1], True)
    for x in [0, 1]:
        describe('B recent ' + str(x), [y for y in rows if y.recent == x], True)
    overlap(rows)
    spaced = calculate(tracks, md.collect(tracks, spaced=True))
    reversal('spaced', spaced)
    describe('spaced', spaced, True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
