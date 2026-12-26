"""S20. Apply sealed unsupervised axes, lock decisions, then score."""
import csv
import json
import sys
import time
from pathlib import Path
from statistics import median
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s20_fit import AXES, FIT, CACHE, SCORE, CASES, VIEWS, require, source, sha
import s12_score as base

ARMS = ('H', 'HR', 'D', 'DR', 'P')
TRACKS, PICKS, TABLE, RESULT = [ROOT/f's20-{name}' for name in
                               ('tracks.npz', 'choices.json', 'table.csv', 'ledger.json')]


def verify():
    stamp = json.loads((CACHE/'s20.json').read_text())
    fit = json.loads(FIT.read_text())
    require(sha(AXES) == fit['axes'] and sha(FIT) == stamp['fit'] and
            sha(CACHE/'complete.json') == stamp['manifest'], 'sealed files')
    require(source(ROOT/'s20_fit.py') == fit['code'] and
            source(ROOT/'s20_collect.py') == stamp['code'] and
            source(ROOT/'s20_source.py') == stamp['generator'] and
            source(ROOT/'s12_score.py') == SCORE, 'script drift')
    # Reuse S12's archive, crop, uniqueness and generator invariant checks.
    base.CACHE = CACHE
    paths, ids, maxima = base.verify()
    return paths, ids, maxima, fit['seconds']


def detect(z):
    valid = float(z @ z) > 1e-12
    pred = base.bits(z >= 0) if valid else '1'*40
    cuts = len(base.edges(pred))
    kurt = float(np.mean(z**4)/np.mean(z*z)**2) if valid else 0.
    return dict(valid=int(valid), bits=pred, cuts=cuts, kurtosis=kurt,
                called=int(valid and kurt <= 1.5 and 3 <= cuts <= 12))


def seal(paths):
    with np.load(AXES, allow_pickle=False) as f:
        axes = {a:f[a] for a in ARMS[:-1]}
    tracks = {a:np.empty((24, len(CASES), 40)) for a in ARMS}
    rows = []
    for i in range(24):
        for j, c in enumerate(CASES):
            with np.load(paths[i,c], allow_pickle=False) as data:
                for a in ARMS:
                    x = data[a[0]].astype(np.float64)
                    x -= x.mean(axis=0)
                    z = x[:, 0] if a == 'P' else x @ axes[a]
                    require(z.shape == (40,) and np.isfinite(z).all(), 'projection')
                    tracks[a][i, j] = z
                    rows.append(dict(draw=i, case=c, arm=a, **detect(z)))
    require(len(rows) == 1080, 'proposal coverage')
    with TRACKS.open('xb') as f:
        np.savez(f, **tracks)
    with PICKS.open('x', encoding='utf8') as f:
        json.dump(rows, f, indent=1, allow_nan=False)
    return sha(TRACKS), sha(PICKS)


def correlation(x, y):
    if min(x@x, y@y) <= 1e-12:
        return 0.
    return float(np.corrcoef(x, y)[0, 1])


def score(sealed, ids):
    require(sealed == (sha(TRACKS), sha(PICKS)), 'decision lock')
    import s20_source as src
    with np.load(TRACKS, allow_pickle=False) as f:
        tracks = {a:f[a] for a in ARMS}
    rows = json.loads(PICKS.read_text())
    truth = {}
    for i in range(24):
        ref = src.record(i, 'binary')
        require(ref['matched'] == ids[i], 'wrong draw')
        truth[i] = base.bits(ref['labels'] > 0)
        require(truth[i].count('1') == 20 and len(base.edges(truth[i])) in (7,8), 'binary truth')
    g = {}
    for row in rows:
        a, i, c = row['arm'], row['draw'], row['case']
        j = CASES.index(c)
        row.update(r=correlation(tracks[a][i,j], tracks['P'][i,j]),
                   accuracy='', f1='', oriented='', recovery='', transfer='')
        g[i,c,a] = row
        if c.startswith('binary'):
            acc, f1, sign = base.match(row['bits'], truth[i])
            row.update(accuracy=acc, f1=f1, oriented=sign,
                       recovery=int(row['called'] and acc >= .90 and f1 >= .80))
            if i%2:
                prev = g[i-1,c,a]
                prev['transfer'] = row['transfer'] = int(prev['recovery'] and row['recovery']
                                                         and prev['oriented'] == sign)
    return rows, g


def summarize(g):
    # S12 summary is unchanged for the regime and saturated gates.
    base.ARMS = ARMS
    summary = base.summarize(g)
    for a, s in summary.items():
        signs = {}
        tracking = None
        if a in ('H','D'):
            for sign, name in ((1, 'plus'), (-1, 'minus')):
                counts = {}
                for c in CASES:
                    pairs = [(sign*g[i,c,a]['r'], abs(g[i,c,a+'R']['r'])) for i in range(24)]
                    counts[c] = sum(t >= .5 and t-u >= .2 for t,u in pairs)
                signs[name] = counts
            tracking = any(all(d[c] >= 20 for c in CASES if c != 'noise') for d in signs.values())
        s.update(tracking=tracking, signs=signs,
                 median_r={c:median(g[i,c,a]['r'] for i in range(24)) for c in CASES},
                 recovered_all=sum(all(g[i,'binary'+v,a]['recovery'] for v in VIEWS)
                                   for i in range(24)),
                 phase_any=sum(any(g[i,'phase'+v,a]['called'] for v in VIEWS) for i in range(24)))
    return summary


def main():
    start = time.monotonic()
    require(not any(p.exists() for p in (TRACKS, PICKS, TABLE, RESULT)), 'overwriting results')
    paths, ids, maxima, fit_time = verify()
    test = np.tile(np.repeat([1.,-1.], 5), 4)
    require(detect(test)['called'] and not detect(np.zeros(40))['called'] and
            not detect(np.tile([1.,-1.], 20))['called'], 'decision self-test')
    sealed = seal(paths)
    print('Tracks and proposals sealed', *sealed, flush=True)
    rows, g = score(sealed, ids)
    summary = summarize(g)
    with TABLE.open('x', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    elapsed = time.monotonic() - start
    size = sum(p.stat().st_size for p in (*CACHE.iterdir(), TRACKS, PICKS, TABLE, AXES, FIT))
    require(elapsed + fit_time < 900 and size < 511*2**20, 'budget')
    record = dict(code=source(Path(__file__)), summary=summary, seal=sealed, errors=maxima,
                  seconds=elapsed, size=size, table=sha(TABLE), axes=sha(AXES))
    with RESULT.open('x', encoding='utf8') as f:
        json.dump(record, f, indent=2, allow_nan=False)
    print('Recorded decisions for', len(rows), 'rows')


if __name__ == '__main__':
    with threadpool_limits(limits=1), np.errstate(over='raise', invalid='raise', divide='raise'):
        main()
