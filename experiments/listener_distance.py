"""LB-02. Directional displacement versus finishing nearer a reference depth."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_bounds as lb
import numpy as np

SELECTED = [5,4]  # pause in clicks, stopped clicking in the five-minute window


def build(m, shift, validate=False):
    g = m.G
    dates = sorted({tag[:8] for tag in m.d.ADD})
    pieces = [[] for _ in dates]
    for listener, traj in sorted(g['L'][4].items()):
        for caller in sorted(g['cue']):
            if caller == listener or caller[:8] != listener[:8]:
                continue
            b, a = g['W'][listener], g['W'][caller]
            time = traj['t']
            k = time + b.t0 - a.t0 + (0 if shift is None else shift[caller])
            ix = np.flatnonzero((k >= 330) & (k < len(a.z)))
            idx = k[ix]
            ix = ix[(a.z[idx] >= 200) & g['fine'][caller][idx] &
                    np.isfinite(a.doing[idx]).all(axis=1)]
            key = k[ix]
            d = a.z[key] - b.z[time[ix]]
            y = traj['y'][ix]
            h = traj['p'][ix]
            w = traj['w'][ix]
            x = g['cue'][caller][key]
            controls = a.doing[key]
            side = np.sign(d)
            signed = side * (y - h)
            distance = abs(d-h) - abs(d-y)
            if validate:
                over = np.maximum(0, side*y - abs(d))
                predicted_over = np.maximum(0, side*h - abs(d))
                adj = np.where(side == 0, abs(h) - abs(y), -2*(over - predicted_over))
                assert np.allclose(signed + adj, distance, atol=1e-8, rtol=0)
                assert np.allclose(signed*w, side*traj['r'][ix], atol=1e-10, rtol=0)
                assert np.allclose(y, b.z[time[ix]+60] - b.z[time[ix]])
            pieces[dates.index(caller[:8])].append(
                np.column_stack([x, controls, w, signed, distance, d, y, h]))
    return [np.concatenate(part) for part in pieces]


def row_check(days):
    print('pair-time rows, active dates, depth ties, measured beyond, projected beyond,')
    print('initially directed displacement ending farther, opposite signs of improvements')
    for name, cue in [('all',None), ('pause',5), ('stopped5',4)]:
        x = [day if cue is None else day[day[:,cue] > 0] for day in days]
        signed, distance, d, y, h = np.concatenate(x)[:,-5:].T
        s = np.sign(d)
        print(name, len(y), sum(bool(len(a)) for a in x), sum(d == 0),
              sum(s*y > abs(d)), sum(s*h > abs(d)),
              sum((s*y > 0) & (abs(d-y) > abs(d))),
              sum((signed * distance < 0) & (np.minimum(abs(signed),abs(distance)) > 1e-9)))


def moments(data):
    # Columns 0..8 are X, residualized on intercept and 5 caller controls N.
    x, n = data[:,:9], np.column_stack([np.ones(len(data)), data[:,9:-6]])
    assert n.shape[1] == 6
    w = data[:,-6]
    v = np.column_stack([n,x,data[:,-5:-3]])
    return v.T @ (w[:,None] * v)


def scores(parts):
    # Weighted moments by date permit six omissions without six full joins.
    daily = np.array([moments(d) for d in parts])
    total = daily.sum(0)
    arrays = np.concatenate([total[None], total - daily])
    nn = arrays[:,:6,:6]
    nx = arrays[:,:6,6:15]
    ny = arrays[:,:6,15:]
    xy = arrays[:,6:15,15:]
    xx = np.diagonal(arrays[:,6:15,6:15], axis1=1, axis2=2)
    ridge = nn + np.eye(6)*1e-6
    c = np.linalg.solve(ridge,nx)
    slope = np.linalg.solve(ridge,ny)
    ct = c.transpose(0,2,1)
    u = xy - ct @ ny - nx.transpose(0,2,1) @ slope + ct @ nn @ slope
    v = xx - (c * (2*nx - nn @ c)).sum(axis=1)
    assert v.min() >= -1e-8
    return np.stack([u.transpose(0,2,1), np.repeat(v[:,None,:], 2, axis=1)], axis=2)


def one(m, seed):
    shift = None if seed is None else m.slide(np.random.default_rng([1,seed]))
    check = seed in (None, 0, 17, 223, 500, 998)
    parts = build(m, shift, check)
    a = scores(parts)
    if seed is None:
        row_check(parts)
    if check:
        u, v, counts = m.cells(4, shift)
        assert np.allclose(a[0,0], [u,v], rtol=1e-7, atol=1e-8)
        assert np.array_equal(np.concatenate(parts)[:,:9].sum(0), counts)
        for i, day in enumerate(sorted({t[:8] for t in m.d.ADD})):
            left = {t[:8] for t in m.d.ADD} - {day}
            u, v, _ = m.cells(4, shift, days=left)
            assert np.allclose(a[i+1,0], [u,v], rtol=1e-7, atol=1e-8)
    base = np.array([m.cells(q, shift)[:2] for q in [2,3]])
    return a, base


def errors(null):
    z = null[:,:,0] / np.sqrt(null[:,:,1] + 1e-9)
    assert z.std(0).min() > 0
    return (z - z.mean(0)) / z.std(0)


def sweep(m, real, null, tag):
    b, se, z, p, _, _ = m.summary(real, null)
    maximum = np.max(abs(errors(null)), axis=(1,2))
    critical = np.sort(maximum)[949]
    prob = (1 + sum(maximum >= abs(z).max())) / 1000
    n = (abs(b) + critical*se < 10).sum()
    print(tag, 'max tail %.4f, multiplier %.5f, inside 10 m' % (prob,critical), n)
    return b, se, critical, n


def main(root, clall, retag, *folders):
    if not __debug__:
        raise ValueError('assertions required')
    m = lb.checked(root)
    if len(folders) > 1:
        def locate(_, name):
            return next(p/name for p in folders if (p/name).is_file())
        m.d.os = lb.SimpleNamespace(path=lb.SimpleNamespace(join=locate))
    m.load(folders[0], clall, retag)
    real, base = one(m, None)
    with lb.ThreadPoolExecutor(3) as ex:
        sampled = list(ex.map(lambda seed: one(m, seed), range(999)))
    null, others = (np.array(v) for v in zip(*sampled))
    print('matched original direction scores with and without each date at actual and five slides')
    targets = []
    for k, label in enumerate(['direction','distance']):
        r, n = real[0,k:k+1], null[:,0,k:k+1]
        b, se, z, _ = sweep(m, r, n, label+' nine')
        print('within 10 m at 1.96:', int((abs(b) + 1.96*se < 10).sum()))
        print('cue, estimate, SE, individual limits, simultaneous nine limits')
        for cue, v, s in zip(m.d.CUES, b[0], se[0]):
            print('%-28s' % cue, ' '.join('%+.4f' % t for t in
                  [v,s,v-1.96*s,v+1.96*s,v-z*s,v+z*s]))
        _, _, _, count = sweep(m, np.concatenate([base,r]), np.concatenate([others,n],axis=1),
                               label+' 27')
        if k == 0:
            assert count == 16
        targets.append(b[0,SELECTED])
    print('pause and five-minute stop, full and with each date omitted from scoring')
    passed = (targets[0] > 0) & (targets[1] >= targets[0]/2) & (targets[1] > 0)
    print('full', *['%+.4f' % x for x in targets[1]])
    for i, day in enumerate(sorted({t[:8] for t in m.d.ADD})):
        r, n = real[i+1,1:2], null[:,i+1,1:2]
        assert np.all(r[:,1,SELECTED] > 0)
        # Only these two cues are tested for the omission diagnostic.
        # Other cues can disappear completely on some dates.
        sub = r[:,:,SELECTED]
        slid = n[:,:,:,SELECTED]
        estimates = m.summary(sub, slid)[0][0]
        passed &= estimates > 0
        print('omit', day, *['%+.4f' % x for x in estimates])
    print('positive, at least half and every omission positive', passed.tolist())


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
