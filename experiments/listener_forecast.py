"""LB-03. Direct 60-second forecast of closing on an earlier depth."""
from pathlib import Path
from itertools import combinations
from collections import namedtuple
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_bounds as lb
import numpy as np

LAGS = (10,30,60,180,300)
COHORT = namedtuple('Cohort', 'day time history target cues common')


def shared(a,b):
    # Same four gaps as T-1667. Save when the last required click arrived.
    x, y = np.diff(a), np.diff(b)
    ga = np.lib.stride_tricks.sliding_window_view(x,4)
    gb = np.lib.stride_tricks.sliding_window_view(y,4)
    left, right = (np.minimum(len(gb), np.searchsorted(b, a[:-4]+s)) for s in [-3,3])
    lengths = (right-left) * (ga.min(axis=1) > .2)
    i = np.repeat(np.arange(len(lengths)), lengths)
    j = np.repeat(left - np.cumsum(lengths) + lengths, lengths) + np.arange(len(i))
    ok = (abs(ga[i] - gb[j]).max(axis=1) < .002)
    i, j = i[ok], j[ok]
    ends = np.maximum(a[i+4], b[j+4])
    return (a[i], ends), (b[j], ends)


def usable(matches, times, offline=False):
    # For any start in [t-330,t], was a match already confirmed?
    ok = np.ones(len(times), dtype=bool)
    for starts, ends in matches:
        order = np.argsort(starts)
        begin = np.searchsorted(starts[order], times-330)
        seen = starts if offline else ends
        soonest = np.r_[np.minimum.accumulate(seen[order][::-1])[::-1], np.inf]
        ok &= soonest[begin] > times
    return ok


def pair_rows(m, depths, clicks, runs, a, b):
    ta, za = depths[a]
    tb, zb = depths[b]
    begin = (max(ta,tb)+630+9)//10 * 10
    t = np.arange(begin, min(ta+len(za),tb+len(zb)), 10)
    left = np.array([za[t-ta-lag] for lag in (0,*LAGS)])
    right = np.array([zb[t-tb-lag] for lag in (0,*LAGS)])
    keep = ((left[0] >= 200) & (right[0] >= 200) &
            np.isfinite(left).all(axis=0) & np.isfinite(right).all(axis=0))
    t, left, right = t[keep], left[:,keep], right[:,keep]
    ok = usable(runs[a], t)
    offline = usable(runs[a], t, True)
    assert (ok >= offline).all()
    available = len(t)
    extra = sum(ok & ~offline)
    t, left, right = t[ok], left[:,ok], right[:,ok]
    future = t-tb+60
    seen = (future < len(zb)) & np.isfinite(zb[np.minimum(future,len(zb)-1)])
    counts = np.array([available, sum(offline), extra, len(t), sum(~seen), sum(seen)], int)
    t, left, right = t[seen], left[:,seen], right[:,seen]
    if not len(t):
        return counts, None

    empty = np.empty(0)

    def indicators(c, times):
        if len(c) == 0:
            return np.zeros((len(times),6))
        return m.d.heard(c, empty, empty, times, empty)[0][:6].T

    common = np.ones(len(t), bool)
    signals = []
    for shift in (0,-700,700):
        when = t+shift
        common &= (when-ta >= 630) & (when < ta+len(za)) & usable(runs[a], when)
        signals.append(indicators(clicks[a], when)[:,[5,4]])
    own = indicators(clicks[b], t) if b in clicks else np.zeros((len(t),6))
    for k in sorted({0,len(t)//2,len(t)-1}):
        for tag, values in [(a,signals[0]),(b,own)]:
            if tag in clicks:
                seq = clicks[tag]
                partial = indicators(seq[seq <= t[k]], t[k:k+1])[0]
                assert np.array_equal(partial[[5,4]] if tag == a else partial, values[k])
        # Verify the run filter by recomputing from truncated clicks.
        for other in clicks:
            if other[:8] == a[:8] and other != a:
                x, y = clicks[other], clicks[a]
                if min(np.sum(x <= t[k]), np.sum(y <= t[k])) >= 5:
                    a1, a2 = sorted((a,other))
                    u, v = [s[s <= t[k]] for s in (clicks[a1],clicks[a2])]
                    starts, ends = shared(u,v)[int(a == a2)]
                    assert not np.any(starts >= t[k]-330)
    gap = left[0] - right[0]
    target = abs(gap) - abs(left[0] - zb[t-tb+60])
    side = np.sign(gap)
    x = [left[0],right[0],gap,side,abs(gap),np.log1p(abs(gap))]
    for z in [left,right]:
        for i, lag in enumerate(LAGS):
            speed = (z[0]-z[i+1])/lag
            x.extend([speed,abs(speed),speed*side])
            if z is right:
                x.append(abs(gap)-abs(gap-60*speed))
    x.extend([own,np.full(len(t),float(b not in clicks))])
    return counts, COHORT(np.repeat(a[:8],len(t)), t, np.column_stack(x), target,
                          np.stack(signals,axis=1), common)


def cohorts(m,clall,retag,folders):
    if len(folders) > 1:
        def locate(_, name):
            return next(p/name for p in folders if (p/name).is_file())
        m.d.os = lb.SimpleNamespace(path=lb.SimpleNamespace(join=locate))
    depth, click = m.d.depths(folders[0]), m.d.clicks(clall)
    m.d.check(retag, m.d.known()['retag.csv'])
    runs = {a:[] for a in click}
    for a,b in combinations(sorted(click),2):
        if a[:8] == b[:8]:
            x,y = shared(click[a],click[b])
            original = m.d.shared(click[a],click[b])
            for tag, pair, known in zip((a,b),(x,y),original):
                assert np.array_equal(np.unique(pair[0]),known)
                runs[tag].append(pair)
    cases = []
    print('eligible / offline / added by confirmation / issued / lost / scored')
    total = np.zeros(6,dtype=int)
    for date in sorted({tag[:8] for tag in depth}):
        n = np.zeros(6,dtype=int)
        for a in sorted(click):
            for b in sorted(depth):
                if a[:8] == b[:8] == date and a != b:
                    counts, part = pair_rows(m, depth, click, runs, a, b)
                    n += counts
                    if part is not None:
                        cases.append(part)
        total += n
        print(date, *n)
    print('all', *total)
    return COHORT(*(np.concatenate(items) for items in zip(*cases)))


def fit(x, y, train, test, group):
    a, b = x[train], y[train]
    _, inv, counts = np.unique(group[train], return_counts=True, return_inverse=True)
    w = len(a)/len(counts)/counts[inv]
    assert abs(w.sum()-len(b)) < 1e-7
    mu = np.average(a, weights=w, axis=0)
    std = np.sqrt(np.average((a-mu)**2, weights=w, axis=0))
    std[np.ptp(a,axis=0) == 0] = np.inf
    z = (a-mu)/std
    mean = np.average(b, weights=w)
    penalty = np.eye(z.shape[1])
    slopes = np.linalg.solve((z.T*w)@z+penalty, z.T@(w*(b-mean)))
    estimate = mean + (x[test]-mu)@(slopes/std)

    # Second solve: include an explicit unpenalized intercept.
    u = np.sqrt(w)
    matrix = np.vstack([np.column_stack([u,z*u[:,None]]),
                        np.column_stack([np.zeros(len(penalty)),penalty])])
    check = np.linalg.lstsq(matrix, np.r_[b*u,np.zeros(len(penalty))], rcond=None)[0]
    assert np.allclose(estimate, check[0]+((x[test]-mu)/std)@check[1:],
                       rtol=0,atol=1e-6)
    return estimate, slopes/std


def evaluate(data, take, label, decoy=False):
    sub = COHORT(*(v[take] for v in data))
    x, y, group = sub.history, sub.target, sub.day
    designs = [x] + [np.column_stack([x,sub.cues[:,i,:]]) for i in range(3 if decoy else 1)]
    errors, support = [], []
    print(label, 'rows, pause, stop, MSE H / F', ' / early / late' if decoy else '',
          'then real pause and stop slopes (m)')
    for day in np.unique(group):
        test = group == day
        train = ~test
        support.append(sub.cues[test,0,:].sum(axis=0))
        models = [fit(d,y,train,test,group) for d in designs]
        errors.append([np.mean((y[test]-value)**2) for value,_ in models])
        print(day, int(test.sum()), *map(int,support[-1]),
              *['%.5f' % x for x in [*errors[-1],*models[1][1][-2:]]])
    err = np.array(errors)
    base = err[:,0]
    savings = base[:,None] - err[:,1:]
    gains = 100*savings.mean(axis=0)/base.mean()
    print('mean MSE', *['%.5f' % val for val in err.mean(axis=0)])
    print('MSE reductions in percent', *['%+.5f' % val for val in gains])
    if label == 'primary':
        sizes = (np.array(support)>=20).sum(axis=0)
        worst = int(np.argmin(savings[:,0]))
        print('dates with 20 or more, pause / stop', sizes.tolist())
        print('worst date', np.unique(group)[worst], 'MSE reduction %.5f' % savings[worst,0])
        omitted = 100*(savings[:,0].sum()-savings[:,0])/(base.sum()-base)
        wins = int(sum(savings[:,0]>0))
        print('winning dates',wins,'drop one, percent',*['%+.5f' % x for x in omitted])
        return len(base)==6 and min(sizes)>=4, gains[0]>=.5 and wins>=4 and min(omitted)>0
    return gains


def main(root, clall, retag, *folders):
    if not __debug__:
        raise ValueError('assertions required')
    m = lb.checked(root)
    data = cohorts(m,clall,retag,folders)
    enough, main_ok = evaluate(data,np.ones(len(data.time),bool),'primary')
    spaced = evaluate(data,data.time % 60 == 0,'whole minutes')
    same = evaluate(data,data.common,'common timing',True)
    timing = same[0] > max(0, *same[1:])
    print('support, primary gain checks, spacing, timing, all',
          *(bool(x) for x in [enough,main_ok,spaced[0]>0,timing,
                               enough and main_ok and spaced[0]>0 and timing]))
    print('all augmented fits agreed to 1e-6 m')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
