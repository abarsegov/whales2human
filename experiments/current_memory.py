"""Paired stress tests of the R33 decision rules on known inputs only."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.stats import t as student

mode,base = sys.argv[1:]
if not __debug__ or mode not in ('support','circle','smooth','all'):
    raise ValueError('enable assertions, select support, circle, smooth or all')
root = Path(base)
folder = root/'experiments/gulf-course-new-dates'
obs = root/'distances.csv'
buoy = root/'experiments/gulf-water/measured/M01-currents.csv.gz'
for path,digest in [
    (obs, '6820c3f0ce14d4a1d49f2955c927fb591631889a3eb1f2bdc7e4483a710a0d8b'),
    (buoy, '521e2b41ddf7d4e051c665603f952b9d6560405e26443b38577e1df6633d64ca'),
    (folder/'same_way.py','7f394058d843c36c6c517474bb6cb1ceeb3d95277e98f60f5f18cda5e2d7581f'),
    (folder/'rho.csv','5d8b9975264c1ca8df91236a021942c4bcf648a0e361c0a004d53d97217a8e65'),
    (folder/'tides.json','9b807db58d18cbae48252b314429610ce387238aa83332059c9de23eff403049')]:
    raw = path.read_bytes()
    assert sha256(raw if path==buoy else raw.replace(b'\r\n',b'\n')).hexdigest()==digest,path
api = runpy.run_path(str(folder/'same_way.py'))
known = api['read'](obs)
tm,flow = api['buoy'](buoy)
assert len(known)==2186 and np.all(tm==tm.astype(int)) and len(set(tm))==len(tm)
measured = dict(zip(tm.astype(int),flow))
pi2 = 2*np.pi
N = 200


def primitive(t,smooth):
    a = pi2*t
    if smooth:
        return (1-np.cos(a)+1j*(np.sin(a)-np.sin(2*a)/2)/np.sqrt(2))/pi2
    return np.expm1(1j*a)/(1j*pi2)


def verify():
    for smooth in (False,True):
        u = (np.arange(20000)+.5)/20000
        def wave(t):
            a = pi2*t
            if smooth:
                return np.sin(a)+1j*(np.cos(a)-np.cos(2*a))/np.sqrt(2)
            return np.exp(1j*a)
        assert abs(wave(u).mean())<1.e-12
        assert abs(np.mean(abs(wave(u))**2)-1)<1.e-12
        for lo,hi in ((0,1),(.03,.17),(.28,.91),(.905,1),(.0,.075)):
            integral = primitive(hi,smooth)-primitive(lo,smooth)
            assert abs(wave(lo+u*(hi-lo)).mean()*(hi-lo)-integral)<1.e-8
        assert abs(primitive(1,smooth)-primitive(0,smooth))<1.e-12


def coverage():
    out,pieces,backtracks = [],[],Counter()
    for w in known:
        if not w['d'] or w['true'] is None:
            continue
        dt = (w['hi']-w['lo'])/60
        assert dt>0
        left,right = w['h']-dt/2,w['h']+dt/2
        start,end = [round(t) if abs(t-round(t))<1.e-9 else t for t in (left,right)]
        hours = range(int(np.floor(start)),int(np.ceil(end)))
        for offset in (0,17544,8784):
            if all(k-offset in measured for k in hours):
                break
        else:
            backtracks['missing']+=1
            continue
        backtracks[offset]+=1
        for k in hours:
            lo,hi = max(start-k,0),min(end-k,1)
            pieces.append((len(out),(w['place'],k),measured[k-offset],lo,hi,dt))
        out.append(w)
    return out,pieces,backtracks


def energy(v):
    return np.sqrt(np.mean(abs(v)**2))


verify()
W,chunks,bk = coverage()
key = {v:i for i,v in enumerate(sorted({x[1] for x in chunks}))}
ridx = np.array([x[0] for x in chunks])
cell = np.array([key[x[1]] for x in chunks])
mean_velocity = np.zeros(len(W),complex)
coeffs = np.zeros((2,len(chunks)),complex)
lengths = np.zeros(len(W))
for ix,(i,_,v,l,h,duration) in enumerate(chunks):
    lengths[i]+=(h-l)/duration
    mean_velocity[i]+=v*(h-l)/duration
    for smooth in (0,1):
        coeffs[smooth,ix] = (primitive(h,smooth)-primitive(l,smooth))/duration
np.testing.assert_allclose(lengths,1,atol=1e-9,rtol=0)
assert all(len(set(offsets))==1 for offsets in [
    [v for t,site,v,l,h,duration in chunks if site==k] for k in key])
print('CM-02 known, ranged+compass, usable tracks, site-hours, additional pieces',
      len(known),sum(bool(w['d']) and w['true'] is not None for w in known),
      len(W),len(key),len(chunks)-len(W))
print('time mapping',dict(bk),'M01 full RMS %.5f track mean RMS %.5f m/s'%
      (energy(flow),energy(mean_velocity)))
print('hourly mean and RMS of added field, numerical integrals and coverage PASS')

class Links:
    def __init__(self,pairs,rows):
        index = {id(w):i for i,w in enumerate(rows)}
        self.pairs = pairs
        self.a,self.b = np.array([(index[id(a)],index[id(b)]) for a,b in pairs]).T
        self.factor = np.cos(np.radians([a['b']-b['b'] for a,b in pairs]))
        self.u = api['stretches'](pairs)
        self.m = max(self.u)+1

    def product(self,z):
        return self.factor*z[self.a]*z[self.b]

    def point(self,s):
        num,den = api['even'](np.bincount(self.u,s),np.bincount(self.u,abs(s)))
        return num.sum()/den.sum()


def draw_counts(m):
    draw = np.random.default_rng(5).integers(m,size=(4000,m))
    counts = np.zeros((4001,m))
    counts[0] = 1
    np.add.at(counts,(np.arange(1,len(counts))[:,None],draw),1)
    return counts


def eff(den):
    n = den.sum()**2/(den@den)
    return n,student.ppf(.975,max(n-1,1))/1.96


def endpoints(v,t):
    lo,hi = np.quantile(v[1:],[.025,.975])
    return v[0],v[0]+(lo-v[0])*t,v[0]+(hi-v[0])*t


P = Links(api['pairs'](W),W)
Q = Links(api['later'](W),W)
L = [Links(api['later'](W,lag=lag),W) for lag in ((.2,1),(1,2))]
print('P Q short1 short2 pairs',*[len(x.a) for x in (P,Q,*L)])
unit = api['stretches'](P.pairs+Q.pairs)
gp,gq = np.split(unit,[len(P.a)])
M = max(unit)+1
one,joint = draw_counts(P.m),draw_counts(M)
rho = api['hours'](Q.pairs)
cosine = api['basis'](Q.pairs,'mix')[:,0]
scale = np.array([w['e'] for w in W])
angles = np.radians([w['true'] for w in W])
ranges = np.array([w['d'] for w in W])
turns = np.array([w['turn'] for w in W])


def evaluate(z):
    x,y = P.product(z),Q.product(z)
    num,den = api['even'](np.bincount(P.u,x),np.bincount(P.u,abs(x)))
    sz1,t1 = eff(den)
    direct = endpoints((one@num)/(one@den),t1)
    a,b = api['even'](np.bincount(gp,x,minlength=M),np.bincount(gp,abs(x),minlength=M))
    d = np.bincount(gq,abs(y),minlength=M)
    inv = np.where(d>0,1/np.sqrt(np.maximum(d,1.e-9)),0.)
    def agg(v):
        return joint@(np.bincount(gq,v,minlength=M)*inv)
    ma,ta = eff(b)
    mb,tb = eff(d*inv)
    t = max(ta,tb)
    same = (joint@a)/np.maximum(joint@b,1e-9)
    implied = agg(y*rho)/(agg(abs(y)*rho**2)+1e-9)
    c1,c2,c3 = agg(abs(y)*cosine**2)+1e-9,agg(abs(y)*cosine),agg(abs(y))+1e-9
    mixed = ((c3-c2)*agg(y*cosine)+(c1-c2)*agg(y))/(c1*c3-c2*c2)
    together = endpoints(same,t)
    estimates = [[together,endpoints(pred,t),endpoints(pred-same,t)] for pred in (implied,mixed)]
    return direct,sz1,np.array(estimates),min(ma,mb)


def short(z):
    return [lag.point(lag.product(z)) for lag in L]


def verify_metrics(v):
    changes = [w|{'turn':t} for w,t in zip(W,v)]
    p,q = api['pairs'](changes),api['later'](changes)
    z = np.clip(v/scale,-3,3)
    first,a,second,b = evaluate(z)
    np.testing.assert_allclose((*first,a),api['answer'](*api['parts'](p,api['stretches'](p))),
                               atol=1e-9,rtol=0)
    for k,kind in enumerate(('mean','mix')):
        result,worth = api['water'](p,q,kind)
        np.testing.assert_allclose(second[k],result,atol=1e-9,rtol=0)
        assert abs(b-worth)<1e-9
    return changes,p


verify_metrics(turns)
base_z = np.clip(turns/scale,-3,3)
first,a,second,b = evaluate(base_z)
print('retained historical supports, short-lag likeness',
      *['%.5f'%v for v in (a,b,*short(base_z))])
print('retained historical simultaneous, measured inferred, mix inferred',
      *['%.5f'%v for v in (first[0],second[0,1,0],second[1,1,0])])
if mode=='support':
    sys.exit(0)

def stranger_slots():
    rng = np.random.default_rng(0)
    day = np.array([w['day'] for w in W])
    ear = np.array([w['ear'] for w in W])
    ray = np.array([w['b'] for w in W])
    options = np.zeros((len(P.a),2000,2),dtype=np.int32)
    fixed = np.zeros_like(options)
    for i,(a,b) in enumerate(zip(P.a,P.b)):
        for side,(stay,go) in enumerate(((a,b),(b,a))):
            eligible = ((ear==ear[go]) & (abs(day-day[go])>=3)
                        & (abs((ray-ray[go]+180)%360-180)<=20))
            if eligible.any():
                options[i,:,side] = rng.choice(np.flatnonzero(eligible),2000)
                fixed[i,:,side] = stay
            else:
                options[i,:,side] = -1
    flip = rng.random(options.shape[:2])<.5
    keep = np.where(flip,fixed[:,:,0],fixed[:,:,1])
    other = np.where(flip,options[:,:,0],options[:,:,1])
    factor = np.cos(np.radians(ray[keep]-ray[other]))*(other>=0)
    return keep,other,factor


stay,go,cosines = stranger_slots()


def stranger_test(z):
    pair = P.product(z)
    v = cosines*z[stay]*z[go]
    sims = v.sum(axis=0)/np.maximum(abs(v).sum(axis=0),1e-9)
    return float(np.mean(sims>=pair.sum()/abs(pair).sum())),sims


def spot(v):
    changes,p = verify_metrics(v)
    old = api['strangers'](p,changes)[0]
    np.testing.assert_allclose(old,stranger_test(np.clip(v/scale,-3,3))[1],atol=1e-9,rtol=0)


rng = np.random.default_rng(330026)
original = np.array([w['turn'] for w in known])
days = np.array([w['day'] for w in known])
ears = np.array([w['ear'] for w in known])
donors = []
for w in W:
    ix = np.flatnonzero((ears==w['ear']) & (abs(days-w['day'])>=3))
    donors.append(original[rng.choice(ix,N)])
random_turns = np.array(donors).T
phases = np.exp(1j*rng.uniform(0,pi2,(N,len(key))))
axis = np.exp(1j*angles)
factor = np.degrees(60./ranges)
base_turns = random_turns+(mean_velocity*axis).real*factor
historical_short = short(base_z)


def simulate(smooth,speeds):
    field = np.zeros((len(W),N),complex)
    np.add.at(field,ridx,coeffs[smooth,:,None]*phases[:,cell].T)
    added = (field.T*axis).real*factor
    print('CM-04 smooth' if smooth else 'CM-03 circle','track-averaged unit RMS %.6f'%energy(field))
    print('speed low_support_T1 T2 both_supported both_lag_intervals_negative',
          'reached_strangers all_pass first_pass medians_T1 measured mix short1 short2 material short_match')
    for speed in speeds:
        turns = base_turns+speed*added
        out = []
        passed = []
        for i,v in enumerate(turns):
            z = np.clip(v/scale,-3,3)
            same,w1,lag,w2 = evaluate(z)
            rejected = bool((lag[:,2,2]<0).all())
            possible = w1>=12 and w2>=14 and same[1]>0 and rejected
            if possible and stranger_test(z)[0]<=.025:
                passed.append(i)
            out.append([w1<12,w2<14,w1>=12 and w2>=14,rejected,possible,
                        same[0],lag[0,1,0],lag[1,1,0],*short(z)])
        for i in sorted(set([0]+passed[:1])):
            spot(turns[i])
        out = np.array(out)
        mids = np.median(out[:,5:],axis=0)
        print('%.2f'%speed,*out[:,:5].sum(axis=0).astype(int),len(passed),
              passed[0] if passed else '-',*['%+.5f'%v for v in mids],
              bool(len(passed)>=20 and mids[0]>=.22),bool(max(abs(mids[-2:]-historical_short))<=.10),
              flush=True)


if mode in ('circle','all'):
    simulate(0,(0.,.1,.2,.4,.8,1.2))
if mode in ('smooth','all'):
    simulate(1,(.4,.8,1.2))
print('direct parent checks PASS')
