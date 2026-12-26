"""OO: shift complete annotated schedules before applying #3483 eligibility."""
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import sys
import numpy as np

if not __debug__:
    raise RuntimeError("Keep assertions on")
stage = sys.argv[1]
root, s01, may = map(Path, sys.argv[2:])
src = root / 'exchange-overlap-carry'
for path, digest in [
    (root / 'inputs.sha256', 'b0ac7fd771b797682963e739ba729b15de3d484c714b41afe229f699f6590efa'),
    (src / 'score.py', '55e6014a014b9a00377387d8e5f1edc704ac85a4e0014edcdc8f3e098e8d91f5'),
    (src / 'timing_split.py', 'e178f37a53fd1cfe6e1752044d7981fff7143f92125edd3cfe533207450089fa')]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path.insert(0, str(src.resolve()))
import score as p
import timing_split as parent

p.verify(s01, ['S01/sperm-whale-dialogues.csv'])
p.verify(may, ['S04/' + f + '.xls' for f in p.S04_CLIPS])
raw, na = p.load_s01(s01 / 'S01/sperm-whale-dialogues.csv')
clips, nb = p.load_s04(may)
panel = dict(dev={k: v for k, v in raw.items() if k[2:5] in p.DEV_DAYS},
             may=clips, later={k: v for k, v in raw.items() if k[2:5] in p.LATER_DAYS})
dates = {k: (p.S04_DATE[k[:5]] if k in clips else (p.DEV_DAYS | p.LATER_DAYS)[k[2:5]])
         for data in panel.values() for k in data}
assert len(dates) == len(raw) + len(clips)
bad = {'sw140a_Coda_15', 'sw140a_Coda_16'}
universe = sorted({(dates[k], c['voice']) for data in panel.values()
                   for k, codas in data.items() for c in codas})
zero = dict.fromkeys(universe, 0.)
# Keep each source row's input index, especially through changed adjacency.
ready = {k: [(c['s'], c['e'], c['voice'], i, tuple(map(float, c['clicks'])))
             for i, c in enumerate(codas)] for data in panel.values() for k, codas in data.items()}


def intersect(u, v, a, b):
    i = j = 0
    while i < len(u) and j < len(v):
        gap = (u[i]+a) - (v[j]+b)
        if abs(gap) < .001:
            return True
        if gap < 0:
            i += 1
        else:
            j += 1
    return False


def reconstruct(k, offsets, screen=True):
    seq = [(s+offsets[v], e+offsets[v], j, v, clicks, offsets[v])
           for s, e, v, j, clicks in ready[k]]
    seq.sort()
    last = None
    horizon = -float('inf')
    history = defaultdict(int)
    eligible = []
    for i, (s, e, j, v, clicks, off) in enumerate(seq):
        if s > horizon+10:
            last = None
            history.clear()
        elif i:
            a, b, q, u, prev, shift = seq[i-1]
            if (s > a and u != v and s-b <= 3
                    and not (screen and intersect(prev, clicks, shift, off))):
                y = int(s < b)
                # Counts strictly before the predecessor, excluding onset ties.
                if last is not None:
                    nv, nu = history[v], history[u]
                    t = i-1
                    while t >= 0 and seq[t][0] == a:
                        nv -= seq[t][3] == v
                        nu -= seq[t][3] == u
                        t -= 1
                    if nv >= 2 and nu >= 1:
                        before, x, old_role, old_end = last
                        eligible.append((j, before, x, y, int(q == before),
                                         int(old_role == v), int(old_end >= b)))
                last = j, y, u, b
        horizon = max(horizon, e)
        history[v] += 1
    return eligible


def at(k, schedule):
    return {v: schedule[dates[k], v] for v in {q[2] for q in ready[k]}}


def cells(records):
    out = [0]*8
    for _, _, x, y, share, *_ in records:
        a = 4*(1-share) + 2*(1-x)
        out[a] += y
        out[a+1] += 1
    return out


def compact(r):
    return ' '.join(f'{r[i]}/{r[i+1]}' for i in range(0, 8, 2))


def check_reference(data, k, changes, offsets, screen=True):
    moved = []
    for c in data[k]:
        d = offsets[c['voice']]
        times = c['clicks'] + d
        np.testing.assert_allclose(np.diff(times), np.diff(c['clicks']), atol=1e-9, rtol=0)
        moved.append(dict(s=c['s']+d, e=c['e']+d, voice=c['voice'], clicks=times))
    r = parent.events(moved, shared=.001 if screen else 0)
    assert [(v['x'], v['y'], v['shares']) for v in r] == [v[2:5] for v in changes], k


def establish():
    published = dict(dev=[27,264,241,399,123,195,65,162],
                     may=[3,34,27,54,20,31,12,28],
                     later=[0,21,26,60,40,64,20,62])
    print('OO-01 data hashes OK. S01 / S04 dropped on input', na, nb)
    print('Cells: T after overlap, T after none, S after overlap, S after none')
    for label, data in panel.items():
        q = []
        for k in data:
            events = reconstruct(k, at(k, zero))
            check_reference(data, k, events, at(k, zero))
            q += events
        assert cells(q) == published[label], (label, cells(q))
        print(label, 'dates, units, scored', len({dates[k] for k in data}), len(data), len(q), compact(cells(q)))
        for aba in (1, 0):
            sub = [r for r in q if r[4] and r[5] == aba]
            print('  '+('ABA' if aba else 'ABC'), ' '.join(compact(cells(sub)).split()[:2]) if sub else 'none',
                  'covered, repeat', sum(r[6] and r[2] for r in sub),
                  sum(r[6] and r[2] and r[3] for r in sub))


if stage in ('baseline', 'all'):
    establish()

def draws():
    rng = np.random.default_rng(34832612)
    for _ in range(499):
        yield dict(zip(universe, rng.uniform(-1.5, 1.5, len(universe)).tolist()))


def table(data, schedule, screen=True):
    return {k: cells(reconstruct(k, at(k, schedule), screen)) for k in data}


def effect(entry):
    c = np.array(entry)
    if not c[1::2].all():
        return np.full(3, np.nan)
    a, b, c1, d = c[::2]/c[1::2]
    return np.array([a-b, c1-d, (c1-d) - (a-b)])


def fmt(vals):
    return ' '.join(f'{x:+.5f}' if np.isfinite(x) else 'NA' for x in vals)


def compare(name, records, keys, detail=True):
    totals = np.array([[row[k] for k in keys] for row in records]).sum(axis=1)
    observed = effect(totals[0])
    v = np.array([effect(row) for row in totals[1:]])
    ok = np.isfinite(v[:, 2])
    v = v[ok]
    n = totals[:, 1::2].sum(axis=1)
    print(name, 'T S G', fmt(observed), 'n', n[0], 'defined', len(v))
    if not len(v):
        return
    signs = int(((v[:, 0] < 0) & (v[:, 1] > 0)).sum())
    bigger = both = 'NA'
    if np.isfinite(observed[2]):
        bigger = int((v[:, 2] >= observed[2]).sum())
        both = int(((v[:, 0] <= observed[0]) & (v[:, 1] >= observed[1])).sum())
    print('  median', fmt(np.median(v, axis=0)), 'signs, G>=, both', signs, bigger, both)
    if detail:
        print('  2.5%, 97.5%', *(fmt(r) for r in np.quantile(v, [.025,.975], axis=0)))
        print('  shifted n min, median, max', n[1:].min(), int(np.median(n[1:])), n[1:].max())


def phase():
    print('OO-02 complete schedule offsets, 499')
    for label in ['may', 'dev', 'later']:
        data = panel[label]
        records = [table(data, s) for s in [zero, *draws()]]
        compare(label, records, list(data))
        for day in sorted({dates[k] for k in data}):
            compare(day, records, [k for k in data if dates[k] == day], False)


if stage in ('phase', 'all'):
    phase()

def stress():
    print('OO-03 May robustness and secondary S01 diagnostics')
    for label in ['may', 'dev', 'later']:
        data = panel[label]
        names = sorted(data)
        schedules = [zero, *draws()]
        compare(label+' no screen', [table(data, s, False) for s in schedules], names)
        compare(label+' double', [table(data, {k: 2*v for k, v in s.items()}) for s in schedules], names)
        if label == 'may':
            original = table(data, zero)
            compare('may drop 15+16', [table(data, s) for s in schedules],
                    [k for k in names if k not in bad])
            g = [effect(np.sum([original[k] for k in names if k != drop], axis=0))[2]
                 for drop in names]
            print('omit one of 17, defined, min, max', np.isfinite(g).sum(),
                  fmt([np.nanmin(g), np.nanmax(g)]))


if stage in ('stress', 'all'):
    stress()

def verify():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from oo_verify import recount
    print('OO-04 independent change indices, flags, internal gaps, parent timing')
    for j, schedule in enumerate([zero, *draws()]):
        if j not in (0, 1, 250, 499):
            continue
        for factor, screen in [(1, True), (1, False), (2, True)]:
            units = changes = 0
            for data in panel.values():
                for k, codas in data.items():
                    offsets = {v: d*factor for v, d in at(k, schedule).items()}
                    observed = reconstruct(k, offsets, screen)
                    again = recount(codas, offsets, screen)
                    assert [r[:6] for r in observed] == again, (j, k, factor, screen)
                    check_reference(data, k, observed, offsets, screen)
                    units += 1
                    changes += len(again)
            print('pass', j, factor, int(screen), units, changes)


if stage in ('verify', 'all'):
    verify()
assert stage in ('baseline','phase','stress','verify','all')
