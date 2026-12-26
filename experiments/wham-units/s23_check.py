"""Independent S23 replay; reads sealed synthetic features and tabulations only."""
import csv
import json
import time
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from s22_replay import records

ROOT = Path(__file__).resolve().parent
ARMS = ('H', 'D', 'HR', 'DR', 'U', 'V', 'P')
VIEWS = {'A': ('forward', 'reverse'), 'B': ('forward_B', 'reverse_B'),
         'E': ('forward_early', 'reverse_early')}
STAGES = ('fixed', 'slide', 'both', 'blind')
TOL = 1e-7
START = time.process_time()


def budget():
    if time.process_time() - START >= 600:
        raise RuntimeError('CPU budget exceeded')


def read_csv(name):
    with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def index(rows, fields):
    result = {}
    for row in rows:
        key = tuple(int(row[k]) if k in ('draw', 'target') else row[k] for k in fields)
        if key in result:
            raise AssertionError(('duplicate', key))
        result[key] = row
    return result


def close(actual, expected, context):
    expected = float(expected)
    if not np.isfinite(actual) or not np.isfinite(expected) or abs(actual - expected) > TOL:
        raise AssertionError((context, actual, expected))


def flag(actual, expected, context):
    if int(bool(actual)) != int(expected):
        raise AssertionError((context, actual, expected))


def score(r, n):
    return float(np.sqrt(n - 3) * np.arctanh(np.clip(r, -.999999, .999999)))


def direct(x, y, q, t, n):
    a = x[q:q+n] - x[q:q+n].mean(axis=0)
    b = y[t:t+n] - y[t:t+n].mean(axis=0)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    r = float(np.sum(a*b)/(na*nb)) if na > 1e-12 and nb > 1e-12 else 0.0
    return r, score(r, n)


def matrix(x, y, n):
    # Independent per-length sliding sums and diagonal traces, no prefix matrices.
    a = np.lib.stride_tricks.sliding_window_view(x, n, axis=0)
    b = np.lib.stride_tricks.sliding_window_view(y, n, axis=0)
    sa, sb = a.sum(axis=-1), b.sum(axis=-1)
    va = np.maximum(np.einsum('ijk,ijk->i', a, a) - np.sum(sa*sa, axis=1)/n, 0)
    vb = np.maximum(np.einsum('ijk,ijk->i', b, b) - np.sum(sb*sb, axis=1)/n, 0)
    # Contraction over time and feature, independently of the production Gram prefix.
    dot = np.einsum('ikn,jkn->ij', a, b, optimize=True) - sa @ sb.T/n
    na, nb = np.sqrt(va), np.sqrt(vb)
    den = na[:, None]*nb[None, :]
    r = np.divide(dot, den, out=np.zeros_like(dot),
                  where=(na[:, None] > 1e-12) & (nb[None, :] > 1e-12))
    return np.sqrt(n-3)*np.arctanh(np.clip(r, -.999999, .999999))


def near_max(x, y, q, t, length):
    best = -np.inf
    for n in range(12, 29):
        qs = [u for u in range(max(0, q-2), min(40-n, q+2)+1)
              if abs(u+n-q-length) <= 2]
        ts = [u for u in range(max(0, t-2), min(40-n, t+2)+1)
              if abs(u+n-t-length) <= 2]
        if qs and ts:
            for u in qs:
                for v in ts:
                    best = max(best, direct(x, y, u, v, n)[1])
    return best


def summary_check(diag):
    summary = index(read_csv('s23-summary.csv'), ('arm','view'))
    assert len(summary)==28
    for a in ARMS:
        per_view = []
        for v in VIEWS:
            row = summary[a,v]
            block = [diag[a,i,v] for i in range(24,48)]
            def column(k):
                return np.array([float(r[k]) for r in block])
            flags = {}
            for stage in STAGES:
                flags[stage] = column(stage+'_rank') == 1
                for field in ('_rank','_margin'):
                    close(np.median(column(stage+field)),row[stage+field],(a,v,stage,field))
            flags['order'] = column('fixed_own')>column('reverse_score')
            for k in ('within','outside','threshold','local','declared_local'):
                flags[k] = column(k).astype(bool)
            for k,f in flags.items():
                assert int(row[k])==int(np.sum(f)), (a,v,k)
            close(np.median(column('r')),row['r'],(a,v,'r'))
            if v=='A':
                close(np.median(column('noise_r')),row['noise_r'],(a,v,'noise'))
                assert int(row['null_win'])==int(np.sum(column('fixed_own')>column('null_score')))
            per_view.append(flags)
        combined = summary[a,'all']
        joint = {k:np.all(np.stack([f[k] for f in per_view]),axis=0) for k in per_view[0]}
        for k,result in joint.items():
            assert int(combined[k])==int(result.sum())
        for x,y in zip(STAGES,STAGES[1:]):
            assert int(combined[y+'_gain'])==int(np.sum(joint[y]&~joint[x]))
            assert int(combined[y+'_loss'])==int(np.sum(joint[x]&~joint[y]))


def main():
    with threadpool_limits(limits=1):
        with np.load(ROOT/'s22-axes.npz', allow_pickle=False) as f:
            axes = {a: np.asarray(f[a], dtype=np.float64) for a in ('H', 'D', 'HR', 'DR')}
        data = records(axes)
        picks = index(read_csv('s22-picks.csv'), ('arm', 'draw', 'case', 'target'))
        table = index(read_csv('s22-table.csv'), ('arm', 'draw', 'view'))
        banks = index(read_csv('s23-banks.csv'), ('arm', 'draw', 'view', 'target'))
        diag = index(read_csv('s23-diagnostics.csv'), ('arm', 'draw', 'view'))
        with (ROOT/'s22-limits.json').open(encoding='utf-8') as f:
            limits = json.load(f)
        keys = {(a, i, v) for a in ARMS for i in range(24, 48) for v in VIEWS}
        assert set(table) == keys and set(diag) == keys
        assert set(banks) == {(a, i, v, j) for a, i, v in keys for j in range(24, 48)}
        assert set(limits) == set(ARMS)
        for arm, i, view in sorted(keys):
            budget()
            case, reverse = VIEWS[view]
            rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122722, i, 0])))
            length = int(rng.integers(16, 25))
            q, t = map(int, rng.integers(1, 40-length, size=2))
            x = data[i, 'query'][arm]
            d, old = diag[arm, i, view], table[arm, i, view]
            results = {stage: [] for stage in STAGES}
            for j in range(24, 48):
                y = data[j, case][arm]
                row = banks[arm, i, view, j]
                planted_r, fixed = direct(x, y, q, t, length)
                z = matrix(x, y, length)
                slide, both = float(z[q, :].max()), float(z.max())
                blind = float(picks[arm, i, case, j]['score'])
                for stage, val in zip(STAGES, (fixed, slide, both, blind)):
                    close(val, row[stage], (arm, i, view, j, stage))
                    results[stage].append(val)
                assert fixed <= slide+TOL and slide <= both+TOL and both <= blind+TOL
                if j == i:
                    close(planted_r, d['r'], (arm, i, view, 'r'))
                    own_y = y
            for stage in STAGES:
                vals = results[stage]
                own = vals[i-24]
                other = max(vals[:i-24] + vals[i-23:])
                rank = 1 + sum(v >= own for k, v in enumerate(vals) if k != i-24)
                for suffix, val in (('own', own), ('other', other), ('margin', own-other)):
                    close(val, d[stage+'_'+suffix], (arm, i, view, stage, suffix))
                assert int(d[stage+'_rank']) == rank
                flag(vals.count(max(vals)) > 1, d[stage+'_tie'], (arm, i, view, stage))
            rev = direct(x, data[i, reverse][arm], q, t, length)[1]
            close(rev, d['reverse_score'], (arm, i, view, 'reverse'))
            if view == 'A':
                close(direct(x, data[i, 'null'][arm], q, t, length)[1], d['null_score'], (arm, i, view, 'null'))
                close(direct(data[i, 'qnoise'][arm], data[i, 'tnoise'][arm], q, t, length)[0], d['noise_r'], (arm, i, view, 'noise'))
            else:
                assert d['null_score'] == '' and d['noise_r'] == ''
            near = near_max(x, own_y, q, t, length)
            close(near, d['near_score'], (arm, i, view, 'near'))
            own = results['blind'][i-24]
            other = max(results['blind'][:i-24] + results['blind'][i-23:])
            assert results['fixed'][i-24] <= near+TOL and near <= own+TOL
            pick = picks[arm, i, case, i]
            pq, pt, pn = (int(pick[k]) for k in ('q', 't', 'length'))
            within = max(abs(pq-q), abs(pt-t), abs(pq+pn-q-length), abs(pt+pn-t-length)) <= 2
            outside = near <= other
            threshold = near <= float(limits[arm])
            rank = 1 + sum(v >= own for k, v in enumerate(results['blind']) if k != i-24)
            first = rank == 1
            local = first and within
            high = max(results['blind'])
            declared = results['blind'].count(high)==1 and high>float(limits[arm])
            declared_local = local and declared
            for name, val in (('within', not within), ('outside', outside), ('threshold', threshold),
                              ('local', local), ('declared_local', declared_local)):
                flag(val, d[name], (arm, i, view, name))
            for name, val in (('first', first), ('local', local), ('declared', declared), ('declared_local', declared_local)):
                flag(val, old[name], (arm, i, view, 'old', name))
            assert int(old['rank']) == rank
            assert local == (not (not within) and not outside)
            assert declared_local == (not (not within) and not outside and not threshold)
            for field, replacement in (('reversed_call', reverse), ('null_call', 'null'), ('noise_call', 'tnoise')):
                if field != 'reversed_call' and view != 'A':
                    assert old[field] == ''
                    continue
                if field == 'noise_call':
                    vals = [float(picks[arm, i, 'tnoise', j]['score']) for j in range(24, 48)]
                else:
                    vals = results['blind'].copy()
                    vals[i-24] = float(picks[arm, i, replacement, i]['score'])
                maximum = max(vals)
                flag(vals.count(maximum) == 1 and maximum > float(limits[arm]), old[field], (arm, i, view, field))
        budget()
        summary_check(diag)
        budget()
        print('PASS: independent S23 arithmetic, coverage, ranks, obstacles and decisions;',
              round(time.process_time()-START, 2), 'CPU seconds')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
