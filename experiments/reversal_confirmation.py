"""RC-01 to RC-04. Run beside T-3329 at 2706deaef. Never export tag rows."""
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from decimal import Decimal
import gzip
import hashlib
import io
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.io import loadmat
import pair_range as pr
import reversal_transfer as rt

DAYS = tuple(rt.OFFSET)
CACHE_PIN = '67c53d850e775ef1b0c1bff77d2eb1320693550059e60744b0c4e3e79a385526'


@dataclass(frozen=True)
class Tick:
    key: tuple
    base: int
    now: int
    old: int
    brake: int
    turning: int
    y: int
    own: int

    @property
    def day(self):
        return self.key[0][:3]

    def changed(self, cue='now', guard=True):
        return bool(self.base == 25 and getattr(self, cue) and (not guard or not self.turning))


def clicks(path):
    # Optional restricted local cache. Raw input is checked by the original reader.
    if path.suffix != '.gz':
        with redirect_stdout(io.StringIO()):
            return rt.read(path)
    raw = gzip.decompress(path.read_bytes())
    assert hashlib.sha256(raw).hexdigest() == CACHE_PIN
    labels = {f'"{name}"'.encode(): tag for tag, name in pr.S06.items()}
    marks = defaultdict(list)
    for line in raw.splitlines():
        _, time, label, _ = line.split()
        marks[labels[label]].append(round(Decimal(time.decode())*rt.NS))
    return {tag: np.unique(times) for tag, times in marks.items()}


def depths(directory):
    result = {}
    for tag, name in pr.S06.items():
        path = directory / (name+'prh10.mat')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pr.HASHES['S06/'+path.name]
        m = loadmat(path, squeeze_me=True, variable_names=['fs','p'])
        assert m['fs'] == 10 and m['p'].ndim == 1
        p = m['p'].astype(float)
        result[tag] = p[:pr.STOP[tag]*10] if tag in pr.STOP else p
    return result


def sample(marks, depth, offset):
    with redirect_stdout(io.StringIO()):
        raw = rt.sample(marks, depth, offset, False)
    assert len(raw) == {-2:840, 0:836, 2:865}[offset]
    result = {}
    for key, (base, a, old, brake, turn, y) in raw.items():
        b, t = key
        ts = marks[b]
        end = np.searchsorted(ts, t*rt.NS, side='right')
        dt = np.diff(ts[end-11:end])
        own = int(10*np.median(dt[5:]) <= 9*np.median(dt[:5]))
        assert base == (.25 if own or brake else .10)
        k = rt.sensor(b, t*100, True)//10
        p = depth[b]
        assert turn == int((p[k]-p[k-50])*(p[k]-p[k-300]) < 0)
        result[key] = Tick(key, round(100*base), a, old, brake, turn, y, own)
    return result


def days(rows):
    groups = {d: [r for r in rows if r.day == d] for d in DAYS}
    assert all(groups.values())
    return groups


def loss(r, change):
    return (r.base + 15*int(change) - 100*r.y)**2


def count(rows):
    return len(rows), sum(r.y for r in rows)


def baseline(samples):
    print('offset date n reversals | new warnings hits | existing warnings hits')
    for offset, data in samples.items():
        rows = list(data.values())
        splits = days(rows)
        for d, group in [*splits.items(), ('all', rows)]:
            new, already = (count([r for r in group if r.now and r.base == p]) for p in (10,25))
            print(offset, d, *count(group), *new, *already)
        scores = [mean(mean(loss(r, fn(r)) for r in group)/10000 for group in splits.values())
                  for fn in (lambda r: False, lambda r: r.now, lambda r: r.old)]
        print('history original stale', *(f'{v:.8f}' for v in scores))
        if offset == 0:
            assert new == (50,4) and already == (10,5)
            assert [round(v,6) for v in scores] == [.129746,.131322,.129783]


def compare(rows, guard=True):
    print('guard',guard,'date n | current changes hits | stale changes hits | gain vs B vs stale')
    results = []
    for d, part in days(rows).items():
        gains = []
        counts = []
        for cue in ('now','old'):
            changed = [r for r in part if r.changed(cue, guard)]
            m, h = count(changed)
            counts.extend([m, h])
            saving = sum(loss(r,False)-loss(r,r.changed(cue,guard)) for r in part)
            assert saving == 2025*h-975*(m-h)
            gains.append(saving/(10000*len(part)))
        results.append((gains[0],gains[0]-gains[1]))
        print(d, len(part), *counts, *(f'{v:+.9f}' for v in results[-1]))
    for j, label in enumerate(['all', *DAYS]):
        subset = [g for k,g in enumerate(results,1) if j != k]
        print('omit' if j else 'mean',label, *(f'{mean(v):+.9f}' for v in zip(*subset)))
    return mean(g[0] for g in results)


def matched(rows, strict):
    strata = defaultdict(list)
    for r in rows:
        if r.turning or r.base != 25:
            continue
        strata[(r.key[0],r.brake,r.own if strict else '*')].append(r)
    print('match',strict,'tag brake own current hits | other hits | rate difference')
    support, effects, missing = set(), [], []
    for key, group in sorted(strata.items()):
        treated = [r for r in group if r.now]
        if not treated:
            continue
        controls = [r for r in group if not r.now]
        m,h = count(treated)
        n,c = count(controls)
        if n:
            support.add(key[0][:3])
            diff = h/m-c/n
            effects.extend([diff]*m)
        else:
            missing.extend(treated)
        print(*key,m,h,n,c,f'{diff:+.8f}' if n else 'NA')
    print('matched dates', len(support), 'changes',len(effects),
          'unmatched changes hits',*count(missing),
          'weighted difference', f'{mean(effects):+.8f}' if effects else 'NA')


def stress(samples):
    for offset in (-2,2):
        print('offset',offset)
        rows = list(samples[offset].values())
        compare(rows, False)
        compare(rows)
        matched(rows, True)
    keys = set.intersection(*(set(data) for data in samples.values()))
    stable = []
    for k in sorted(keys):
        other = [q[k] for q in samples.values()]
        assert len({(r.base,r.own,r.brake,r.turning,r.y) for r in other}) == 1
        if len({r.now for r in other}) == 1:
            stable.append(samples[0][k])
    changes = [r for r in stable if r.changed()]
    print('common keys',len(keys),'same A',len(stable),'changed hits misses',
          *count(changes),sum(1-r.y for r in changes))
    print('stable sample, stale shown at nominal only')
    compare(stable)
    source = days(list(samples[0].values()))
    deltas = [((2025 if r.y else -975)/(10000*len(group)*len(source)))
              for group in source.values() for r in group if r.changed()]
    without = [sum(deltas)-v for v in deltas]
    print('nominal, revert one forecast, n min max',len(deltas),
          f'{min(without):+.9f}',f'{max(without):+.9f}')


if __name__ == '__main__':
    table, root, mode = sys.argv[1:]
    marks = clicks(Path(table))
    assert sum(map(len, marks.values())) == 225059
    pressure = depths(Path(root))
    data = {s:sample(marks,pressure,s) for s in (-2,0,2)}
    nominal = list(data[0].values())
    if mode == 'baseline':
        baseline(data)
    elif mode == 'confirmation':
        compare(nominal, False)
        compare(nominal)
    elif mode == 'matching':
        matched(nominal, False)
        matched(nominal, True)
    elif mode == 'stress':
        stress(data)
    else:
        raise ValueError(mode)
