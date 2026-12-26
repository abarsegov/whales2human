"""Partial identification of the frozen FR gain when starts may be unlisted."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat


US = 1_000_000
MODES = ('one', 'two', 'wide', 'all')


def locked(fr, root):
    a = fr['build'](root)
    digest = hashlib.sha256(''.join(','.join(map(str, map(int, r[:5])))+'\n' for r in a).encode()).hexdigest()
    assert digest == '9d81923fbc12f963c3237599fdc1669d4413db54ffeb2cb23a7524a861b4e5b6'
    tags = sorted(fr['load'](root)[0])
    w = np.zeros(len(a))
    prob = np.zeros((2,len(a)))
    for _, test, fits in fr['design'](a, 'BR'):
        w[test] = 1/(7*test.sum())
        for j,(train, target) in enumerate(fits):
            b = fr['model'](train, a[~test,4])
            prob[j,test] = fr['sigmoid'](target @ b)
    loss = ((prob-a[:,4])**2) @ w
    assert abs(w.sum()-1)<1e-12
    np.testing.assert_allclose(loss,[.05456975,.05362764],atol=6e-9,rtol=0)
    gain = loss[0]-loss[1]
    change = 2*w*(prob[1]-prob[0])
    rows = [(tags[int(r[7])],int(r[1]),float(x)) for r,x in zip(a,change) if r[4] == 0]
    print('locked gain %.10f, negatives %d' % (gain, len(rows)))
    return rows, gain, a[a[:,4]==0,6].astype(int)


def sensor(tags, pin, roots):
    entries = json.loads(pin.read_text(encoding='utf8'))
    depth = {}
    for name, expected in entries.items():
        tag = 'sw'+name[5:9]
        if tag not in tags:
            continue
        path = next(root/name for root in roots if (root/name).is_file())
        with path.open('rb') as handle:
            assert hashlib.file_digest(handle, 'sha256').hexdigest() == expected
        q = loadmat(path, squeeze_me=True, variable_names=['p','fs'])
        p = np.asarray(q['p'],dtype=float)
        fs = float(q['fs'])
        assert p.ndim == 1 and fs > 0 and (US/(2*fs)).is_integer()
        depth[tag] = (p,fs)
    assert set(depth) == tags
    print('verified tags',len(tags),'frequencies', sorted({v[1] for v in depth.values()}))
    return depth


def possible(lo, hi, data, mode):
    if mode == 'all':
        return True
    p, fs = data
    margin = US if mode=='wide' else 0
    stride = int(US/fs)
    i = (lo-margin+stride//2)//stride
    j = (hi+margin+stride//2)//stride
    if i<0 or j>=len(p):
        return True
    cut = 1 if mode=='one' else 2
    return bool(np.any((p[i:j+1] < cut) | ~np.isfinite(p[i:j+1])))


def candidates(rows, depth, mode):
    # Sweep constant-membership integer intervals [event, next event).
    events = defaultdict(lambda: defaultdict(list))
    for i,(tag,t,_) in enumerate(rows):
        events[tag][t+1].append(i)
        events[tag][t+US+1].append(i)
    choices = set()
    for tag, points in events.items():
        times = sorted(points)
        active = set()
        for j,lo in enumerate(times):
            active.symmetric_difference_update(points[lo])
            if active and possible(lo, times[j+1]-1, depth[tag], mode):
                choices.add(tuple(sorted(active)))
        assert not active
    return choices


def optimize(rows, patterns):
    # Components share no possibly flipped row. Within each, keep minimum
    # mark cost for every distinct union. Combine component frontiers.
    n = len(rows)
    connected = []
    for pattern in sorted(patterns):
        cells, choices = set(pattern), [pattern]
        while connected and max(connected[-1][0]) >= pattern[0]:
            prev, options = connected.pop()
            cells |= prev
            choices += options
        connected.append((cells, choices))
    low = np.zeros(n+1)
    high = np.zeros(n+1)
    for cells, choices in connected:
        cover = {frozenset(): 0}
        for pattern in choices:
            for hits, cost in list(cover.items()):
                new = hits.union(pattern)
                cover[new] = min(cover.get(new, n+1), cost+1)
        lo, hi = low.copy(), high.copy()
        for hits, cost in cover.items():
            if cost:
                val = sum(rows[i][2] for i in sorted(hits))
                lo[cost:] = np.minimum(lo[cost:], low[:-cost]+val)
                hi[cost:] = np.maximum(hi[cost:], high[:-cost]+val)
        low, high = lo, hi
    return low, high


def report(rows, depth, gain, mode, check):
    patterns = candidates(rows, depth, mode)
    low, high = optimize(rows, patterns)
    if check:
        test = runpy.run_path(str(Path(__file__).with_name('sr_verify.py')))['verify']
        pat, a, b = test(rows, depth, mode)
        assert pat == patterns
        np.testing.assert_allclose(a, low, atol=1e-12, rtol=0)
        np.testing.assert_allclose(b, high, atol=1e-12, rtol=0)
    free = sorted({i for pattern in patterns for i in pattern})
    cells = [rows[i][2] for i in free]
    independent = [gain+sum(fn(0,x) for x in cells) for fn in (min,max)]
    assert independent[0]-1e-12 <= low[-1]+gain <= gain <= high[-1]+gain <= independent[1]+1e-12
    print(mode, 'exposed, patterns, multi-window patterns', len(free),len(patterns),
          sum(len(z)>1 for z in patterns))
    def first(ok):
        return int(np.argmax(ok)) if ok.any() else '-'
    print('relaxed %.10f %.10f, joint %.10f %.10f, minimum for <=0 and >=.005' %
          (*independent, low[-1]+gain, high[-1]+gain), first(low+gain <= 0), first(high+gain >= .005))
    if mode == 'two':
        # Descriptive witness requested after seeing the one-mark bound.
        cases = [(gain+sum(rows[i][2] for i in pattern), pattern) for pattern in patterns]
        worst, selected = min(cases)
        assert abs(worst - gain - low[1]) < 1e-12
        print('post-score one-mark witness, tag, affected forecast count, reversing patterns',
              rows[selected[0]][0], len(selected), sum(s <= 0 for s, _ in cases))
    print('at most one %.10f %.10f, verified' % (gain+low[1],gain+high[1]), check)


def run(rows, depth, gain, step):
    assert step in ('main', 'all')
    for mode in (MODES if step == 'all' else ('one',)):
        report(rows, depth, gain, mode, step=='all')


def main():
    step = sys.argv[1]
    root, program, pin, *roots = map(Path,sys.argv[2:])
    fr = runpy.run_path(str(program))
    rows, gain, group = locked(fr, root)
    depth = sensor({v[0] for v in rows}, pin, roots)
    missing = sum(possible_missing(depth[tag], t) for tag,t,_ in rows)
    print('negative windows with unavailable pressure within extended range', missing)
    pat = candidates(rows, depth, 'one')
    hits = {i for pattern in pat for i in pattern}
    print('group negative exposed-to-depth-below-one')
    for g, name in enumerate(fr['PANEL']):
        print(name.replace(' ', '+'), int(sum(group==g)), sum(int(group[i]==g) for i in hits))
    print('one-metre exposed',len(hits),'distinct patterns',len(pat))
    if step != 'support':
        run(rows, depth, gain, step)


def possible_missing(data,t):
    p, fs = data
    stride = int(US/fs)
    i, j = [(v+stride//2)//stride for v in (t+1-US, t+2*US)]
    return int(i<0 or j>=len(p) or not np.isfinite(p[i:j+1]).all())


if __name__ == '__main__':
    main()
