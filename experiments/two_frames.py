"""R27 replication and held-day comparison. Uses only the archived table."""
import csv
import gzip
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import least_squares

mode, path = sys.argv[1:]
if not __debug__ or mode not in ('fit','draw','held','all'):
    raise ValueError('use fit, draw, held or all with assertions on')
assert sha256(Path(path).read_bytes()).hexdigest() == 'c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee'
with gzip.open(path,'rt') as f:
    rows = list(csv.DictReader(f))
D = np.pi/180


def col(key):
    return np.array([float(r[key]) for r in rows])


def groups(keys):
    levels, index, count = np.unique(keys, return_inverse=True, return_counts=True)
    return len(levels), index, count


ntrack, track, sizes = groups([int(r['whale']) for r in rows])
dates = np.array([r['recording_384'].split('.')[1][:8] for r in rows])
nday, day, _ = groups(dates)
npair, pair, _ = groups([r['recording_384']+'|'+r['recording_705'] for r in rows])
stand = dates >= '20191105'
A,B = col('bearing_384'),col('bearing_705')
radius,target = col('distance_384'),col('distance_705')
height = 868-col('depth_384')
arrival = col('later_at_384')
weight = 1./sizes[track]
allrows = np.ones(len(rows),dtype=bool)
assert (len(rows),ntrack,npair,nday)==(824,235,98,12)
assert np.isclose(weight.sum(),235)
assert np.isfinite([A,B,radius,target,height,arrival]).all()
print('TF-01 windows tracks pairs days, weight',len(rows),ntrack,npair,nday,round(weight.sum(),5))
print('before Nov 5 / later days',len(set(day[~stand])),len(set(day[stand])))
for g in (track,pair):
    print('groups spanning dates',sum(len(set(day[g==i]))>1 for i in np.unique(g)))


def wrap(x):
    return np.remainder(x+180,360)-180


def harmonics(t):
    z = t*D
    return np.array([np.cos(z),np.sin(z),np.cos(2*z),np.sin(2*z)])


def geometry(p,a,r,s,H):
    # Metres along real and imaginary axes. Angular parameters in degrees.
    # p = offset x,y, scale, 384 jump, 705 zero, 384 waves, lean, 705 waves.
    theta = (a-p[5:9]@H+s*p[3])*D
    d = p[2]*r/(1+D*r*(p[9:11]@H[:2])/868)
    delta = d*np.exp(1j*theta)-complex(*p[:2])
    b = np.angle(delta,deg=True)-p[4]
    return b+p[11:]@harmonics(b),d,abs(delta)


def center(x,w):
    z = np.exp(1j*D*x)
    mid = z@w
    for _ in range(20):
        mid = z@(w/np.maximum(abs(z-mid/abs(mid)),.05))
    return np.angle(mid,deg=True)


def direction(sel):
    ix = sel & ~stand
    j = sel & stand
    score = [abs(weight[ix]@np.exp(4j*D*(A[ix]-u*B[ix]))) for u in (1,-1)]
    hand = (1,-1)[int(np.argmax(score))]
    zero = center(A[ix]-hand*B[ix],weight[ix])
    jump = wrap(center(hand*B[j]-A[j],weight[j])+zero)
    return hand,zero,jump


scales = np.array([100,100,.2,5,5]+[1.]*10)

def objective(sel, hand, weights, shifts=None):
    # Materialize only training rows, including for all corrections to clocks.
    a,r,s,b,t,h,dt,g,w = [v[sel] for v in
                            (A,radius,stand,B,target,height,arrival,pair,weights)]
    if shifts is not None:
        dt = dt+shifts[g]
    root = np.sqrt(w)
    H = harmonics(a)

    def residual(p):
        bearing,d1,d2 = geometry(p,a,r,s,H)
        v = dt-(np.hypot(d1,h)-np.hypot(d2,h))/1500
        q = w
        for it in range(3):
            offset = (np.bincount(g,weights=q*v)/np.maximum(1e-12,np.bincount(g,weights=q)))[g]
            if it<2:
                q = w/(1+((v-offset)/.02)**2)
        errors = np.array([wrap(hand*b-bearing)/2.5,(t-d2/p[2])/(.12*r),(v-offset)/.01])
        return np.concatenate(((4*root*np.tanh(errors/4)).ravel(),p[5:9]/2,p[9:11],p[11:]/2))
    return residual


def refine(fun, init, fixed=None, steps=200):
    free = np.arange(15)!=(-1 if fixed is None else 2)
    buf = init.copy()
    if fixed is not None:
        buf[2] = fixed
    def cost(x):
        buf[free] = x
        return fun(buf)
    res = least_squares(cost,init[free],x_scale=scales[free],max_nfev=steps)
    buf[free] = res.x
    if steps==200 and not res.success:
        raise RuntimeError(res.message)
    return res.cost,buf


def estimate(sel,lengths):
    hand,zero,jump = direction(sel)
    fun = objective(sel,hand,weight)
    runs = []
    for angle,length in product(range(0,360,30),lengths):
        z = length*np.exp(1j*angle*D)
        p = np.array([z.real,z.imag,1.,jump,zero]+[0.]*10)
        runs.append(refine(fun,p,steps=12))
    best = sorted(runs,key=lambda r:r[0])[:3]
    return min((refine(fun,p) for _,p in best),key=lambda r:r[0]),hand


def metrics(p):
    return np.array([np.linalg.norm(p[:2]),p[2]])


test = np.zeros(15)
test[:3] = [3,4,1]
x = np.array([0.,90.])
ang,d1,d2 = geometry(test,x,np.array([6.,8.]),np.zeros(2),harmonics(x))
np.testing.assert_allclose(d2,[5,5])
np.testing.assert_allclose(ang,[-53.13010235,126.86989765],atol=1e-7,rtol=0)
(loss,fit),orientation = estimate(allrows,(100,300))
base = metrics(fit)
f0 = objective(allrows,orientation,weight)
f1 = objective(allrows,orientation,weight,np.linspace(-2.,2.,npair))
np.testing.assert_allclose(f0(fit),f1(fit),atol=1e-9,rtol=0)
print('orientation, loss, baseline m, S',orientation,*[f'{v:.6f}' for v in (loss,*base)])
assert abs(base[0]-281)<=2 and abs(base[1]-.98)<=.01
print('synthetic geometry, arbitrary pair clock shifts, reported estimates PASS')
if mode=='fit':
    sys.exit(0)

def interval():
    ranges = []
    for g,n in ((day,nday),(pair,npair)):
        rng = np.random.default_rng(0)
        draws = []
        for _ in range(1000):
            mass = weight*np.bincount(rng.integers(n,size=n),minlength=n)[g]
            use = mass>0
            _,p = refine(objective(use,orientation,mass),fit)
            draws.append(metrics(p))
        ci = np.quantile(draws,[.025,.975],axis=0)
        print('groups',n,'m then S, raw',*['%.6f'%v for v in ci.T.ravel()])
        ranges.append(ci)
    ci = np.array(ranges)
    wider = np.argmax(ci[:,1]-ci[:,0],axis=0)
    final = base+1.4*(ci[wider,:,np.arange(2)].T-base)
    print('TF-02 wider 0 days 1 pairs',*wider,'stretched m then S',*['%.6f'%v for v in final.T.ravel()])
    err = abs(final-np.array([[273,.85],[296,1.05]]))
    print('within 2 m and 0.015',bool((err<=[2,.015]).all()))


if mode in ('draw','all'):
    interval()
if mode=='draw':
    sys.exit(0)

factors = (.75,1.,1.30)


def held_days():
    out = np.full((len(rows),3),np.nan)
    for date in sorted(set(dates)):
        check = dates==date
        linked = np.isin(track,track[check]) | np.isin(pair,pair[check])
        train = ~(check|linked)
        assert not set(day[train])&set(day[check])
        assert not set(track[train])&set(track[check])
        assert not set(pair[train])&set(pair[check])
        if len(np.unique(stand[train]))<2:
            print('missing training stand',date)
            continue
        (_,p),hand = estimate(train,(300,))
        fn = objective(train,hand,weight)
        pred = []
        for factor in factors:
            alt = p.copy()
            alt[:2] *= factor/p[2]
            loss,q = min((refine(fn,init,fixed=factor) for init in (p,alt)),key=lambda z:z[0])
            assert q[2]==factor
            az = geometry(q,A[check],radius[check],stand[check],harmonics(A[check]))[0]
            pred.append(az)
        out[check] = abs(wrap(np.stack(pred,axis=1)-hand*B[check,None]))
    return out


def report(name,mask,each=False):
    daily = []
    counts = []
    for date in sorted(set(dates)):
        take = (dates==date)&mask&np.isfinite(err[:,0])
        if not np.any(take):
            if each or name in ('near','far'):
                print(name,date,'missing')
            continue
        av = [np.mean(err[take & (track==t)],axis=0) for t in np.unique(track[take])]
        counts.append(len(av))
        score = np.mean(av,axis=0)
        daily.append(score)
        if each:
            print(date,len(av),int(take.sum()),*['%.5f'%x for x in score],
                  *['%+.5f'%x for x in score[[0,2]]-score[1]])
    if not daily:
        print(name,'empty')
        return
    s = np.array(daily)
    deltas = s[:,[0,2]]-s[:,1:2]
    wins = (deltas>0).sum(axis=0)
    print(name,'days, track cells, windows',len(s),sum(counts),int((mask&np.isfinite(err[:,0])).sum()),
          'MAE',*['%.5f'%v for v in s.mean(axis=0)],
          'differences',*['%+.5f'%v for v in deltas.mean(axis=0)],'wins',*wins)
    if each:
        passes = len(s)>=8 and np.all(deltas.mean(axis=0)>0) and np.all(4*wins>=3*len(s))
        print('TF-03 directional rule',bool(passes))
        if len(s)>1:
            omit = (deltas.sum(axis=0)-deltas)/(len(s)-1)
            print('TF-04 delete any day, min and max difference for each rival',
                  *['%+.5f'%v for v in np.array([omit.min(axis=0),omit.max(axis=0)]).T.ravel()])


print('day tracks windows MAE in degrees at .75, 1, 1.30, rival minus 1')
err = held_days()
report('overall',allrows,True)
for name,sel in [('early',~stand),('late',stand),('near',radius<3200),('far',radius>=3200)]:
    report(name,sel)
