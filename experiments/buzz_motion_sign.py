"""Post hoc sign diagnostic. Replays the frozen BM-01 to BM-04 first."""
from pathlib import Path
import runpy
import sys

import numpy as np

if not __debug__ or sys.argv[1]!='all':
    raise RuntimeError("Use all with assertions enabled")
original = runpy.run_path(str(Path(__file__).with_name('buzz_order_motion.py')))
sample = original['primary']
x,y,d = original['arrays'](sample)
predict = original['predict']
dates = np.unique(d)
masks = [d==t for t in dates]
signal = 10*np.clip(x[:,-1]/.05,-1.,1.)


def means(z):
    return np.asarray([z[m].mean(axis=0) for m in masks])


def mean(z):
    return means(z).mean(axis=0)


def compare(target):
    est = np.column_stack([predict(x[:,:k],target,d,True) for k in (13,14)])
    res = target[:,None]-est
    mae = mean(abs(res))
    g = means(res[:,0]**2-res[:,1]**2)
    return est,res,mae,g


print('BM-05 post hoc, mirrored order signal')
print('equal-date mean |s|, RMS s, fraction clipped',
      *(f'{z:.6f}' for z in [mean(abs(signal)),np.sqrt(mean(signal**2)),
                             mean(abs(x[:,-1])>.05)]))
print('label MAE_base MAE_full gain_m gain_percent G_m2')
results = [compare(v) for v in (y,signal,y+signal,y-signal)]
for label,(_,_,mae,g) in zip(('y','s','y+s','y-s'),results):
    print(label,*(f'{v:.6f}' for v in [*mae,mae[0]-mae[1],100*(1-mae[1]/mae[0]),g.mean()]))
a,b,c,e = results
for sign,v in [(1,c),(-1,e)]:
    np.testing.assert_allclose(a[0]+sign*b[0],v[0],rtol=0,atol=1e-6)
interaction = c[3]-a[3]-b[3]
prod = a[1]*b[1]
np.testing.assert_allclose(interaction,2*means(prod[:,0]-prod[:,1]),rtol=0,atol=1e-6)
np.testing.assert_allclose(interaction,(c[3]-e[3])/2,rtol=0,atol=1e-6)
print('interaction m2, by date then equal-date')
for date,v in zip(dates,interaction):
    print(date,f'{v:+.6f}')
print('equal-date',f'{interaction.mean():+.6f}')

# Sign-invariant refit. Construct directly from reversed gap order.
z = x.copy()
z[:,-1] = [original['centroid'](h.gaps[::-1]) for h in sample]
reverse = predict(z,y,d,True)
np.testing.assert_allclose(reverse,a[0][:,1],atol=1e-6,rtol=0)
np.testing.assert_allclose(means(abs(reverse-y)),means(abs(a[1][:,1])),atol=1e-6,rtol=0)
print('prediction sums, gain identities and order reversal agree to 1e-6')

rng = np.random.default_rng(263503)
events = {h.key:h.gaps for h in sample}
shuffled = []
for i in range(199):
    table = {key:original['centroid'](rng.permutation(gaps)) for key,gaps in events.items()}
    z[:,-1] = [table[h.key] for h in sample]
    err = mean(abs(predict(z,y-signal,d,verify=(i==0))-(y-signal)))
    shuffled.append(e[2][0]-err)
gain = e[2][0]-e[2][1]
beaten = int(sum(gain>np.asarray(shuffled)))
print('mirror count_beaten upper_fraction pass',beaten,f'{(200-beaten)/200:.4f}',
      bool(beaten>=190 and gain/e[2][0]>=.01))
print('negative interaction and larger mirror MAE gain',
      bool(interaction.mean()<0 and gain>c[2][0]-c[2][1]))
