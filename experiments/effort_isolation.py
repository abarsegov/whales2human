"""ISO support audit. No movement outcome is scored beyond the ELV replay checks."""
from pathlib import Path
import sys
import runpy

import numpy as np

M = runpy.run_path(str(Path(__file__).with_name('effort_levels.py')))


def attach(rows, paired):
    # Determine precisely which row the real-valued parent rule selected.
    for r in rows[4:]:
        tag = r['obj']
        ix = np.flatnonzero((tag.on.astype(int) == r['a']) &
                            (np.ceil(tag.off) == r['e']) & (tag.focal == 0))
        ix = [i for i in ix if not np.any((np.arange(len(tag.on)) != i) &
              (tag.on <= tag.on[i]) & (tag.off > tag.on[i] - 10))]
        assert len(ix) == 1, 'parent initiating row is ambiguous'
        r.update(onset=tag.on[ix[0]], exempt=ix)
    for r, c in zip(rows[:4:2], rows[1:4:2]):
        _, x, y, offset = next(rec for rec in paired.PAIRS if rec[0] == r['day'])
        other = c['obj']
        delta = paired.map_time(0., c['tag'], x, y, offset)
        candidates = [(j, call) for j, call in enumerate(other.calls)
                      if call['focal'] == '1' and int(call['start']) == c['a']
                      and np.ceil(call['end']) == c['e']
                      and int(call['start'] + delta) == r['a']
                      and np.ceil(call['end'] + delta) == r['e']]
        assert len(candidates) == 1, 'paired source is ambiguous'
        j, cue = candidates[0]
        onset = cue['start'] + delta
        copies = [i for i, call in enumerate(r['obj'].calls) if paired.is_copy(call, cue, onset)]
        r.update(onset=onset, exempt=copies, other=other, delta=delta, source=[j])
    return rows[:4:2], rows[4:]


def hit(obj, lo, hi, exempt=(), shift=0.):
    lo, hi = np.atleast_1d(lo)[:, None], np.atleast_1d(hi)[:, None]
    on, off = obj.on + shift, obj.off + shift
    mask = (on < hi) & ((on >= lo) | (off > lo))
    if exempt:
        mask[:, exempt] = False
    return mask.any(axis=1)


def audit(group):
    centers, marked, intersect = set(), set(), set()
    n = affected = measured = sets = next_call = 0
    for r in group:
        obj, q = r['obj'], r['q']
        flag = ((obj.on >= q[:, None]) & (obj.on < q[:, None] + 33)).any(axis=1)
        post = hit(obj, q + 1, q + 33)
        n += len(q)
        affected += int(flag.sum())
        measured += int(post.sum())
        sets += int(flag.any())
        for box, times in ((centers, q), (marked, q[flag]), (intersect, q[post])):
            box.update((r['tag'], int(t)) for t in times)
        later = hit(obj, r['onset'], r['e'] + 33, r['exempt'])[0]
        next_call += int(later)
        if 'other' in r:
            other = hit(r['other'], r['onset'], r['e'] + 33, r['source'], r['delta'])[0]
            print(r['day'], 'copies, further on L/C, q, q onset, q measured',
                  len(r['exempt']), int(later), int(other), len(q), flag.sum(), post.sum())
    print('starts, refs, onset, measured, sets with onset, further on same record',
          len(group), n, affected, measured, sets, next_call)
    print('unique centers, onset, measured', len(centers), len(marked), len(intersect))


def isolate(r, h, jitter=0, scan=hit):
    q, a, e = r['q'], r['a'], r['e']
    ok = (q + 33 < a - 17) | (q - 17 > e + 33)
    obj = r['obj']
    available = np.ones(len(q), dtype=bool)
    actual = not scan(obj, a - 17, e + 1 + h, r['exempt'])[0]
    clean = ~scan(obj, q - 17, q + 1 + h)
    if 'other' in r:
        other, s = r['other'], r['delta'] + jitter
        for tag, shift in ((obj, 0.), (other, s)):
            actual &= tag.covers_on(a - 17 - shift, e + 33 - shift)
            available &= np.array([tag.covers_on(t - 17 - shift, t + 33 - shift) for t in q])
        actual &= not scan(other, a - 17, e + 1 + h, r['source'], s)[0]
        clean &= ~scan(other, q - 17, q + 1 + h, shift=s)
    refs = q[available & clean & ok]
    chosen = []
    for t in refs:
        if not chosen or t - chosen[-1] >= 51:
            chosen.append(t)
    return int(actual), int(available.sum()), int((available & clean).sum()), refs, len(chosen)


def isolation(listeners, parent):
    # Extra diagnostic after ISO-01: avoid counting an unrecognized copy in the guard.
    for r in listeners:
        lo, hi = r['e'] + 1, r['e'] + 33
        print('post only, other listing on listener, other listing on caller', r['day'],
              int(hit(r['obj'], lo, hi, r['exempt'])[0]),
              int(hit(r['other'], lo, hi, r['source'], r['delta'])[0]))
    print('paired: h, date, shift, isolated, covered, clear, also off event, capacity')
    for h in (1, 5, 10, 32):
        for r in listeners:
            for shift in (0, -1, 1):
                keep, covered, clear, refs, n = isolate(r, h, shift)
                print(h, r['day'], shift, keep, covered, clear, len(refs), n)
    print('parent: h, isolated, clear refs, also off event, starts with capacity >=2, joint, days, labels')
    for h in (1, 5, 10, 32):
        stats = [isolate(r, h) for r in parent]
        kept = [r for r, (yes, _, _, _, n) in zip(parent, stats) if yes and n >= 2]
        print(h, sum(s[0] for s in stats), sum(s[2] for s in stats),
              sum(len(s[3]) for s in stats), sum(s[4] >= 2 for s in stats),
              len(kept), len(set(r['day'] for r in kept)), len(set(r['wearer'] for r in kept)))


def scalar(obj, lo, hi, exempt=(), shift=0.):
    lo, hi = np.atleast_1d(lo), np.atleast_1d(hi)
    spans = [(float(x) + shift, float(y) + shift)
             for i, (x, y) in enumerate(zip(obj.on, obj.off)) if i not in exempt]
    return np.array([any((a <= x < b) or max(a, x) < min(b, y) for x, y in spans)
                     for a, b in zip(lo.tolist(), hi.tolist())])


def crosscheck(listeners, parent):
    from types import SimpleNamespace
    toys = [(-2, 0, False), (2, 3, False), (0, 0, True), (1, 1, True),
            (-2, 1, True), (-1, 4, True), (1, 4, True), (2, 2, False)]
    for x, y, want in toys:
        obj = SimpleNamespace(on=np.array([x]), off=np.array([y]))
        for method in (hit, scalar):
            assert method(obj, 0, 2)[0] == want
    checks = nonempty = 0
    for r in listeners + parent:
        obj, q = r['obj'], r['q']
        starts = sorted(obj.on)
        cnt = np.searchsorted(starts, q + 33) - np.searchsorted(starts, q)
        vector = ((obj.on >= q[:, None]) & (obj.on < q[:, None] + 33)).any(axis=1)
        assert np.array_equal(cnt > 0, vector)
        for lo, hi in ((q + 1, q + 33), (r['onset'], r['e'] + 33), (r['e'] + 1, r['e'] + 33)):
            exempt = r['exempt'] if np.isscalar(lo) else []
            assert np.array_equal(hit(obj, lo, hi, exempt), scalar(obj, lo, hi, exempt))
            if 'other' in r and exempt is r['exempt']:
                p = (r['other'], lo, hi, r['source'], r['delta'])
                assert np.array_equal(hit(*p), scalar(*p))
        for shift in ((0, -1, 1) if 'other' in r else (0,)):
            for h in (1, 5, 10, 32):
                fast = isolate(r, h, shift)
                slow = isolate(r, h, shift, scalar)
                assert all(np.array_equal(u, v) for u, v in zip(fast, slow))
                refs = fast[3]
                if len(refs):
                    cap = M['bounds'](refs, np.ones((len(refs), 1)))[0]
                    assert fast[-1] == cap
                    nonempty += 1
                else:
                    assert fast[-1] == 0
                checks += 1
    print('boundary tests, conditions, nonempty intervals checked by DP', len(toys), checks, nonempty)


if __name__ == '__main__':
    if not __debug__:
        sys.exit("Assertions required")
    stage, folder, table, *dirs = sys.argv[1:]
    rows = M['prepare'](Path(folder), Path(table), list(map(Path, dirs)))
    source = M['read_module'](M['checked'](Path(folder) / 'paired_source.py', M['PAIRED']))
    listeners, parent = attach(rows, source)
    if stage == '1':
        audit(listeners)
        audit(parent)
    elif stage == '2':
        isolation(listeners, parent)
    elif stage == '3':
        crosscheck(listeners, parent)
    else:
        raise ValueError(stage)
