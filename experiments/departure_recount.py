"""Independent five-date #1362 recount. No individual records are printed."""
import argparse
from bisect import bisect_left
from collections import Counter
from decimal import Decimal
from hashlib import file_digest
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

N = 1_000_000_000
CLICK_HASH = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
HASHES = {
'sw14_119a':'1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48',
'sw14_119b':'782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e',
'sw15_061b':'3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861',
'sw15_061c':'be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2',
'sw15_078a':'d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c',
'sw15_078b':'d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef',
'sw15_078c':'88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704',
'sw15_090a':'3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
'sw15_090b':'277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
'sw15_091a':'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
'sw15_091b':'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853'}
RELEASE = {'061b':26830, '078a':35600, '090b':32485, '119a':33470, '119b':31620}
GROUPS = [
 ('sw14_119', {'a':0, 'b':1870.17}),
 ('sw15_061', {'b':0, 'c':3833.84}),
 ('sw15_078', {'a':0, 'b':1224.22, 'c':2466.84}),
 ('sw15_078', {'c':2466.84, 'd':3053.39}),
 ('sw15_090', {'a':0, 'b':1449.72}),
 ('sw15_091', {'a':0, 'b':2011.47})]


def ns(x):
    return int(Decimal(str(x)) * N)


def verify(path, expected):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError('Input hash mismatch')


def input_data(path, dirs):
    verify(path, CLICK_HASH)
    tags = set(HASHES) | {'sw15_078d'}
    marks = {tag: {} for tag in tags}
    with path.open() as f:
        next(f)
        for line in f:
            _, time, tag, depth = line.split()
            tag = tag.strip('"')
            if tag in tags:
                marks[tag].setdefault(ns(time), float('nan') if depth == 'NA' else float(depth))
    traces = {}
    for tag, digest in HASHES.items():
        path = next((root / (tag + 'prh10.mat') for root in dirs
                     if (root / (tag + 'prh10.mat')).is_file()), None)
        if path is None:
            raise ValueError('Missing pressure file for ' + tag)
        verify(path, digest)
        m = loadmat(path, squeeze_me=True, variable_names=['fs', 'p'])
        if m['fs'] != 10 or m['p'].ndim != 1:
            raise ValueError('Unexpected pressure sampling')
        traces[tag] = np.asarray(m['p'], dtype=float)
    return marks, traces


def opportunities(marks):
    result = []
    for group_index, (day, offsets) in enumerate(GROUPS):
        for a, b in combinations(offsets, 2):
            lists = {}
            for letter in (a, b):
                tag = day + letter
                rows = sorted(marks[tag].items())
                if tag == 'sw15_078c':
                    rows = [(t, d) for t, d in rows if
                            (t <= ns(16316) if group_index == 2 else t >= ns(16376))]
                off = ns(offsets[letter])
                lists[tag] = [(t + off, d) for t, d in rows]
            if any(not x for x in lists.values()):
                raise ValueError('Empty click list')
            starts = []
            for tag, rows in lists.items():
                ts = [x[0] for x in rows]
                for i, (t, d) in enumerate(rows):
                    if (i == 0 or t - ts[i-1] > 300*N) and bisect_left(ts, t+60*N)-i >= 10:
                        starts.append((t, tag, d))
            starts.sort()
            used = set()
            first = max(rows[0][0] for rows in lists.values())
            for (t0, x, _), (t1, y, depth) in zip(starts, starts[1:]):
                if x == y or t1-t0 > 600*N or t0-300*N < first or (t0, x) in used:
                    continue
                times = [z[0] for z in lists[y]]
                if bisect_left(times, t0-3*N) != bisect_left(times, t0-300*N):
                    continue
                used.update(((t0, x), (t1, y)))
                result.append((day, t0, t1, y, ns(offsets[y[-1]]), depth))
    return result


def ceil_div(a, b):
    return -(-a // b)


def assess(row, traces):
    _, t0, t1, tag, off, depth = row
    if tag not in traces:
        return 'no_pressure', None
    if not np.isfinite(depth):
        return 'missing_depth', None
    lo, hi = t0-off-155*N//10, max(t0-off+155*N//10, t1-off+105*N//10)
    if tag.endswith('078c') and hi >= ns('16346.25'):
        return 'clock_cut', None
    if tag.endswith('091a'):
        if lo <= ns('6443.23') and hi >= ns('6432'):
            return 'clock_cut', None
        if lo > ns('6443.23'):
            lo -= ns('11.23'); hi -= ns('11.23')
            t0 -= ns('11.23'); t1 -= ns('11.23')
    limit = RELEASE.get(tag[-4:])
    if limit is not None and hi >= (limit-30)*N:
        return 'release_margin', None
    p = traces[tag]
    step = N//10
    left, right = ceil_div(lo, step), ceil_div(hi, step)-1
    if left < 0 or right >= len(p):
        return 'bounds', None
    if not np.isfinite(p[left:right+1]).all():
        return 'nonfinite', None
    def median_at(center):
        left = ceil_div(center-N//2, step)
        right = ceil_div(center+N//2, step)
        return float(np.median(p[left:right]))
    c = t0-off
    end = t1-off
    end_depth = median_at(end)
    if abs(end_depth-depth) > 5:
        return 'depth_mismatch', None
    band = [median_at(c+i*N) for i in range(-5, 6)]
    wide = [median_at(c+i*N) for i in range(-15, 16)]
    through = [median_at(c+i*N) for i in range(6, (t1-t0)//N+1)] + [end_depth]
    continuous = min(through) >= 5
    underwater = min(band) >= 10 and continuous
    surface = max(band) <= 5 and t1-t0 > 5*N and end_depth >= 10
    challenge = underwater and min(wide) >= 20 and continuous
    return 'covered', ('underwater' if underwater else 'surface_compatible' if surface else 'unresolved', challenge)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('clall', type=Path)
    parser.add_argument('folders', type=Path, nargs='+')
    args = parser.parse_args()
    marks, traces = input_data(args.clall, args.folders)
    rows = opportunities(marks)
    counts = Counter(row[0] for row in rows)
    expected = {'sw14_119':1, 'sw15_061':3, 'sw15_078':4, 'sw15_090':4, 'sw15_091':4}
    print('date opportunity totals', dict(sorted(counts.items())))
    if counts != expected:
        raise ValueError('Opportunity totals differ from reference; scores withheld')
    totals, classes = Counter(), Counter()
    for row in rows:
        depth = row[-1]
        flag = 'unknown' if not np.isfinite(depth) else str(depth > 2*(row[2]-row[1])/N).lower()
        reason, score = assess(row, traces)
        totals[(flag, reason)] += 1
        if score:
            classes[(flag, score[0])] += 1
            if score[1]:
                classes[(flag, 'wide_intersection')] += 1
    for label, counts in [('coverage', totals), ('classes', classes)]:
        for (flag, category), count in sorted(counts.items()):
            print(label, 'original_2m_s='+flag, category, count)


if __name__ == '__main__':
    main()
