"""Split the disjoint-window reversal into fitting and evaluation components."""
import runpy
import sys
from pathlib import Path

import numpy as np


if not __debug__:
    raise RuntimeError('assertions required')
stage = sys.argv[1]
assert stage in ('cross','thin','all')
sys.argv[1] = 'library'
v = runpy.run_path(str(Path(__file__).with_name('partner_speed.py')))
m = v['main']
days = v['dates']
keys = {r['keys'] for r in v['distinct']}
chosen = np.array([r['keys'] in keys for r in m.rows])
all_rows = np.ones_like(chosen)
a = m.a
h = np.sign(a)*abs(m.v-a)
x = np.column_stack([m.j,m.g,h,h*m.d])
rows = list(zip(m.days,m.j,m.g,h,m.d,m.y))
test = np.array([m.groups==k for k in range(3)])
counts = test@chosen.astype(int)
assert len(chosen)==68 and counts.tolist()==[2,12,6]
mm = v['mm']


def weights(mask):
    part = np.atleast_2d(mask)[:,None,:]*test
    return part/part.sum(axis=2,keepdims=True)


def fit(mask,checks):
    """Each model is a prefix of one weighted QR on the two training days."""
    use = np.atleast_2d(mask)
    by_day = weights(use)
    predictions = np.empty((len(use),len(chosen),3))
    for k,held in enumerate(test):
        root = np.sqrt(by_day[:,np.arange(3)!=k,:].sum(axis=1)/2)
        assert not root[:,held].any()
        q,r = np.linalg.qr(x[None]*root[:,:,None],mode='reduced')
        assert (np.linalg.matrix_rank(r)==4).all()
        y = (q.swapaxes(1,2)@((m.y-m.j)*root)[:,:,None])
        for j in range(2,5):
            beta = np.linalg.solve(r[:,:j,:j],y[:,:j])
            adj = (x[held,:j]@beta)[:,:,0]
            predictions[:,held,j-2] = np.maximum(0,m.j[held]+.8*adj)
        for i in checks:
            keep = held | use[i]
            reduced = [row for row,take in zip(rows,keep) if take]
            other = v['reference'](reduced)[held[keep],1:]
            np.testing.assert_allclose(predictions[i,held],other,rtol=0,atol=1e-8)
    losses = abs(predictions-m.y[None,:,None])
    return losses[:,:,:2]-losses[:,:,1:]


full = fit(all_rows,[0])
names = ['FF','FS','SF','SS']


def crossed(masks,checks):
    sub = fit(masks,checks)
    f,s = weights(all_rows),weights(masks)
    return np.stack([np.broadcast_to(f@full, (len(s),3,2)),s@full,f@sub,s@sub],axis=1)


def effects(square):
    ff,fs,sf,ss = np.moveaxis(square,1,0)
    tr = (sf-ff+ss-fs)/2
    ev = (fs-ff+ss-sf)/2
    np.testing.assert_allclose(tr+ev,ss-ff,rtol=0,atol=1e-9)
    return np.stack([tr,ev],axis=1)


actual = crossed(chosen,[0])
score = actual.mean(axis=2)
component = effects(score)
np.testing.assert_allclose(score[0,[0,3]]*1000,
                           [[13.93664,16.90637],[-8.85808,-56.54681]],atol=.00001,rtol=0)
if stage in ('cross','all'):
    print('VK-01 motion/timing mm in order FF FS SF SS, training contribution, evaluation contribution')
    by_date = np.concatenate((actual,effects(actual)),axis=1)[0]
    for d,g in zip((*days,'equal'),[*by_date.swapaxes(0,1),by_date.mean(axis=1)]):
        print(d,mm(g.ravel()))
    print('train alone negative',score[0,2]<0,'evaluation alone negative',score[0,1]<0)
    left = component[0]
    net = score[0,3]-score[0,0]
    print('dominant train then evaluation',((left*net>0)&(abs(left)>=2*abs(left[::-1]))).tolist())
    print('both solvers and diagonals PASS')
if stage=='cross':
    sys.exit(0)

rng = np.random.default_rng(26012602)
draws = np.zeros((2000,len(all_rows)),bool)
for draw in draws:
    for day,n in zip(test,counts):
        draw[rng.choice(np.flatnonzero(day),n,replace=False)] = True
assert np.all(draws@np.asarray(test.T,dtype=int)==counts)
thin = crossed(draws,[0,len(draws)-1]).mean(axis=2)
effects(thin)
print('VK-02 draws',len(draws),'below zero, p05 median p95 mm, as low or lower')
for k in (1,2,3):
    for j,kind in enumerate(('motion','timing')):
        z = thin[:,k,j]
        print(names[k],kind,int((z<0).sum()),mm(np.quantile(z,[.05,.5,.95])),
              int((z<=score[0,k,j]+1.e-10).sum()))
print('full rank, independent endpoints, additive split PASS')
