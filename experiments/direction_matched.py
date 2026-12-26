"""DM. Decompose effects of scoring support and estimation for T-3642."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from direction_increment import predict, prepare, sample


def losses(pred, mask, show):
    assert np.isfinite(pred[mask]).all() and ok[mask].all()
    b, c = ((pred[mask, 1:] - y[mask, None])**2).sum(0)
    difference = b-c
    print(show, int(mask.sum()), 'sum B-C and percent of B', f'{difference:+.8f}', f'{100*difference/b:+.6f}')
    return difference


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation enabled')
    x, y, ok, site, file, monday, week, day, slow = prepare(*sample(Path(sys.argv[1])))
    use = np.ones(len(y), bool)
    fixed = predict(x, y, ok, site, monday, week, use)
    past = predict(x, y, ok, site, monday, week, use, forward=True)
    clean = predict(x, y, ok, site, monday, week, ~slow)
    full = losses(fixed, ok, 'site')
    assert full > 0
    slow_part = losses(fixed, ok & slow, 'slow alone, frozen')
    no_slow = losses(fixed, ok & ~slow, 'rest frozen')
    refit = losses(clean, ok & ~slow, 'rest refit')
    np.testing.assert_allclose(slow_part + no_slow, full)
    print('slow test removal / training change', f'{-slow_part:+.8f} {refit-no_slow:+.8f}')
    supported = np.isfinite(past).all(1) & ok
    assert supported.sum() == 1153
    extra = losses(fixed, ok & ~supported, 'site only')
    same = losses(fixed, supported, 'matched site')
    later = losses(past, supported, 'matched forward')
    np.testing.assert_allclose(extra + same, full)
    print('support change / training change', f'{-extra:+.8f} {later-same:+.8f}')
    for place in sorted(set(site)):
        mask = supported & (site != place)
        losses(fixed, mask, 'site scores except '+place)
        losses(past, mask, 'forward scores except '+place)
    b, c = fixed[~ok, 1:].T
    options = np.stack([(c-v)**2 - (b-v)**2 for v in [-4, 4]])
    best = np.sort(options.max(0))[::-1]
    assert best[0] < full <= best[:2].sum()
    print('most adverse reductions, one / two rows', f'{best[0]:.8f} {best[:2].sum():.8f}')
    chosen = file[~ok]
    values = sorted([options[:, chosen == f].sum(1).max() for f in set(chosen)], reverse=True)
    totals = np.cumsum(np.maximum(0., values))
    print('one common value per recording, most adverse file / files needed',
          f'{totals[0]:.8f}', int(np.searchsorted(totals, full)+1) if totals[-1] >= full else 'unreachable')
