"""How early can S429C distinguish the clocks in T-3385? See clock-before-call-plan.md."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from math import floor
from pathlib import Path
import runpy
from statistics import median
import subprocess
import sys
import tempfile

import numpy as np
from scipy.io import loadmat

CLOCK = '040a3c047a858c3852bb7d16f4c18787f28b107a:experiments/common-tag-clock/calibration.py'
STAY = '406502d642130c399aff3b8b6e79c73873e6209f:experiments/stay-clock-support/check.py'
LINES = (2061, 2067, 2100, 2152, 2227, 2398, 2472)
SECOND = 1000 * 10**20
SIZE = 30 * SECOND
REF = 1450
CENTRE = set(range(1448, 1453))
PHOTO = CENTRE | set(range(1289, 1313)) | set(range(1588, 1612))
SPAN = set(range(1289, 1612))
assert len(PHOTO) == 53 and len(SPAN) == 323


def program(repo, rev):
    data = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob', rev])
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'parent.py'
        path.write_bytes(data)
        return runpy.run_path(str(path))


def read(repo, s01, clicks, verbose):
    old, cal = program(repo, STAY), program(repo, CLOCK)
    log = StringIO()
    with redirect_stdout(log):
        old['main'](s01)
    lines = log.getvalue().splitlines()
    prior = [int(line.split()[6]) for line in lines[1:13]]
    assert prior == [10, 0, 2, 28, 61, 116, 33, 86, 0, 26, 60, 52], prior
    assert 'all 12 12 10 9 9 8' in lines
    rows = {}
    with s01.open(encoding='utf-8-sig', newline='') as fh:
        for i, row in enumerate(csv.DictReader(fh), 2):
            if i in LINES:
                side = int(i >= 2398)
                assert row['REC'][2:6] == ('090a', '090b')[side]
                assert int(row['nClicks']) >= 5
                t = F(row['TsTo'])
                rows[i] = side, t, t + sum(F(row[f'ICI{j}']) for j in range(1, 5))
    assert tuple(rows) == LINES
    streams = cal['streams'](clicks)
    assert cal['S'] * 1000 == SECOND and list(map(len, streams)) == [27885, 25287]
    if verbose:
        votes, common = cal['select'](streams, cal['ORIGIN'])
        count = sum(v[2] for v in votes)
        decoys = [len(cal['select'](streams, cal['ORIGIN'] + 1000 * shift)[0])
                  for shift in cal['SHIFTS']]
        fit = cal['estimate'](votes)
        ppm = float((fit[1] - 1) * 10**6)
        assert (common, len(votes), count, decoys) == (443, 11, 434, [0]*6)
        assert abs(ppm + 5.790517) < 1e-6
        print('prior S01 links', *prior)
        print('full detections', *map(len, streams), 'blocks votes edges', common, len(votes), count)
        print('full displaced votes', *decoys, 'apparent ppm', f'{ppm:.9f}')
    return rows, streams, cal


def possible(left, right, origin):
    # At every refinement, number of raw edges >= degree-one edges.
    # If no k could have enough raw pairs even ignoring endpoint conflicts, skip.
    needed = max(12, (max(len(left), len(right)) + 1) // 2)
    if min(len(left), len(right)) < needed:
        return False
    scale = SECOND // 1000
    limit = 503 * scale
    changes = defaultdict(int)
    for a in left:
        t = a - origin
        for b in right[bisect_left(right, t - limit):bisect_right(right, t + limit)]:
            delta = t - b
            lo = max(-500, -(-delta // scale) - 3)
            hi = min(500, delta // scale + 3)
            changes[lo] += 1
            changes[hi + 1] -= 1
    edges = 0
    for k in sorted(changes):
        edges += changes[k]
        if edges >= needed:
            return True
    return False


def scan(cal, streams, candidates):
    a, b = streams
    left = defaultdict(list)
    for t in a:
        left[t // SIZE].append(t)
    out = {}
    for offset in sorted(candidates):
        origin = offset * SECOND
        by_block = {}
        for block, x in left.items():
            if len(x) < 12:
                continue
            start = block * SIZE - origin
            y = b[bisect_left(b, start):bisect_left(b, start + SIZE)]
            if not possible(x, y, origin):
                continue
            pairs, choice = cal['best'](x, y, offset * 1000)
            n = len(pairs)
            if n >= 12 and 2 * n >= max(len(x), len(y)):
                center = median(F(v, cal['S']) for _, v in pairs)
                diff = median(F(u-v, cal['S']) for u, v in pairs)
                by_block[block] = (choice-offset*1000, n, center, diff)
        out[offset] = by_block
    return out


def cuts(row):
    side, t, _ = row
    a, b = (t + F(2577, 2), t) if side else (t, t - F(3223, 2))
    return (a-1) * SECOND, (b-1) * SECOND


def prefix(row, votes):
    ca, cb = cuts(row)
    # No block-level decision depends on another block. Mask the voting blocks
    # by both end times before counting or estimating any apparent rate.
    return {off: {i: rec for i, rec in v.items()
                  if (i+1)*SIZE <= ca and (i+1)*SIZE - off*SECOND <= cb}
            for off, v in votes.items()}


def runs(blocks):
    groups = []
    for k in sorted(blocks):
        if not groups or k > groups[-1][-1] + 1:
            groups.append([])
        groups[-1].append(k)
    return groups


def ranking(panel, omit=()):
    scores = {off: len(set(v).difference(omit)) for off, v in panel.items()}
    peak = max(scores.values())
    ties = sum(x == peak for x in scores.values())
    rival = max(n for off, n in scores.items() if off != REF)
    good = scores[REF] >= 5 and scores[REF] > rival
    return peak, ties, scores[REF], rival, good


def report(rows, votes):
    assert set(votes) == PHOTO
    print('line peak ties votes-1450 strongest-rival common outer groups family-lead five-vote-lead')
    for i, row in rows.items():
        p = prefix(row, votes)
        mid = max(len(p[k]) for k in CENTRE)
        remote = max(len(p[k]) for k in PHOTO - CENTRE)
        top, ties, ref, other, ok = ranking(p)
        print(i, top, ties, ref, other, mid, remote, len(runs(p[REF])), mid > remote, ok)


def challenge(rows, streams, cal, votes):
    alt = runpy.run_path(str(Path(__file__).with_name('bc_votes.py')))
    alt['selftest']()
    assert set(votes) == SPAN
    for off in sorted(PHOTO):
        independently = alt['votes'](streams, off, cal['S'])
        assert independently == {i: v[:2] for i, v in votes[off].items()}
    print('independent sweep matched all 53 photo centres')
    supported = []
    print('line peak ties votes-1450 rival group-deletions-passing/total long-pairs ppm rate-ok support')
    for i, row in rows.items():
        p = prefix(row, votes)
        chosen = p[REF]
        peak, ties, ref, rival, lead = ranking(p)
        groups = runs(chosen)
        passes = sum(ranking(p, g)[-1] for g in groups)
        # Direct parent replay on the prefix only, respecting complete blocks.
        ca, cb = cuts(row)
        boundary = min(ca, cb + REF*SECOND) // SIZE * SIZE
        clipped = [v[:bisect_left(v, boundary-j*REF*SECOND)] for j, v in enumerate(streams)]
        assert all(all(t < end for t in stream) for stream, end in zip(clipped, (ca, cb), strict=True))
        clipped_votes, _ = cal['select'](clipped, REF*1000)
        expected = [(chosen[k][2], chosen[k][3], chosen[k][1]) for k in sorted(chosen)]
        assert clipped_votes == expected
        fit = cal['estimate'](clipped_votes)
        rate_ok, pairs, ppm = False, 0, 'NA'
        if fit is not None:
            alpha, q, pairs = fit
            rate = (q - 1) * 10**6
            ppm = f'{float(rate):+.7f}'
            side, t, _ = row
            xb = t * 1000 if side else (t * 1000 - alpha) / q
            projected = (alpha + (q - 1) * xb) / 1000
            rate_ok = abs(rate) <= 50 and round(projected) == REF
        ok = lead and passes == len(groups) and rate_ok
        if ok:
            supported.append(i)
        print(i, peak, ties, ref, rival, f'{passes}/{len(groups)}', pairs, ppm, rate_ok, ok)
    return supported


PRESSURE = ('3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
            '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')


def depth_data(pressure, j):
    f = pressure / ('sw15_090' + 'ab'[j] + 'prh10.mat')
    assert sha256(f.read_bytes()).hexdigest() == PRESSURE[j]
    m = loadmat(f, squeeze_me=True, variable_names=('p', 'fs'))
    assert m['fs'] == 10
    raw = np.asarray(m['p'], dtype=float)
    raw[0] = raw[1]
    depth = np.full(len(raw), np.nan)
    depth[4:] = np.median(np.lib.stride_tricks.sliding_window_view(raw, 5), axis=1)
    end = min(len(depth), 324550) if j == 1 else len(depth)
    if depth[-1] <= 10:
        end = min(end, np.flatnonzero(~(depth <= 10))[-1] + 1)
    return depth[:end]


def score(traces, row, off):
    side, t, u = row
    d = traces[1 - side]
    delta = off if side else -off
    m, n = floor((t + delta)*10), floor((u + delta)*10)
    if m < 64 or n + 12050 > len(d):
        return None
    assert np.isfinite(d[m-60:n+12050]).all()
    if d[n] <= 10:
        return None
    speed = bool(d[m-10] - d[m-60] >= 4.5)
    state = speed or bool(d[m-10] > 50)
    shallow = d[n:n+12049] <= 10
    edges = np.diff(np.r_[False, shallow, False].astype(int))
    stay = bool(max(np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1), default=0) < 50)
    # The first 12,000 possible visit starts each use 50 consecutive ticks.
    assert stay == (np.convolve(shallow.astype(int), np.ones(50, int), 'valid').max() < 50)
    return (u-t < F(1, 2), speed, state, stay)


def movement(pressure, rows, supported):
    # The BC-03 check admits no openings for the subsecond extension.
    assert not supported, 'support changed, stop before interpreting'
    traces = [depth_data(pressure, j) for j in (0, 1)]
    expected = [(range(1289, 1313), (2061, 2067, 2100, 2227), [4, 3, 4]),
                (range(1448, 1453), LINES, [7, 6, 7]),
                (range(1588, 1612), (2061, 2398, 2472), [3, 3, 3])]
    print('centres scenarios kept sound speed state; public S01 lines retained')
    for offsets, ids, known in expected:
        for off in offsets:
            scores = {i: score(traces, row, off) for i, row in rows.items()}
            kept = tuple(i for i, v in scores.items() if v is not None)
            hits = [sum(scores[i][j] == scores[i][-1] for i in kept) for j in range(3)]
            assert (kept, hits) == (ids, known), (off, kept, hits)
        print(offsets[0], offsets[-1], len(offsets), len(ids), *known, *ids)
    print('strong prior support 0; no subsecond movement verdict')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    repo, s01, clicks, pressure = map(Path, sys.argv[1:])
    print('BC-01', flush=True)
    rows, streams, cal = read(repo, s01, clicks, True)
    print('\nBC-02', flush=True)
    votes = scan(cal, streams, PHOTO)
    report(rows, votes)
    print('\nBC-03', flush=True)
    votes.update(scan(cal, streams, SPAN - PHOTO))
    supported = challenge(rows, streams, cal, votes)
    print('\nBC-04', flush=True)
    movement(pressure, rows, supported)
