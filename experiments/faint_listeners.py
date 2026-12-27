"""Audit the population behind the T-3944 onset estimates. Python 3.12+, stdlib."""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from math import isfinite, nan
from pathlib import Path
from random import Random
import csv
import gzip
import sys

ROOT = Path(__file__).resolve().parent / 'turn-to-starter' / 'results'
HALVES = ('even', 'odd')
DRAWS = 20000


def table(name, trace):
    path = ROOT / name
    if trace:
        print(name, sha256(path.read_bytes()).hexdigest())
    with (gzip.open if name.endswith('.gz') else open)(path, 'rt', newline='') as f:
        return list(csv.DictReader(f))


def key(row):
    return row['recording'], round(Decimal(row['begin']), 2)


def indexed(seq):
    out = {}
    for r in seq:
        k = key(r)
        assert k not in out, k
        out[k] = r
    return out


def detected(r):
    return float(r['score']) >= 3.6 and float(r['off']) <= 5


def week(name):
    return (date(int(name[:4]), int(name[4:6]), int(name[6:8])) - date(1970, 1, 1)).days // 7


def read(half, trace=False):
    def load(name):
        return table(f'{half}/{name}.csv.gz', trace)

    marks = table('marks.csv', trace and half == 'even')
    assert {r['weeks'] for r in marks} == set(HALVES)
    m = indexed(r for r in marks if r['weeks'] == half)
    g = indexed(r for r in load('beginnings') if int(r['turned']) == 0)
    a = indexed(load('rhythm'))
    assert g.keys() == m.keys() == a.keys()
    sides = defaultdict(dict)
    for r in load('near'):
        k, d = key(r), int(r['degrees'])
        assert k in m and d not in sides[k] and abs(d) in (12, 16, 20, 30)
        if abs(d) in (12, 16):
            sides[k][d] = int(detected(r))
    rows = []
    for k, obs in sorted(m.items()):
        w = week(k[0])
        assert w % 2 == HALVES.index(half)
        h, t, v = int(detected(g[k])), int(obs['listeners']), a[k]
        assert t >= 0 and t == int(g[k]['listeners'])
        assert obs['faint_train_before'] == ('yes' if h else 'no')
        assert float(obs['score']) == float(g[k]['score'])
        assert float(obs['degrees_off']) == float(g[k]['off'])
        assert obs['rhythm_goes_on'] == {'1': 'yes', '-1': 'no', '0': 'unclear', '': ''}[v['rhythm']]
        ok = int(h and bool(v['rhythm']) and bool(v['swapped']))
        cut = int(bool(v['later']))
        complete = ok * cut
        x, s = (int(v['rhythm']), float(v['swapped'])) if ok else (0, 0.)
        l = int(v['later']) if cut else 0
        assert -1 <= s <= 1 and x in (-1, 0, 1) and l in (-1, 0, 1)
        bg = sides[k]
        rows.append((w, t, (1, h, ok, x, s, cut, l, len(bg), sum(bg.values()),
                            complete, x*complete, s*complete, l*complete, int(not bg))))
    return rows


def total(parts):
    return tuple(map(sum, zip(*parts)))


def divide(num, den):
    return num / den if den > 0 else nan


def stats(v):
    n, h, r, X, S, c, L, y, z, *_ = v
    f, x, s, l, b = (divide(h, n), divide(X, r), divide(S, r), divide(L, c), divide(z, y))
    q = divide(x - s, l - s)
    return f*q, divide(f - b, 1 - b), f, x, s, l, b, q


def support(half):
    rows = read(half, True)
    v = total(a for w, t, a in rows)
    n, h, r, _, _, c, _, y, z, *_ = v
    R, D, f, x, s, l, b, q = stats(v)
    assert (n, h, r, y, round(100*R), round(100*D), round(100*q)) == {
        'even': (841, 468, 362, 2565, 42, 48, 75),
        'odd': (431, 240, 198, 1394, 45, 48, 81)}[half]
    print(half, 'weeks', len({w for w, t, a in rows}), 'starts', n, 'hits', h,
          'paired rhythm', r, 'cut', c, 'sides hit/all', z, y, 'starts without sides', v[-1])
    print(f'all R={R:.6%} D={D:.6%} q={q:.6%} f={f:.6%} x={x:.6f} s={s:.6f} l={l:.6f} b={b:.6f}')
    for j in (True, False):
        vals = total(a for w, t, a in rows if bool(t) == j)
        print('tracked' if j else 'none', 'starts, hits, readable, cut, sides, joint, no sides',
              *(vals[k] for k in (0, 1, 2, 5, 7, 9, 13)))
    print('unique keys and all label checks passed')


def blocks(rows):
    out = {}
    for w in sorted({k for k, _, _ in rows}):
        week_rows = [(t, v) for k, t, v in rows if k == w]
        zero = tuple(0 for _ in week_rows[0][1])
        out[w] = tuple(total([zero] + [v for t, v in week_rows if bool(t) == g])
                       for g in (False, True))
    return out


def compare(draw):
    none, tracked = (total(items) for items in zip(*draw))
    overall = total((none, tracked))
    if min(tracked[0], overall[0]) == 0:
        return nan, nan
    return tuple(t - p for t, p in zip(stats(tracked)[:2], stats(overall)[:2]))


def percentile(ordered, p):
    if not ordered:
        return nan
    q = (len(ordered) - 1) * p
    i = int(q)
    return ordered[i] + (q-i) * (ordered[min(i+1, len(ordered)-1)] - ordered[i])


def paired(half):
    rows = read(half)
    data = blocks(rows)
    wk = list(data.values())
    print(half, len(wk), 'weeks')
    for group in ('all', 'tracked', 'none'):
        v = total(a for _, t, a in rows if group == 'all' or bool(t) == (group == 'tracked'))
        R, D, f, x, s, l, b, q = stats(v)
        print(f'{group:7} n={v[0]} hits={v[1]} read={v[2]} cut={v[5]} sides={v[8]}/{v[7]} '
              f'f={f:.6f} x={x:+.6f} s={s:+.6f} l={l:+.6f} b={b:.6f} '
              f'q={q:.6f} R={R:.6%} D={D:.6%}')
    rnd = Random(3944 + HALVES.index(half))
    gaps = [compare([rnd.choice(wk) for _ in wk]) for _ in range(DRAWS)]
    for j, (label, point) in enumerate(zip(('R', 'D'), compare(wk))):
        valid = sorted(g[j] for g in gaps if isfinite(g[j]))
        lo, hi = (percentile(valid, p) for p in (.0125, .9875))
        print(f'{label} tracked minus all pp {100*point:+.6f} '
              f'97.5% [{100*lo:+.6f}, {100*hi:+.6f}] invalid {DRAWS-len(valid)}/{DRAWS}')


def envelope(v):
    n, h, r, *_ = v
    q = stats(v)[-1]
    if not 0 <= q <= 1:
        return nan, nan
    return r*q/n, (r*q + h-r)/n


def challenge(half):
    rows = read(half)
    data = blocks(rows)
    print(half, 'tracked minus all, each week omitted (pp)')
    gaps = []
    for w in data:
        R, D = compare([v for k, v in data.items() if k != w])
        gaps.append((R, D))
        print(f'{w} {100*R:+.5f} {100*D:+.5f}')
    for name, vals in zip(('R', 'D'), zip(*gaps)):
        good = [x for x in vals if isfinite(x)]
        print(f'{name} range [{100*min(good):+.5f}, {100*max(good):+.5f}] pp '
              f'nonnegative {sum(x >= 0 for x in good)} invalid {len(vals)-len(good)}')

    all_v = total(v for w, t, v in rows)
    tt = total(v for w, t, v in rows if t)
    nn = total(v for w, t, v in rows if not t)
    pair = total(tuple(t*a for a in v) for w, t, v in rows if t)
    pr, pd = stats(pair)[:2]
    print(f'per neighbour weight n={pair[0]} R={pr:.6%} D={pd:.6%}')
    _, _, _, _, _, al, ab, aq = stats(all_v)
    R, _, f, x, s, *_ = stats(tt)
    print(f'tracked at overall corrections R={f*aq:.6%} D={divide(f-ab, 1-ab):.6%}')
    print(f'tracked at overall cut only R={f*divide(x-s, al-s):.6%}')
    for name, v in (('all', all_v), ('tracked', tt), ('none', nn)):
        count, X, S, L = v[9:13]
        same_set = v[1]/v[0]*divide(X-S, L-S)
        lo, hi = envelope(v)
        print(f'{name} joint calibration n={count} R={same_set:.6%} '
              f'unreadable extremes [{lo:.6%}, {hi:.6%}] hit cap={v[1]/v[0]:.6%}')
    p = tt[0] / all_v[0]
    tlo, thi = envelope(tt)
    nlo, nhi = envelope(nn)
    mix = p*R + (1-p)*stats(nn)[0]
    print(f'stratified R={mix:.6%} tracked minus stratified '
          f'[{100*(1-p)*(tlo-nhi):+.6f}, {100*(1-p)*(thi-nlo):+.6f}] pp')


if __name__ == '__main__':
    modes = {'support': support, 'paired': paired, 'challenge': challenge}
    if len(sys.argv) != 2 or sys.argv[1] not in modes:
        sys.exit('choose support, paired or challenge')
    for half in HALVES:
        modes[sys.argv[1]](half)
