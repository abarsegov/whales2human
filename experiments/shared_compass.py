"""SCJ. Continuous two-window compass geometry with a shared clock."""
import contextlib
import hashlib
import io
import itertools
from pathlib import Path
import runpy
import sys
import numpy as np

FILES = [
    'experiments/inward-heading/score.py', 'experiments/inward-heading/check.py',
    'experiments/recheck-reciprocal-range/score.py', 'experiments/nose-axis/frame.py',
    'experiments/nose-axis/stays.csv', 'experiments/inputs.sha256', 'tools/coda-pairs.csv',
    'experiments/nose-axis/axis.py', 'experiments/nose-axis/slide.py',
    'experiments/compass-repair/repair.py', 'experiments/pressure-faults/faults.py']
PIN = '2cff02446820d90553e18e3a88d23abc5298a97b35b26dea5a1b70c732bd1c54'
EPS = 1.e-8
N = 3600
angles = np.arange(N)*2*np.pi/N
U = np.stack([np.cos(angles), np.sin(angles)], axis=1)
PAD = np.pi/N


class Sources:
    def __init__(self, csv, mats):
        self.csv, self.mats = csv, mats

    def __truediv__(self, rel):
        return self.csv if rel == 'codas.csv' else self.mats/rel


def baseline(root, csv, mats):
    check = b''.join(hashlib.sha256((root/f).read_bytes()).digest() for f in sorted(FILES))
    assert hashlib.sha256(check).hexdigest() == PIN
    p = runpy.run_path(str((root/FILES[0]).resolve()))
    src = Sources(csv, mats)
    with contextlib.redirect_stdout(io.StringIO()):
        groups = list(p['pool'](src))
        rec = {k: p['record'](src, k) for k in 'ab'}
    expected = {2609: (2610, 2611, 2612), 2616: (2621,), 2629: (),
                2659: (2660, 2661, 2662, 2663), 2664: (),
                2665: (2668, 2670, 2672), 2673: (),
                2687: (2689, 2691, 2693, 2695), 2697: (2699,)}
    assert len(groups) == 9
    verified = {}
    for block, calls in groups:
        first = calls[0].lines[0]
        lines = (first,)+expected[first]
        assert [z.lines for z in calls] == [(k, k+(91 if k < 2659 else 70)) for k in lines]
        flag = p['assess'](calls, rec)[0].split()[0]
        assert flag == ('both' if len(calls) > 1 else 'missing')
        verified[first] = block, calls
    assert set(verified) == set(expected)
    print('SCJ-01 original nine anchors, 16 repeats, six both, three missing')
    return verified, rec


def bridge(rec, tag, marks, idx):
    h, depth, stays = rec
    tick = np.array([int(10*getattr(m, tag).start) for m in marks])
    lo, hi = tick[0]-59, tick[idx[1]]+200
    assert np.all(np.diff(tick) > 0) and tick[-1] <= hi
    if not (any(a*10 <= lo and hi < b*10 for a, b, _ in stays)
            and (tag != 'a' or not lo <= 64320 <= hi)
            and 0 <= lo and hi < min(len(h), len(depth))
            and np.isfinite(h[lo:hi+1]).all() and np.isfinite(depth[lo:hi+1]).all()):
        return None
    hh = h[lo:hi]
    xy = np.vstack(([0., 0.], np.cumsum(np.column_stack((np.cos(hh), np.sin(hh)))/10, axis=0)))
    z = np.array([depth[k-9:k+1].mean() for k in tick])
    q = tick[idx]-lo
    return xy[tick-lo], z, (xy[q+70]-xy[q+20])/5, (xy[q]-xy[q-50])/5


def prepare(rec, groups, anchors):
    starts = [groups[i][1] for i in anchors]
    block, second = (groups[i][0] for i in anchors)
    assert block == second
    both = sorted({m.lines: m for part in starts for m in part}.values(), key=lambda m: m.a.start)
    assert all(m.direction == 1 for m in both)
    identity = [m.lines[0] for m in both]
    idx = [identity.index(k) for k in anchors]
    t = np.array([float(m.a.start-both[0].a.start) for m in both])
    print('block', block, 'a lines', *identity, 'anchor separation %.3fs span %.3fs' % (t[idx[1]], t[-1]))
    tracks = [bridge(rec[tag], tag, both, idx) for tag in 'ab']
    if any(v is None for v in tracks):
        return None
    # Remove the same constant from all lags before converting to path units.
    lag = np.array([1.5*float(m.lag-both[0].lag) for m in both])
    membership = [{m.lines[0] for m in g} for g in starts]
    local = np.array([[any({a, b} <= group for group in membership) for b in identity] for a in identity])
    return t, lag, tracks, idx, local

def label(dot, fit, outer, margin):
    if not outer.any():
        return 'empty'
    if not fit.any():
        return '?'
    if dot[fit].min() < -EPS and dot[fit].max() > EPS:
        return 'both'
    if dot[outer].min() > margin+EPS:
        return 'in'
    if dot[outer].max() < -margin-EPS:
        return 'out'
    return '?'


def shared(q, dot):
    # Find a single constant clock intercept and two opposing witnesses.
    lo, hi = q.max(axis=1)-1.5, q.min(axis=1)+1.5
    valid = (hi-lo) > EPS
    inward = np.flatnonzero(valid & (dot > EPS))
    if not len(inward):
        return 'none found'
    for i in np.flatnonzero(valid & (dot < -EPS)):
        overlap = np.minimum(hi[i], hi[inward])-np.maximum(lo[i], lo[inward])
        if overlap.max() > EPS:
            j = inward[np.argmax(overlap)]
            c = (min(hi[i], hi[j])+max(lo[i], lo[j]))/2
            assert np.abs(q[[i, j]]-c).max() < 1.5
            return 'out %.1f in %.1f width_m %.8f' % (i/10, j/10, overlap.max())
    return 'none found'


def evaluate(block, H=10, va=.5, vb=.5, origin=0, err=1., drift=.05, split=False, verbose=False):
    t, lag, (a, b), idx, local = block
    diff = vb*b[0]-va*a[0]
    pos = H*U[:, None, :]+(diff-diff[idx[origin]])[None, :, :]
    vertical = b[1]-a[1]
    q = lag[None, :]-np.sqrt(np.sum(pos*pos, axis=2)+vertical**2)
    gaps = np.abs(t[:, None]-t[None, :])
    residual = np.abs(q[:, :, None]-q[:, None, :])-1.5*drift*gaps
    if split:
        residual = np.where(local, residual, 0.)
    required = residual.max(axis=(1, 2))/3
    fit = required < err-EPS
    outer = required <= err+2*H*PAD/3+EPS
    projections = []
    codes = []
    for k, j in enumerate(idx):
        axis = -pos[:, j, :]
        norm = np.linalg.norm(axis, axis=1)
        verdicts = []
        for z in (2, 3):
            speed = vb*b[z][k]
            dot = axis @ speed
            verdicts.append(label(dot, fit, outer, H*PAD*np.linalg.norm(speed)))
            if z == 2:
                after = dot.copy()
                projections.append(after)
            if verbose and fit.any():
                vals = np.divide(dot, norm, where=norm > EPS, out=np.full(N, np.nan))
                ids = np.flatnonzero(fit & np.isfinite(vals))
                if len(ids):
                    low, high = ids[np.argmin(vals[ids])], ids[np.argmax(vals[ids])]
                    print('early' if k == 0 else 'late', 'after' if z == 2 else 'prior',
                          verdicts[-1], 'extremes deg m/s %.1f %+.6f %.1f %+.6f' %
                          (low/10, vals[low], high/10, vals[high]))
                if z == 2:
                    print('opposite with same constant clock', shared(q, dot))
        codes.append('/'.join(verdicts))
    patterns = []
    for signs in itertools.product((-1, 1), repeat=2):
        mask = fit & (signs[0]*projections[0] > EPS) & (signs[1]*projections[1] > EPS)
        name = ''.join('I' if s == 1 else 'O' for s in signs)
        if mask.any():
            patterns.append(name)
            if verbose:
                witness = np.flatnonzero(mask)[0]
                print(name, 'grid witnesses', int(mask.sum()), 'example deg %.1f' % (witness/10))
    if verbose:
        # Check every nominal fit independently by intersecting reachable offsets in time order.
        reach = np.ones(N, bool)
        low = high = None
        for i in range(len(t)):
            if not i:
                low, high = q[:, 0]-1.5*err, q[:, 0]+1.5*err
            else:
                step = (t[i]-t[i-1])*1.5*drift
                low = np.maximum(low-step, q[:, i]-1.5*err)
                high = np.minimum(high+step, q[:, i]+1.5*err)
            reach &= low < high
        assert np.array_equal(reach, fit)
        print('nominal minimum per-lag allowance ms bounded by %.7f %.7f' %
              (max(0., required.min()-2*H*PAD/3-EPS), required.min()+EPS))
    return '%d %s %s %s' % (fit.sum(), *codes, ','.join(patterns) or '-')


def run():
    if not __debug__:
        raise RuntimeError('Run with assertions')
    groups, rec = baseline(*map(Path, sys.argv[1:]))
    for anchors in [(2609, 2616), (2687, 2697)]:
        part = prepare(rec, groups, anchors)
        if part is None:
            print('coverage stop', anchors)
            continue
        print('SCJ-02/03 joint nominal', evaluate(part, verbose=True))
        print('SCJ-04 settings: n_fit early_after/prior late_after/prior joint_after_patterns')
        for name, kw in [('reset_clock_only', dict(split=True)), ('tie_H_to_later', dict(origin=1)),
                         ('double_allowance', dict(err=2., drift=.1)), ('constant_clock', dict(drift=0.))]:
            print(name, evaluate(part, **kw))
        for h, sa, sb in itertools.product((3, 10, 30), (.25, .5, 1), (.25, .5, 1)):
            print('grid', h, sa, sb, evaluate(part, h, sa, sb))


if __name__ == '__main__':
    run()
