"""LB-01. Reanalyse the corrected T-1667 depth intervals, keeping all 999 shifts."""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[k] = '1'

from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np
from scipy.stats import binom, norm

PIN = '919c3f4e089c5614cd8f88d2d15cb638f74811de'
BLOBS = {
    'own.json': 'b6ef9fff2aaa58a8b46aec51f3f15e017cc74446',
    'listener_map.py': '1e85c067158f3ffadf8c590456dd778f2ee61abb',
    'gap.py': '8f5947b793981a8ee3decb174dd979bf84396ffc',
    'data.py': '2a17d21b1ef1940fe4159f50338424b8a5196fda',
    'inputs.sha256': '45e8fe8179f88ee5b77cdede06cbee25e853634a',
    'output.txt': 'ade84ea29f940ca105a891e22a0e1cfeb3fe3147',
}


def checked(root):
    for name, expected in BLOBS.items():
        data = (root/name).read_bytes().replace(b'\r\n', b'\n')
        blob = b'blob ' + str(len(data)).encode() + b'\0' + data
        assert hashlib.sha1(blob).hexdigest() == expected, name
    sys.path.insert(0, str(root.resolve()))
    import gap
    m = gap.listener_map
    assert m.logistic is gap.logistic and m.Whale.__init__ is gap.held
    for module in (gap, m, m.d):
        assert Path(module.__file__).resolve() == root.resolve()/(module.__name__+'.py')
    return m


def score(m, clall, retag, folders):
    # With several local S06 folders, only resolve the file locations.
    # data.py verifies every file against the published manifest.
    if len(folders) > 1:
        def locate(_, name):
            return next(p/name for p in folders if (p/name).is_file())
        m.d.os = SimpleNamespace(path=SimpleNamespace(join=locate))
    m.load(folders[0], clall, retag)
    assert len(m.d.known()) == 15 and m.DRAWS == 999
    print('verified 13 S06 files, retag and clall')
    print('depth rows', sum(len(v['y']) for v in m.G['L'][2].values()))
    real = np.array([m.cells(q, None)[:2] for q in range(5)])
    with ThreadPoolExecutor(3) as pool:
        null = m.table(pool)
    assert null.shape == (999, 5, 2, 9) and real.shape == (5, 2, 9)
    assert np.isfinite(null).all() and np.isfinite(real).all()
    return real, null


def compare_printed(root, m, b, se):
    text = (root/'output.txt').read_text(encoding='utf-8')
    block = text.split('$ gap.py listener_map S06 clall.txt retag.csv\n')[1]
    for q, move in enumerate(m.MOVES[2:]):
        page = block.split('\n' + move + '\n')[1].splitlines()
        for c, cue in enumerate(m.d.CUES):
            lo, hi = b[q,c] - 1.96*se[q,c], b[q,c] + 1.96*se[q,c]
            start = f'   {cue:27s} {b[q,c]:+6.1f} m ({lo:+6.1f} to {hi:+6.1f})'
            label = '10 m either way excluded' if max(-lo,hi) < 10 else 'open'
            assert page[c].startswith(start) and page[c].endswith(label), (page[c], start)
    print('all 27 printed estimates, endpoints and labels agree')


def count_check(b, se, slides):
    lower, upper = (b-10)/se, (b+10)/se
    empirical = (1 + np.maximum((slides <= lower).sum(0),
                                (slides >= upper).sum(0)))/1000
    gaussian = norm.cdf((np.abs(b)-10)/se)
    vals = []
    for name, p in [('slides',empirical), ('normal',gaussian)]:
        p24 = np.sort(p.ravel())[23]
        ans = min(1., 4*p24)
        print(name, '24th p %.7f partial conjunction %.7f' % (p24, ans))
        vals.append(ans)
    return vals


def analyse(root, m, real, null):
    b, se, z, _, map_p, _ = m.summary(real, null)
    print('map p %.4f' % map_p)
    assert abs(map_p - .036) < 1e-10
    b, se = b[2:], se[2:]
    assert np.all(se > 0)
    compare_printed(root, m, b, se)
    scores = null[:,:,0] / np.sqrt(null[:,:,1]+1e-9)
    err = (scores - scores.mean(0))/scores.std(0)
    ordered = np.sort(np.max(np.abs(err[:,2:]), axis=(1,2)))
    full = np.sort(np.max(np.abs(err), axis=(1,2)))
    cut = ordered[949]
    qlow, qhi = binom.ppf([.025,.975], 999, .95).astype(int)
    print('Monte Carlo limits use sorted ranks', qlow, qhi+1)
    limits = {}
    for name, factor in [('individual',1.96), ('joint27',cut), ('joint45',full[949]),
                         ('Bonferroni27',norm.isf(.025/27)),
                         ('lowerMC',ordered[qlow-1]), ('upperMC',ordered[qhi])]:
        width = np.abs(b) + factor*se
        limits[name] = width
        ok = width < 10
        print('%s multiplier %.5f count %d by outcome' % (name, factor, ok.sum()),
              ok.sum(1).tolist())
    assert (limits['individual'] < 10).sum() == 24
    print('largest absolute endpoint in metres, estimates then limits')
    print('per movement: cue, b, se, individual, joint27, joint45, Bonf27, lowMC, highMC')
    for q, move in enumerate(m.MOVES[2:]):
        print(move)
        for j, cue in enumerate(m.d.CUES):
            label = 'lost' if limits['individual'][q,j] < 10 <= limits['joint27'][q,j] else ''
            print('%-28s' % cue, ' '.join('%8.4f' % x for x in
                  [b[q,j], se[q,j], *(v[q,j] for v in limits.values())]) + (' '+label if label else ''))
    for j, cue in enumerate(m.d.CUES):
        print(cue, 'three outcomes joint27 max %.4f' % max(limits['joint27'][:,j]))
    probs = count_check(b, se, err[:,2:])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from check_bounds import verify
    # Synthetic calibration of both boundary tests in physical units.
    # 10 errors on either side reach 12 m, all others are within 10 m.
    sim = np.zeros_like(null)
    sim[:,:,1] = 1
    sim[:10,:,0] = -12
    sim[10:20,:,0] = 12
    sim[20:509,:,0] = -7
    sim[509:998,:,0] = 7
    assert abs(verify(sim[-1], sim)[2] - 4*11/1000) < 1e-10
    a = np.array([cut, (limits['joint27']<10).sum(), *probs])
    other = verify(real, null)
    assert np.allclose(a, other, atol=1e-8, rtol=0), (a, other)
    print('independent check passed for cutoff, count and both count tests')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) < 5:
        raise ValueError('requires assertions and arguments: source clall.txt retag.csv S06 [other S06 directories]')
    root, clall, retag, *folders = map(Path, sys.argv[1:])
    module = checked(root)
    analyse(root, module, *score(module, clall, retag, folders))
