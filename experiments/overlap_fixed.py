"""OO-08. Exhaust all open offset cells retaining the original comparisons."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
import numpy as np

base = Path(__file__).resolve().parent
sys.argv[1] = 'baseline'
with redirect_stdout(StringIO()):
    oo = runpy.run_path(str(base / 'overlap_offset.py'))
sys.path.insert(0, str(base))
from oo_verify import recount

EPS = 1e-9


def bounds(seq, moving, screen):
    """All times are affine in the displacement, with slope zero or one."""
    low, high = -3., 3.
    for a, b in zip(seq, seq[1:]):
        direction = int(b[3] == moving) - int(a[3] == moving)
        if direction:
            gap = b[0] - a[0]
            if gap == 0:  # Preserve even tied starts in the original recording.
                return [0.]
            if direction == 1:
                low = max(low, -gap)
            else:
                high = min(high, gap)
    cuts = {low,high}
    # The horizon is max(last fixed end, last moving end + offset).
    top = [-float('inf')]*2
    for i, (s,e,j,v,clicks) in enumerate(seq):
        h = int(v == moving)
        cuts.add((top[1-h] + 10 - s)/(2*h-1))
        top[h] = max(e, top[h])
        if not i:
            continue
        prev = seq[i-1]
        slope = h - int(prev[3] == moving)
        if slope == 0:
            continue
        # Each entry limit and overlap indicator can flip only here.
        cuts.add((prev[1] - s)/slope)
        cuts.add((prev[1] + 3 - s)/slope)
        if screen:
            for r in prev[4]:
                for q in clicks:
                    center = (r-q)/slope
                    if low-.001 < center < high+.001:
                        cuts.update((center-.001,center+.001))
    return sorted(t for t in cuts if low <= t <= high)


def fixture():
    def call(t, duration, voice):
        return (t, t+duration, t, voice, (t,t+duration))
    toy = [call(0.,.8,'A'),call(1.,.6,'B'),call(2.,.5,'A')]
    z = bounds(toy, 'B', True)
    assert z[0] == -1 and z[-1] == 1
    for t in [-.201,-.2,-.199,.399,.4,.401]:
        assert min(abs(t-x) for x in z) < 1e-10
    assert bounds([call(0.,1.,'A'),call(0.,2.,'B')], 'B', True) == [0.]
    q = [call(0.,1.,'A'),call(2.,1.,'B'),call(12.,1.,'A')]
    assert -1 in bounds(q,'B',False)
    assert 2 in bounds(q,'B',False)


def identity(rows):
    return [(t[0],t[1]) for t in rows]


def flags(rows):
    return np.array([r[2:4] for r in rows], dtype=bool)


def count(rows):
    a = np.zeros((2,2,2),int)
    for _, _, x,y,touching,*_ in rows:
        a[1-touching,x,y] += 1
    return a


def audit_unit(k, data, screen, witness=None):
    v = data[k]
    roles = sorted({r['voice'] for r in v})
    ground = dict.fromkeys(roles, 0.)
    build = oo['reconstruct']
    observed = build(k, ground, screen)
    if not observed:
        return None
    assert [r[:6] for r in observed] == recount(v, ground, screen)
    ids, original = identity(observed), flags(observed)
    seq = sorted((s,e,i,vv,c) for s,e,vv,i,c in oo['ready'][k])
    positions = {r[2]: i for i,r in enumerate(seq)}
    # For the order-only comparison the original edges are read by index,
    # even if they would not be selected again.
    original_edges = {j:(seq[positions[j]-1],seq[positions[j]]) for j in {i for pair in ids for i in pair}}
    order, possible = np.zeros_like(original), np.zeros_like(original)
    least = count(observed)
    most = least.copy()
    maximum = checked = tried = accepted = 0
    seen = False
    for role in roles:
        critical = bounds(seq, role, screen)
        if len(critical) < 2:
            continue
        # Allow any order-preserving placement. The indicator is monotone
        # for each edge, so either extreme reveals every possible switch.
        for d in (critical[0]+EPS/2, critical[-1]-EPS/2):
            def status(j):
                a,b = original_edges[j]
                return (b[0] + d*(b[3] == role)) < (a[1] + d*(a[3] == role))
            order |= np.array([[status(j),status(i)] for i,j in ids]) != original
        for l,h in zip(critical,critical[1:]):
            if h-l <= EPS:
                continue
            tried += 1
            move = {**ground, role:(l+h)/2}
            rows = build(k, move, screen)
            if identity(rows) != ids:
                continue
            accepted += 1
            delta = flags(rows) != original
            if not delta.any():
                continue
            again = build(k, {**ground, role:(2*l+h)/3}, screen)
            assert [t[:6] for t in rows] == [t[:6] for t in again]
            checked += 1
            if not seen:
                assert [t[:6] for t in rows] == recount(v, move, screen)
                seen = True
            possible |= delta
            maximum = max(maximum, int(delta.any(axis=1).sum()))
            a = count(rows)
            least = np.minimum(least, a)
            most = np.maximum(most, a)
    assert not (possible & ~order).any(), (k, 'order-only bound')
    if witness is not None:
        witness.update(mutable=possible)
    return (len(observed),int(order.any(axis=1).sum()),int(possible[:,0].sum()),
            int(possible[:,1].sum()),int(possible.any(axis=1).sum()),maximum,
            int(seen), tried, accepted, checked), least, most

def envelope(tables):
    lo = sum(q[1] for q in tables)
    hi = sum(q[2] for q in tables)
    # Positive outcomes divided by the positive plus negative cells.
    def risk(a, b):
        total = a[:, :, 1] + b[:, :, 0]
        return a[:, :, 1]/total if (total > 0).all() else None
    small, large = risk(lo,hi), risk(hi,lo)
    if small is None or large is None:
        print('  envelope unavailable')
        return
    lower = small[:,1] - large[:,0]
    upper = large[:,1] - small[:,0]
    print('  G outer bounds', f'{lower[1]-upper[0]:+.6f}', f'{upper[1]-lower[0]:+.6f}')


if __name__ == '__main__':
    fixture()
    print('OO-08 offset cells, one role per unit, original onset order and selected identities')
    for screen in [True,False]:
        for label in ['dev','later','may']:
            data = oo['panel'][label]
            tables = [audit_unit(k, data, screen) for k in data]
            tables = [t for t in tables if t is not None]
            q = np.sum([t[0] for t in tables], axis=0)
            expected = {'dev': (1137,1020), 'later': (247,207), 'may': (147,147)}
            assert q[0] == expected[label][int(screen)]
            print(label, 'screen', int(screen), 'n, order only, X, Y, either, maximum', *q[:6])
            print('  changed units, active units, cells tried, accepted, changed',
                  q[6], len(tables), *q[7:])
            if screen:
                envelope(tables)
