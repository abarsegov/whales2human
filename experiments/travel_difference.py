"""Direct control for a common displacement, planned after the WT counterexample."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np


step = sys.argv[1]
if not __debug__ or step not in ('observed','panels','floor','all'):
    raise ValueError('use observed, panels, floor or all with assertions on')
sys.argv[1] = 'library'
with redirect_stdout(StringIO()):
    lib = runpy.run_path(str(Path(__file__).with_name('whose_travel.py')))
obj = lib['main']
assert obj.n==68 and lib['sizes'](lib['data'])==[3,41,24]
h = obj.h[:,1]
z = h*obj.d[:,1]
j = obj.j
eps = 1.e-10
n = 2000


def direct(y,check=False):
    # No clipping of this signed response or of its fitted values.
    b = y[:,:,1]-j[:,1]
    diff = b-(y[:,:,0]-j[:,0])
    gains,signs,coefs = [],[],[]
    for k in range(3):
        w = (obj.averages[(k+1)%3]+obj.averages[(k+2)%3])/2
        take = obj.group==k
        keep = ~take
        hh = w@(h*h)
        q = z-h*((w*h)@z)/hh
        qq = w@(q*q)
        assert min(qq,hh)>1.e-12
        b_slope = .8*(b@(w*q))/qq
        d_slope = .8*(diff@(w*q))/qq
        signs.append((np.sign(b_slope)==np.sign(d_slope)) & (np.abs(b_slope)>eps) & (np.abs(d_slope)>eps))
        coefs.append(np.column_stack((b_slope,d_slope)))
        first = (.8*diff@(w*h)/hh)[:,None]*h[take]
        second = first+d_slope[:,None]*q[take]
        if check:
            wt = np.sqrt(w[keep,None])
            use = min(6,len(y))
            for design,pred in ((h[:,None],first),(np.column_stack((h,z)),second)):
                split = np.linalg.lstsq(design[keep]*wt,diff[:use,keep].T*wt,rcond=None)[0]
                np.testing.assert_allclose(.8*(design[take]@split).T,pred[:use],atol=1e-9,rtol=0)
                if design.shape[1]==2:
                    other = np.linalg.lstsq(design[keep]*wt,b[:use,keep].T*wt,rcond=None)[0]
                    np.testing.assert_allclose(.8*other[1],b_slope[:use],atol=1e-9,rtol=0)
        gains.append(np.mean(abs(diff[:,take]-first)-abs(diff[:,take]-second),axis=1))
    return np.stack(gains,axis=1),np.stack(signs,axis=1),np.stack(coefs,axis=1)


def paired(y,check=False):
    raw,scores,old = obj.summary(y=y)
    b = raw[:,:,1,1]-raw[:,:,1,3]
    b_ok = (b>eps).all(axis=1) & (b.mean(axis=1)>=.05*raw[:,:,1,1].mean(axis=1))
    gains,signs,coef = direct(y,check)
    new = b_ok & (gains>eps).all(axis=1) & (gains.mean(axis=1)>=.010) & signs.all(axis=1)
    return old,new,gains,b,b_ok,coef


def display(a):
    return ' '.join('%+.5f'%x for x in a)


if step in ('observed','all'):
    actual = obj.y[None]
    old,new,g,b,b_ok,coef = paired(actual,True)
    extra = np.linspace(.01,1.99,obj.n)[None,:,None]
    np.testing.assert_allclose(g,direct(actual+extra,True)[0],atol=eps,rtol=0)
    print('WD-01 day gain B mm, gain R mm, timing slopes for B and R')
    for date,v,t,c in zip(lib['dates'],b[0],g[0],coef[0]):
        print(date,display([v*1000,t*1000,*c]))
    print('mean gain B R mm',display([b.mean()*1000,g.mean()*1000]),'B pass',bool(b_ok[0]),
          'WT WD passes',bool(old[0]),bool(new[0]))
    print('weighted least squares and arbitrary common shifts PASS')
if step=='observed':
    sys.exit(0)

rng = np.random.default_rng(260389)
noise = (.20*rng.standard_normal((n,obj.n,1))
         +.20*rng.standard_normal((n,obj.n,2))
         +.10*rng.standard_normal((n,3,1))[:,obj.group,:])
unbounded = j[None]+noise
baseline = np.maximum(unbounded,0)


def rms(x):
    return np.sqrt(obj.w@(x*x))


signal = z-h*((h*obj.w)@z)/rms(h)**2
signal = signal/rms(signal)
common = np.repeat(signal[:,None],2,axis=1)
prop = common*j/rms(signal*j[:,1])
vectors = {'B-only':common*[0,1],'additive':common,
           'proportional':prop,'A-only':common*[1,0]}


def compare(label,mag,y):
    old,new,g,_,b_ok,_ = paired(y,True)
    print(label,mag,'B pass',sum(b_ok),'old new',sum(old),sum(new),
          'old-only new-only both',sum(old&~new),sum(new&~old),sum(new&old),
          'median R gain mm %.4f'%(np.median(g.mean(axis=1))*1000))
    return np.mean(new)


if step in ('panels','all'):
    print('WD-02 paired simulations n',n)
    off = [compare('absent',0,baseline)]
    for name,v in vectors.items():
        assert abs(rms(v[:,int(name!='A-only')])-1)<eps
        for size in (.05,.10,.20):
            result = compare(name,size,np.maximum(0,unbounded+size*v))
            if name=='B-only':
                if size==.20:
                    power = result
            else:
                off.append(result)
    print('maximum non-B-only pass fraction %.4f, 20cm B-only %.4f, useful'%(max(off),power),
          bool(max(off)<=.05 and power>=.50))
if step=='panels':
    sys.exit(0)

print('WD-03 positive R on all dates, also mean >=10 mm, median gain mm')


def diagnostic(label,y,ref=None):
    g,_,_ = direct(y,True)
    pos = (g>eps).all(axis=1)
    print(label,int(pos.sum()),int(sum(pos&(g.mean(axis=1)>=.01))),
          '%.5f'%(np.median(g.mean(axis=1))*1000))
    if ref is not None:
        np.testing.assert_allclose(g,ref,rtol=0,atol=eps)
        print('common cancellation, maximum paired gain discrepancy m %.3g'%np.max(abs(g-ref)))
    return g


r0 = diagnostic('no floor none',unbounded)
diagnostic('no floor shared',unbounded+.20*common,r0)
diagnostic('no floor B-only',unbounded+.20*vectors['B-only'])
safe = np.maximum(.20*signal[None,:],-baseline.min(axis=2))
bounded = baseline+safe[:,:,None]
assert np.min(bounded)>=0
rb = diagnostic('floor baseline none',baseline)
diagnostic('floor baseline feasible shared',bounded,rb)
diagnostic('floor baseline paired B-only',baseline+safe[:,:,None]*[0,1])
diagnostic('separate floors shared',np.maximum(0,unbounded+.20*common))
compare('feasible-shared',.20,bounded)
compare('feasible-B-only',.20,baseline+safe[:,:,None]*[0,1])
