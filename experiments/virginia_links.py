"""Retrospective linkage of T-3642 roles to the published T-3654 paths.
Run without -O. No waveform labels or post-cut measurements enter the history.
"""
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slow_midpoints as sm

SITES = ('VAC2018-510', 'VAC2019-510')
TABLES = {
    'inputs.csv': '83e622dc272702e3b2e24d28a2f984b928478dd278cf90c03ed99dba246b1a2b',
    'listed.csv': '5fa88d2f4fb4fc924f7a14940d117b4fe43b628c6a372dc39ad14570d608a60c',
    'results/listed-measured.csv': 'a70667a504419632a8c038cddf616054d5244baa4698e1e5d0e111a1f42c1d00'
}


def label(row):
    if row is None:
        return 'absent'
    a, b = float(row['twin']), float(row['third'])
    assert np.isfinite([a, b]).all()
    if a > .200 and b < .100:
        return 'double'
    if a < .200 or b > .100:
        return 'other'
    return 'boundary'


def inputs(root, folder):
    selected, hashes = sm.cohort(root)
    for name, digest in TABLES.items():
        data = (folder / name).read_text(encoding='utf-8-sig').strip().encode()
        assert hashlib.sha256(data).hexdigest() == digest
    second = {r['file']: r['sha256'] for r in sm.rows(folder / 'inputs.csv')}
    for site in SITES:
        f = site + '.parquet'
        assert second[f] == hashes[f]
    listed = {(r['recorder'], r['recording']) for r in sm.rows(folder / 'listed.csv')}
    table = {}
    for row in sm.rows(folder / 'results/listed-measured.csv'):
        k = (row['recorder'], row['recording'], int(row['first']), int(row['last']), float(row['bearing']))
        assert k not in table and k[:2] in listed and row['role'] == 'listed'
        assert int(row['use']) == int(row['clicks'])
        table[k] = row
    double_files = {k[:2] for k, r in table.items() if label(r) == 'double'}
    print('listed / with measured / with double', len(listed), len({k[:2] for k in table}), len(double_files))
    print('all measured', len(table), sorted(Counter(map(label, table.values())).items()))
    assert len(listed) == 40 and len(table) == 70
    cohort = {f: block for f, block in selected.items() if f[0] in SITES}
    n = sum(map(len, cohort.values()))
    print('two 510s forecasts / recordings / days / unlisted forecasts', n, len(cohort),
          len({k[1][:8] for k in cohort}), sum(len(b) for f, b in cohort.items() if f not in listed))
    assert n == 29
    return cohort, hashes, listed, table, double_files


def recording(path, rec):
    a = pq.read_table(path, columns=['second', 'bearing', 'height', 'loud'],
                      filters=[('recording', '==', rec)])
    t, b, h, level = [a[k].to_numpy().astype(float) for k in a.column_names]
    ids = np.flatnonzero(np.isfinite(b) & (h <= 60))
    ix = ids[np.argsort(t[ids], kind='stable')]
    return t[ix], np.round(b[ix], 1), level[ix]


def retained(tr, bins, t, level):
    ix = np.sort(np.concatenate([tr[k][1] for k in bins]))
    keep = np.ones(len(ix), bool)
    pos = t[ix]
    for j in np.lexsort((pos, -level[ix])):
        if keep[j]:
            keep[np.abs(pos - pos[j]) < .3] = False
            keep[j] = True
    return ix[keep]


def eligible(times):
    g = np.diff(times)
    q = g[g < 6]
    if len(times) < 40 or len(q) < 30:
        return None
    u = float(np.median(q))
    both = (g[1:] < 6) & (g[:-1] < 6)
    if not both.any():
        return None
    even = float(np.mean(np.abs(g[1:][both] / g[:-1][both] - 1) < .2))
    if 1.5 <= u < 3 and even >= .5:
        return u, even
    return None


def path_table(f, tracks, t, level, table):
    keys, ids, seen = {}, {}, set()
    for i, tr in enumerate(tracks):
        if len(tr) < 3:
            continue
        last = max(tr)
        key = f + (min(tr), last, round(float(tr[last][0]), 3))
        assert key not in seen
        seen.add(key)
        ix = retained(tr, tr, t, level)
        result = eligible(t[ix])
        if result is None:
            continue
        assert key in table, 'unpublished eligible track'
        r = table[key]
        assert int(r['clicks']) == len(ix)
        for field, v in zip(('interval', 'share'), result):
            assert float(r[field]) == float(f'{v:.3f}'), field
        keys[i], ids[i] = key, ix
    assert set(keys.values()) == {k for k in table if k[:2] == f}, 'missing eligible track'
    return keys, ids


def histories(tracks, t, b, level, item):
    c, own, near, ref = item
    cut = np.searchsorted(t, 30*c)
    prefix = sm.trace(t[:cut], b[:cut], c)
    assert len(prefix) == sum(min(tr) < c for tr in tracks)
    window = {}
    for i, tr in enumerate(prefix):
        full = tracks[i]
        assert set(tr) == {k for k in full if k < c}
        for k, (bearing, indices) in tr.items():
            assert bearing == full[k][0] and np.array_equal(indices, full[k][1])
            assert np.all(indices < cut)
        past = sorted(k for k in tr if c-8 <= k < c)
        if len(past) < 3:
            continue
        a = round(float(tr[past[-1]][0]), 3)
        if a not in (own, *near):
            continue
        assert a not in window
        ix = retained(tr, past, t[:cut], level[:cut])
        window[a] = (i, ix, sm.usual(t[ix]))
    assert len(window) == len(near)+1 and set(window) == {own, *near}
    assert format(window[own][2], '.2f') == ref['own_s']
    assert format(max(window[a][2] for a in near), '.2f') == ref['slowest_neighbour_s']
    return [(('focal' if a == own else 'neighbour'), *w) for a, w in window.items()]


def audit(root, folder, cohort, hashes, listed, table):
    cases = []
    paths = set()
    for site in SITES:
        path = sm.verified(folder / (site + '.parquet'), hashes[site + '.parquet'])
        name = 'recordings/' + site + '.csv.gz'
        lengths = {r['recording']: float(r['seconds']) for r in sm.rows(
            sm.verified(root / 'experiments/whale-minutes' / name, hashes[name]))
            if r['fit'] and float(r['fit']) >= 70}
        for f, block in sorted(cohort.items()):
            if f[0] != site:
                continue
            if f not in listed:
                cases.extend((f, []) for _ in block)
                continue
            t, b, level = recording(path, f[1])
            tracks = sm.trace(t, b, int(lengths[f[1]]//30))
            keys, ids = path_table(f, tracks, t, level, table)
            paths.update(keys.values())
            for item in block:
                refs = []
                for role, i, ix, u in histories(tracks, t, b, level, item):
                    k = keys.get(i)
                    hit = label(table.get(k))
                    common = after = None
                    if k is not None:
                        common = len(np.intersect1d(ix, ids[i], assume_unique=True))
                        after = int(np.sum(t[ids[i]] >= 30*item[0]))
                    refs.append((role, (f, i), u, hit, len(ix), common, after))
                assert any(float(f'{r[2]:.2f}') >= 1.5 for r in refs)
                cases.append((f, refs))
    print('matched whole-file measured paths in scope', len(paths),
          sorted(Counter(label(table[k]) for k in paths).items()))
    print('checked forecast prefixes with both interval fields', sum(bool(x) for _, x in cases))
    return cases


def summarize(cases, double_files, use_rounded):
    print('history threshold', 'printed' if use_rounded else 'raw')
    by_role, coverage, combos, recorded, unique = Counter(), Counter(), Counter(), set(), {}
    matched = []
    no_slow = 0
    for f, block in cases:
        hits = set()
        kinds = set()
        for role, path, u, kind, total, common, after in block:
            if not (float(f'{u:.2f}') if use_rounded else u) >= 1.5:
                continue
            assert unique.setdefault(path, kind) == kind
            by_role[role, kind] += 1
            kinds.add(kind)
            if kind == 'double':
                hits.add(role)
            if common is not None:
                matched.append((path, kind, total, common, after))
        if not kinds and block:
            no_slow += 1
        combos['+'.join(sorted(kinds)) or 'none'] += 1
        coverage['+'.join(sorted(hits)) or 'neither'] += 1
        if hits:
            recorded.add(f)
            assert f in double_files
    print('slow references by role', sorted(by_role.items()))
    print('unique slow tracks', len(unique), sorted(Counter(unique.values()).items()))
    print('measurement sets per forecast', sorted(combos.items()), 'no qualifying history', no_slow)
    print('double on slow role', sorted(coverage.items()), 'any', len(cases)-coverage['neither'],
          '/', len(cases), 'recordings', len(recorded), 'days', len({f[1][:8] for f in recorded}))
    print('double anywhere in recording', sum(f in double_files for f, _ in cases), '/', len(cases))
    for name in ('measured', 'double'):
        rows = [r for r in matched if name == 'measured' or r[1] == name]
        if not rows:
            continue
        print(name, 'refs / all history IDs retained / minimum fraction / refs with later clicks',
              len(rows), sum(m == n for _, _, n, m, _ in rows),
              f'{min(m/n for _, _, n, m, _ in rows):.6f}', sum(a > 0 for *_, a in rows))
        print(name, 'distinct paths with any post-cut use / distinct paths',
              len({p for p, *_, a in rows if a}), '/', len({r[0] for r in rows}))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    base, clicks, tick = map(Path, sys.argv[1:4])
    cohort, hashes, listed, table, files = inputs(base, tick)
    if sys.argv[4:] != ['cohort']:
        cases = audit(base, clicks, cohort, hashes, listed, table)
        if sys.argv[4:] != ['match']:
            for rounded in (True, False):
                summarize(cases, files, rounded)
