"""Partition fixed T-3348 forecast errors after scoring. See hunt-endpoints.md."""
from collections import defaultdict
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import runpy
import sys

import numpy as np

SOURCE = '7b781713df1f6dd2ae5c8f4c17275bc17855c9d3c65fa1d10348f22ef6a6ad55'
CLICK = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
US = 1_000_000
MODELS = ['B+recent', 'B+older', 'both+recent', 'both+older']


def fmt(arr):
    return ' '.join(f'{x:+.9f}' for x in arr)


def rebuild(code, path, show):
    if hashlib.sha256(code.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('need pinned T-3348 score.py')
    m = runpy.run_path(str(code))
    assert m['DIGEST'] == CLICK
    with redirect_stdout(io.StringIO()):
        tags = m['read'](path)  # checks SHA-256 on clall.txt before reading
        rows = m['select'](tags)
    y = np.array([r.y for r in rows])
    runs = {r.issue[:2] for r in rows}
    issues = {r.issue for r in rows}
    blocks = {r.block for r in rows}
    assert (len(rows), len(issues), len(runs), len(blocks), y.sum()) == (777, 708, 71, 7, 194)
    assert len({r.issue[:2] for r in rows if r.y}) == 49
    weight = m['weights'](rows) / len(blocks)
    assert abs(weight.sum()-1) < 1e-12
    if show:
        print('777 ordered rows, 708 issues, 71 B runs, 7 blocks, 194 positive rows, 49 B endings')
    cols = []
    for simple, expected in (
        (True, [.096694, .096694, .095859, .096741]),
        (False, [.096694, .108139, .107229, .108130]),
    ):
        prob, _ = m['forecasts'](rows, simple=simple)
        err = (prob - y[:, None]) ** 2
        loss = weight @ err
        assert np.array_equal(np.round(loss, 6), expected)
        if show:
            print('reduced' if simple else 'full', fmt(loss))
        cols.extend([err[:, 1] - err[:, j] for j in (2, 3)])
    gains = np.column_stack(cols)
    records = []
    for row in rows:
        name, k, minute = row.issue
        b = tags[name][k-1].t
        tick = int(b[0]) + minute * 60 * US
        idx = b.searchsorted(tick)
        t = int(b[idx])
        assert idx > 0 and tick <= t <= tick + 5 * US
        assert int(b[-1] <= t + 600 * US) == row.y
        assert int(tags[name][-1].t[-1]) >= t + 1080 * US
        a = tags[row.tag_a][row.run_a - 1].t
        r = t - 90 * US
        prev = a.searchsorted(r) - 1
        assert prev >= 0 and r - 15 * US <= a[prev] < r
        assert k >= 2 and row.run_a >= 2
        assert a[0] - tags[row.tag_a][row.run_a - 2].t[-1] >= 480 * US
        records.append(dict(t=t, issue=row.issue, atag=row.tag_a, arun=row.run_a,
                            block=row.block, y=row.y))
    if show:
        print('all trigger, history, boundary and target checks passed')
    return tags, records, weight, gains


def category(e, t, following):
    if e > t + 600 * US:
        return 'persist'
    if not following:
        return 'unknown'
    return 'inside' if e > t else 'past'


def classify(tags, rows):
    for r in rows:
        runs = tags[r['atag']]
        j = r['arun']
        end = int(runs[j-1].t[-1])
        if j < len(runs):
            assert int(runs[j].t[0]) - end >= 480 * US
        r['end'], r['following'] = end, j < len(runs)
        r['cat'] = category(end, r['t'], j < len(runs))


def partition(rows, w, gains):
    print('columns', *MODELS)
    for key in ('persist', 'inside', 'past', 'unknown', 'total'):
        keep = np.array([r['cat'] == key or key == 'total' for r in rows])
        chosen = [r for r, k in zip(rows, keep) if k]
        npos = sum(r['y'] for r in chosen)
        runs = len({r['issue'][:2] for r in chosen if r['y']})
        print(key, 'rows, B+, distinct B+ runs, mass', len(chosen), npos, runs,
              '%.8f' % w[keep].sum())
        for name, mask in (('net', keep), ('B+', keep & [r['y'] == 1 for r in rows]),
                           ('B-', keep & [r['y'] == 0 for r in rows])):
            print(name, fmt(w[mask] @ gains[mask]))


def sensitivity(rows, w, gains):
    print('columns', *MODELS)
    persist = np.array([r['cat'] == 'persist' for r in rows])
    missing = np.array([r['cat'] == 'unknown' for r in rows])
    part = gains * w[:, None]
    margin = part * np.where(persist, 1, -1)[:, None]
    print('margin = twice persist minus total', fmt(margin.sum(0)))
    print('unresolved lower', fmt(margin.sum(0) + 2 * np.minimum(part[missing], 0).sum(0)))
    print('unresolved upper', fmt(margin.sum(0) + 2 * np.maximum(part[missing], 0).sum(0)))
    totals, margins = [], []
    for block in sorted(set(r['block'] for r in rows)):
        keep = np.array([r['block'] != block for r in rows])
        totals.append(part[keep].sum(0) / w[keep].sum())
        margins.append(margin[keep].sum(0) / w[keep].sum())
    for key, vals in [('total', totals), ('margin', margins)]:
        print('drop block', key, 'min', fmt(np.min(vals, axis=0)), 'max', fmt(np.max(vals, axis=0)))
    print('deletions passing both', *((np.array(totals) > 0) & (np.array(margins) > 0)).sum(0))
    for sign in (-1, 1):
        other = [category(r['end'] + sign * (60 if r['atag'].startswith('sw02') else 3) * US,
                          r['t'], r['following']) for r in rows]
        changed = sum(a != r['cat'] for a, r in zip(other, rows))
        keep = np.array([c == 'persist' for c in other])
        print('shift', sign, 'changed', changed, 'persistent', keep.sum(), 'margin',
              fmt(2 * part[keep].sum(0) - part.sum(0)))


def verify(tags, rows, w, gains):
    c = runpy.run_path(str(Path(__file__).with_name('endpoint_checks.py')))
    c['self_check']()
    times = {tag: np.concatenate([run.t for run in runs]).tolist() for tag, runs in tags.items()}
    counted = c['verify'](times, rows)
    assert counted['correct'] == counted['total'] == 777, counted
    print('toys passed, sorted-list agreement', counted['correct'])
    # Include zeroes for all other rows in each contribution. Rebuild means
    # by issue and block, without using the published weights.
    peak = 0.
    for key in ['past', 'inside', 'persist', 'unknown', 'all']:
        groups = defaultdict(lambda: defaultdict(list))
        for r, gain in zip(rows, gains):
            groups[r['block']][r['issue']].append(gain if r['cat'] == key or key == 'all' else np.zeros(4))
        block_means = [np.mean([np.mean(v, axis=0) for v in issues.values()], axis=0)
                       for issues in groups.values()]
        direct = np.mean(block_means, axis=0)
        mask = np.array([r['cat'] == key or key == 'all' for r in rows])
        peak = max(peak, float(np.max(abs(direct - w[mask] @ gains[mask]))))
    assert peak < 1e-12
    print('four contributions and total agree with nested means to 1e-12')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Assertions required')
    stage, source, table = sys.argv[1:]
    tags, rows, weight, gains = rebuild(Path(source), table, stage == '1')
    if stage != '1':
        classify(tags, rows)
        if stage == '2':
            partition(rows, weight, gains)
        elif stage == '3':
            sensitivity(rows, weight, gains)
        elif stage == '4':
            verify(tags, rows, weight, gains)
        else:
            raise ValueError(stage)
