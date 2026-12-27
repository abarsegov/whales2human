"""T-4019 decoder, independent Pacific annotation transfer. Aggregates only."""
import csv
import datetime as dt
import hashlib
import importlib.util
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PAC = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


source = HERE / 'coda-unknown-corruption' / 'score.py'
assert hashlib.sha256(source.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
    '4924ab6a7321d5e0828dce76ec587958caa2c2fde53e8745233b5cf0a89577e5')
ref = module('upstream', source)
verify = module('verifier', HERE / 'pc_verify.py')


def roster(path, verbose):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == PAC
    with open(path, encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    excluded = Counter()
    out, coarse, seen, prefixes = [], set(), set(), set()
    for i, row in enumerate(data, 1):
        k = 10_000_000 + i
        fingerprint = tuple(row.values())
        if fingerprint in seen:
            excluded['copy'] += 1
            continue
        seen.add(fingerprint)
        try:
            day = dt.datetime.strptime(row['date'], '%Y-%m-%d').date().isoformat()
        except ValueError:
            excluded['no_date'] += 1
            continue
        if '1992-06-01' <= day <= '1993-04-30':
            raw = [1000 * float(v) for col, v in row.items()
                   if re.fullmatch(r'ICI\d+', col) and v not in ('', 'NA') and float(v) > 0]
            if raw and all(abs(x - 5 * round(x / 5)) < .051 for x in raw):
                coarse.add(day)
        if not row['coda_number'].isdigit():
            prefixes.add(k)
        n = int(row['nclicks'])
        if not 4 <= n <= 10:
            excluded['count'] += 1
            continue
        if 'NOISE' in row['coda_type'].upper():
            excluded['noise'] += 1
            continue
        try:
            gaps = tuple(float(row[f'ICI{j}']) for j in range(1, n))
        except ValueError:
            excluded['parse'] += 1
            continue
        if not all(math.isfinite(g) and g >= .015 for g in gaps):
            excluded['gap'] += 1
            continue
        out.append((k, day, n, row['loc'], gaps))
    assert len(data) == len(out) + sum(excluded.values())
    assert len(coarse) == 21
    fine = [r for r in out if r[1] not in coarse]
    if verbose:
        print('S02 rows', len(data), 'exclusions', dict(sorted(excluded.items())),
              'coarse days', len(coarse), 'dated nonnumeric IDs', len(prefixes))
        for label, rows in [('all', out), ('primary', fine)]:
            print(label, 'n', len(rows), 'dates', len({r[1] for r in rows}),
                  'locations', len({r[3] for r in rows}), 'years', len({r[1][:4] for r in rows}),
                  'nonnumeric', sum(r[0] in prefixes for r in rows),
                  'duplicate gap lists within date', len(rows) - len({(r[1], r[4]) for r in rows}))
            print(label, 'sizes', dict(sorted(Counter(r[2] for r in rows).items())))
    assert len(fine) >= 500 and len({r[1] for r in fine}) >= 8
    return out, coarse


def make_cases(rows):
    cases, truths = [], []
    for k, day, n, loc, gaps in rows:
        p = np.r_[0., np.cumsum(gaps)]
        p /= p[-1]
        for arm in ref.ARMS:
            obs = ref.corrupt(k, p, arm)
            if obs is None:
                continue
            cases.append((k, day, n, arm, (obs - obs[0]) / (obs[-1] - obs[0])))
            truths.append((p, obs))
    return cases, truths


def lookup(z, bank, removals):
    # Embed a penalty in an extra Euclidean dimension. Query exactly,
    # recompute in upstream column order and include all numerical ties.
    from scipy.spatial import cKDTree
    vectors, penalties, _ = bank
    denom = 2 * ref.SIGMA ** 2
    if z.shape[1] == 0:
        j = np.argmin(penalties)
        return np.full(len(z), j), np.full(len(z), penalties[j])
    tree = cKDTree(np.column_stack([vectors, np.sqrt(penalties * denom)]))
    queries = np.column_stack([z, np.zeros(len(z))])
    distances, ix = tree.query(queries, k=2, eps=0.)
    chosen = ix[:, 0].copy()
    # Include one extra order of magnitude of margin for roundoff in the tree.
    radius = np.sqrt(distances[:, 0] ** 2 + 10 * ref.TOL * denom)
    tied = np.flatnonzero(distances[:, 1] <= radius)
    if len(tied):
        # Repeated equal vectors can have many masks. Use their first
        # upstream index if they carry the same penalty.
        balls = tree.query_ball_point(queries[tied], radius[tied], return_sorted=True)
        for row, options in zip(tied, balls):
            vals = np.zeros(len(options))
            for j in range(z.shape[1]):
                vals += (z[row, j] - vectors[options, j]) ** 2
            vals = vals / denom + penalties[options] + ref.PENALTY * (removals[row] >= 0)
            pos = np.argmax(vals <= vals.min() + ref.TOL)
            chosen[row] = options[pos]
    scores = np.zeros(len(z))
    for j in range(z.shape[1]):
        scores += (z[:, j] - vectors[chosen, j]) ** 2
    return chosen, scores / denom + penalties[chosen]


def decode(observed, banks):
    # Only the observed arrays enter the search. Match the upstream ordering
    # of removal operations, including its 1e-10 numerical tie comparator.
    groups = defaultdict(list)
    for i, obs in enumerate(observed):
        groups[len(obs)].append(i)
    best = [None] * len(observed)
    for m, bank in sorted(banks.items()):
        ids, removals, blocks = [], [], []
        for n in (m, m + 1):
            if not groups[n]:
                continue
            a = np.asarray([observed[i] for i in groups[n]])
            for remove in ([-1] if n == m else range(1, n - 1)):
                ids.extend(groups[n])
                removals.extend([remove] * len(a))
                blocks.append(a[:, 1:-1] if remove == -1 else np.delete(a, remove, axis=1)[:, 1:-1])
        if not ids:
            continue
        ix, values = lookup(np.concatenate(blocks), bank, removals)
        for i, remove, j, raw in zip(ids, removals, ix, values):
            value = float(raw + ref.PENALTY * (remove >= 0))
            old = best[i]
            if old is not None and (value > old[0] + ref.TOL or
                                    (abs(value - old[0]) <= ref.TOL and remove >= old[1])):
                continue
            best[i] = (value, remove, bank[2][j])
    for i, (value, remove, (_, p, kept, key, d)) in enumerate(best):
        obs = observed[i] if remove < 0 else np.delete(observed[i], remove)
        yield value, remove, ref.reconstruct(obs, p, kept), key, list(map(int, kept)), d


def evaluate(train, rows):
    cases, truths = make_cases(rows)
    sample = []
    counts = Counter()
    for i, (_, _, n, arm, _) in enumerate(cases):
        if counts[n, arm] < 2:
            sample.append(i)
        counts[n, arm] += 1
    vals = {}
    print('cases', len(cases), 'exhaustive comparisons per nonidentity model', len(sample))
    for model in ref.MODELS:
        results = []
        if model == 'identity':
            answers = ((0, -1, c[-1], 0, [], 0) for c in cases)
        else:
            banks = ref.bank(train, model)
            original = dict(zip(sample, ref.decode([cases[i] for i in sample], banks)))
            templates = {(n, k): p for n, k, p in ref.templates(train, model)}
            answers = decode([c[-1] for c in cases], banks)
        for i, ans in enumerate(answers):
            truth, obs = truths[i]
            offset, scale = obs[0], obs[-1] - obs[0]
            result = ref.metrics(truth, ans[2] * scale + offset, cases[i][-1] * scale + offset)
            if model != 'identity':
                if i in original:
                    direct = original[i]
                    assert direct[1] == ans[1] and direct[3:] == ans[3:]
                    assert abs(ans[0] - direct[0]) <= 1e-8 and np.array_equal(ans[2], direct[2])
                assert verify.audit(truth, obs, ans, templates) == result
            results.append(result)
        assert len(results) == len(cases)
        vals[model] = np.array(results)
        print(model, 'checked', len(results), flush=True)
    return cases, vals


def by_group(x, labels):
    ix = defaultdict(list)
    for i, g in enumerate(labels):
        ix[g].append(i)
    return np.array([x[ix[k]].mean(axis=0) for k in sorted(ix)])


def fmt(x):
    return ' '.join(f'{v:.6f}' for v in x)


def panel(cases, vals):
    passed = True
    print('equal-date model rows: loss exact count modified fp fn | pooled loss')
    print('comparisons: rival minus ordered, relative gain, CI95, LOO range, positive dates')
    for arm in ref.ARMS:
        use = [i for i, c in enumerate(cases) if c[3] == arm]
        days = [cases[i][1] for i in use]
        daily = {m: by_group(v[use], days) for m, v in vals.items()}
        size = len(daily['ordered'])
        print(arm, len(use), size)
        for m in ref.MODELS:
            print(m, fmt(daily[m].mean(axis=0)), '|', fmt([vals[m][use, 0].mean()]))
        if arm == 'intact':
            passed &= daily['ordered'][:, 3].mean() <= .1
        draw = np.random.default_rng(20261228).integers(0, size, (10000, size))
        for rival in ('identity', 'shuffled', 'grid'):
            diff = daily[rival][:, 0] - daily['ordered'][:, 0]
            base = daily[rival][:, 0].mean()
            gain = diff.mean() / base if base else np.nan
            ci = np.quantile(diff[draw].mean(axis=1), [.025, .975])
            loo = (diff.sum() - diff) / (size - 1)
            print('vs', rival, fmt([diff.mean(), gain, *ci, loo.min(), loo.max()]),
                  int(sum(diff > 0)))
            if arm in ('erase1', 'erase2') and rival in ('identity', 'shuffled'):
                passed &= gain >= .1 and ci[0] > 0
        if arm in ('erase1', 'erase2'):
            print('true size, n, pooled loss identity ordered shuffled grid')
            for n in range(4, 11):
                sub = [i for i in use if cases[i][2] == n]
                if sub:
                    print(n, len(sub), fmt([vals[m][sub, 0].mean() for m in ref.MODELS]))
    print('joint gate', bool(passed))


def stress(rows, coarse, cases, vals):
    entry = {k: (day, loc, gaps) for k, day, _, loc, gaps in rows}
    print('primary sensitivities vs ordered: date-weighted, unique gaps, equal locations,')
    print('leave-location-out min/max and leave-year-out min/max (date weights recomputed)')
    for arm in ('erase1', 'erase2'):
        idx = [i for i, c in enumerate(cases) if c[3] == arm and c[1] not in coarse]
        labels = [entry[cases[i][0]] for i in idx]
        days = [d for d, _, _ in labels]
        sites = [loc for _, loc, _ in labels]
        years = [d[:4] for d in days]
        first = {}
        for i, (day, _, gaps) in enumerate(labels):
            first.setdefault((day, gaps), i)
        unique = list(first.values())
        locdays = [(loc, d) for d, loc, _ in labels]
        locs = [loc for loc, _ in sorted(set(locdays))]
        for m in ('identity', 'shuffled', 'grid'):
            diff = vals[m][idx, 0] - vals['ordered'][idx, 0]
            balanced = by_group(by_group(diff, locdays), locs).mean()
            result = [by_group(diff, days).mean(),
                      by_group(diff[unique], [days[i] for i in unique]).mean(), balanced]
            for groups in (sites, years):
                omit = []
                for g in sorted(set(groups)):
                    keep = [i for i, v in enumerate(groups) if v != g]
                    omit.append(by_group(diff[keep], [days[i] for i in keep]).mean())
                result.extend([min(omit), max(omit)])
            print(arm, m, fmt(result))


def mix():
    """Pooled records only. Read the archive cells, no refit or re-decoding."""
    import json
    base = source.parent / 'result.json'
    raw = base.read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(raw).hexdigest() == (
        'edaddc70a42fe93476ae2d402f02f48fe6f4912aba32b461a77450d3b949dd9b')
    result = json.loads(raw)
    assert result['input_sha256'] == ref.SHA
    primary = (HERE / 'pc-primary.txt').read_text(encoding='utf-8').splitlines()
    for d in (1, 2):
        arm = 'erase' + str(d)
        src = result['armpanels'][arm]
        start = next(i for i, s in enumerate(primary) if s.startswith(arm + ' '))
        cells = primary.index('true size, n, pooled loss identity ordered shuffled grid', start) + 1
        print(arm, 'n, S01 N, S02 N, S01 gain, S02 gain')
        counts, gains = [], []
        for n, line in enumerate(primary[cells:cells+7], 4):
            key, num, baseline, ordered, _, _ = line.split()
            assert int(key) == n and abs(float(baseline) - d/n) <= .500001e-6
            num = int(num)
            entry = src['count_strata']['ordered'][key]
            old = entry['n']
            assert old > 0 and num > 0
            # At fixed true length pooled loss has integer numerator.
            denominator = num * n
            errors = round(float(ordered) * denominator)
            assert denominator * 1e-6 < 1
            assert abs(errors/denominator - float(ordered)) <= .500001e-6
            delta = [d/n - entry['loss'], d/n - errors/denominator]
            counts.append([old, num])
            gains.append(delta)
            print(n, old, num, fmt(delta))
        counts = np.array(counts)
        assert list(counts.sum(axis=0)) == [result['test_n'], int(primary[start].split()[1])]
        weights = counts / counts.sum(axis=0)
        matrix = weights.T @ np.array(gains)
        one = src['pooled']['identity']['loss'] - src['pooled']['ordered']['loss']
        two = float(primary[start+1].split()[-1]) - float(primary[start+2].split()[-1])
        assert abs(matrix[0, 0] - one) < 1e-12 and abs(matrix[1, 1] - two) <= 1.000001e-6
        print('S01 weights x (S01, S02)', fmt(matrix[0]))
        print('S02 weights x (S01, S02)', fmt(matrix[1]))
        within = (matrix[:, 1] - matrix[:, 0]).mean()
        frequency = (matrix[1, :] - matrix[0, :]).mean()
        gap = matrix[1, 1] - matrix[0, 0]
        assert abs(within + frequency - gap) < 1e-12
        print('S02 minus S01: total, within, frequency', fmt([gap, within, frequency]))


if __name__ == '__main__':
    s01, s02, mode = sys.argv[1:]
    train, _, _ = ref.read(s01)
    assert len(train) == 4541 and len({r[1] for r in train}) == 83
    all_rows, coarse_dates = roster(s02, mode == 'roster')
    if mode == 'roster':
        print('S01 training', len(train), 'dates', len({r[1] for r in train}))
    elif mode == 'primary':
        rows = [r for r in all_rows if r[1] not in coarse_dates]
        panel(*evaluate(train, rows))
    elif mode == 'stress':
        cases, vals = evaluate(train, all_rows)
        panel(cases, vals)
        stress(all_rows, coarse_dates, cases, vals)
    elif mode == 'mix':
        mix()
    else:
        raise ValueError(mode)
