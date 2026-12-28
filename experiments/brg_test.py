import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools
import numpy as np
import brg_core as b


def brute(g, speed):
    best = 0
    n = len(g['time'])
    for k in range(g['lo'].shape[0]):
        for size in range(1, n + 1):
            for ids in itertools.combinations(range(n), size):
                low = max([g['lo'][k, i] for i in ids] + [g['left'][k, ids[-1]]])
                high = min([g['hi'][k, i] for i in ids] + [g['right'][k, ids[-1]]])
                if low > high:
                    continue
                t = [g['time'][i] - g['distance'][k, i] / b.C for i in ids]
                h = [g['alt'][k, i] for i in ids]
                if all(t[j+1] > t[j] and abs(h[j+1]-h[j]) <= speed*(t[j+1]-t[j]) for j in range(size-1)):
                    best = max(best, size)
    return best


def brute_all(g, speed, order):
    for k in range(g['lo'].shape[0]):
        if max(max(g['lo'][k]), g['left'][k, -1]) > min(min(g['hi'][k]), g['right'][k, -1]):
            continue
        times = [g['time'][j] - g['distance'][k, order[j]] / b.C for j in range(len(order))]
        heights = [g['alt'][k, i] for i in order]
        if all(times[j+1] > times[j] and abs(heights[j+1]-heights[j]) <= speed*(times[j+1]-times[j]) for j in range(len(order)-1)):
            return True
    return False


def row():
    H, R, h = 900., 1000., 500.
    direct = np.degrees(np.arctan2(h, R))
    image = np.degrees(np.arctan2(2*H-h, R))
    delay = round((np.hypot(R, 2*H-h)-np.hypot(R,h))/b.C*b.FS)
    anchors = []
    for i in range(4):
        tick = (i+1)*b.FS
        anchors.append(dict(tick=tick, echo_tick=tick+delay, direct=[[359.,direct],[1.,direct],[0.,direct]], image=[[359.,image],[1.,image],[0.,image]]))
    return dict(anchors=anchors, b_tick=6*b.FS, b_dirs=[[0.,direct],[359.,direct],[1.,direct]])


def main():
    r = row()
    g = b.geometry(r, 900.)
    orders = [list(range(4))]
    good, witness = b.all_paths(g, 20., orders)
    assert good[0] and witness and len(b.chain(g, 20.)[2]) == 4
    k, angle, _ = witness
    assert abs((angle+g['bearing']+180)%360-180) < 5
    r['anchors'][1]['direct'] = [[35., 26.5]]*3
    g_bad = b.geometry(r, 900.)
    assert not b.all_paths(g_bad, 20., orders)[0][0]
    assert len(b.chain(g_bad, 20.)[2]) == 3
    impossible = row()
    impossible['b_dirs'] = [[90., 26.5]]*3
    g_bad = b.geometry(impossible, 900.)
    assert not b.all_paths(g_bad, 20., orders)[0][0]
    assert b.chain(g_bad, 20.) is None

    # A 10 m change over one second passes at 20 m/s but not 5 m/s.
    edge = dict(lo=np.zeros((1, 2)), hi=np.ones((1, 2)),
                left=np.zeros((1, 2)), right=np.ones((1, 2)),
                time=np.array([1., 2.]), distance=np.zeros((1, 2)),
                alt=np.array([[0., 10.]]))
    assert b.all_paths(edge, 20., [[0, 1]])[0][0]
    assert not b.all_paths(edge, 5., [[0, 1]])[0][0]
    assert len(b.chain(edge, 5.)[2]) == 1
    # Direct arrivals increase, but the second emission precedes the first.
    edge['distance'][0, 1] = 3000.
    assert not b.all_paths(edge, 100., [[0, 1]])[0][0]
    assert len(b.chain(edge, 100.)[2]) == 1

    rng = np.random.default_rng(4892)
    for _ in range(400):
        n, nr = int(rng.integers(2, 7)), int(rng.integers(1, 5))
        lo = rng.integers(-4, 5, size=(nr,n)).astype(float)
        hi = lo + rng.integers(-1, 6, size=(nr,n))
        left = np.maximum(lo, rng.integers(-4, 5, size=(nr,n)))
        right = np.minimum(hi, left + rng.integers(-1, 5, size=(nr,n)))
        g = dict(lo=lo, hi=hi, left=left, right=right,
                 time=np.cumsum(rng.uniform(.1, 2, n)),
                 distance=rng.uniform(0, 4000, size=(nr,n)),
                 alt=rng.uniform(0, 80, size=(nr,n)))
        speed = float(rng.choice([0., 5., 20., 100.]))
        path = b.chain(g, speed)
        got = len(path[2]) if path else 0
        assert got == brute(g, speed), ('chain', got, brute(g, speed), g)
        orders = [[0, *p, n-1] for p in itertools.permutations(range(1,n-1))]
        actual, _ = b.all_paths(g, speed, orders)
        expected = [brute_all(g, speed, o) for o in orders]
        assert list(actual) == expected, ('all_paths', actual, expected, g)
    print('brg_test: geometry and 400 exhaustive random cases passed')

if __name__ == '__main__':
    main()
