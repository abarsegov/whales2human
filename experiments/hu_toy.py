import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time
import numpy as np
from hu_detector import detect

rng = np.random.default_rng(408)
groups = tuple(tuple((np.cumsum(rng.exponential(.22, 72)),
                      np.cumsum(rng.exponential(.22, 70)))
                     for _ in range(12)) for _ in range(10))
original = [[(a.copy(), b.copy()) for a,b in g] for g in groups]
durations = []
for repeat in range(4):
    start = time.perf_counter()
    scores, boundaries = detect(groups)
    durations.append(time.perf_counter()-start)
assert scores.shape == (10,3) and np.isfinite(scores).all()
for group, bound, before in zip(groups, boundaries, original):
    for (a,b), (ba,bb), (oa,ob) in zip(group,bound,before):
        assert ba.shape == a.shape and bb.shape == b.shape
        assert np.isfinite(ba).all() and np.isfinite(bb).all()
        assert np.array_equal(a,oa) and np.array_equal(b,ob)
again, b2 = detect(groups)
assert np.array_equal(scores,again)
edge = tuple(((np.array([]),np.array([])),
              (np.zeros(20),np.zeros(20)),
              (np.arange(5.),np.arange(19.))) for _ in range(10))
assert np.isfinite(detect(edge)[0]).all()
motif = np.tile([.11,.37,.19,.53,.09,.28,.41],80)
smooth = .25 * np.exp(.6*np.sin(np.arange(560)/23.))
noise = rng.uniform(.08,.55,560)
for name, gaps in [('motif',motif),('smooth',smooth),('noise',noise)]:
    a = np.cumsum(gaps)
    b = a + .1
    toy = tuple(((a,b),) for _ in range(10))
    print(name, detect(toy)[0][0].round(4).tolist())
print('seconds', [round(x,4) for x in durations])
print('PASS: shapes, finite values, no mutations, deterministic, edge cases')
