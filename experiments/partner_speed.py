"""Fixed value-displacement and timing controls for the paired pressure study."""
from hashlib import sha256
from itertools import product, islice
from pathlib import Path
from math import prod, floor
import runpy
import sys
import numpy as np

stage, parent, csv, pressure = sys.argv[1:]
assert stage in ('support','fit','rotate','plant','all','library')
if not __debug__:
    raise ValueError('assertions required')
base = Path(__file__).resolve().parent
for f,digest in [('whose_travel.py','43b3e85a05cada931e869d2c7554f11f278f9244140fad7c7dfa40932b0f2720'),
                 ('mirror_check.py','c4925471c009e5d88b631bf759e1505e63df98955ed009c6e54bfab58e4ef22a')]:
    assert sha256((base/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest
sys.argv[1] = 'library'
w = runpy.run_path(str(base/'whose_travel.py'))
dates = w['dates']
delays = (0,5,10,20,60)
tol = 1.e-10
faults = w['api']['ctx']['s06']['FAULTS']


def velocity(tag,t):
    if t<49 or t>=len(w['sensors'][tag]):
        return
    obs = w['sensors'][tag][t-49:t+1]
    raw = w['original'][tag][t-49:t+1]
    if not np.isfinite(obs).all() or not np.array_equal(obs,raw):
        return
    if any(t>=round(10*x)-10 and t-49<=round(10*y)+10 for x,y in faults.get('sw15_'+tag,[])):
        return
    v = np.median(obs.reshape(5,10),axis=1)
    return (v[-1]-v[0])/4


def row(r):
    (ta,ma),(tb,mb) = [w['lookup'](k) for k in r['keys'][0].split('/')]
    sa,sb = [floor(10*(m.start-1)) for m in (ma,mb)]
    assert (ta,sa-49,sa) in r['windows'] and (tb,sb-49,sb) in r['windows']
    offset = {y:float(d) for x,y,d in w['api']['q']['PAIRS']}
    assert sa/10-offset.get(ta,0)<r['t']/10-offset.get(tb,0) and sb<r['t']
    a = [velocity(ta,sa-10*delay) for delay in delays]
    v,b = velocity(tb,r['t']),velocity(tb,sb)
    if None in (v,b,*a):
        return
    assert abs(r['j'][1]-5*abs(v))<tol
    assert abs(r['h'][1]-np.sign(a[0])*abs(v-a[0]))<tol
    extra = [(ta,sa-10*d-49,sa-10*d) for d in delays[1:]]
    return r | dict(speed=a,v=v,g=np.sign(b)*abs(v-b),windows=r['windows']+extra)


assert len(w['data'])==68
data = [r for item in w['data'] if (r:=row(item)) is not None]
print('VT-01 delays',*delays,'common',w['sizes'](data),'lost',68-len(data))
if min(w['sizes'](data))<2:
    raise SystemExit('stop for support')
distinct = w['independent'](data)
print('disjoint including stale windows',w['sizes'](distinct))
if stage=='support':
    sys.exit(0)

reference = runpy.run_path(str(base/'speed_scalar.py'))['predict']
rank_issues = 0


def mm(vals):
    return ' '.join('%+.5f'%(v*1000) for v in vals)


class Forecast:
    def __init__(self,rows):
        self.rows = rows
        self.days = [r['date'] for r in rows]
        self.groups = np.asarray([dates.index(d) for d in self.days])
        self.avg = np.stack([(self.groups==k)/n for k,n in enumerate(w['sizes'](rows))])
        self.j,self.g,self.v,self.a,self.d,self.y = np.array([
            [r['j'][1],r['g'],r['v'],r['speed'][0],r['d'][1],r['y'][1]] for r in rows]).T

    def score(self,a=None,d=None,y=None,check=False):
        global rank_issues
        a,d,y = np.broadcast_arrays(
            *[np.atleast_2d(k) for k in (self.a if a is None else a,
                     self.d if d is None else d,self.y if y is None else y)])
        h = np.sign(a)*abs(self.v-a)
        j,g = self.j[None],self.g[None]
        results = np.zeros((*h.shape,5))
        results[:,:,0] = j
        for k in range(3):
            keep = self.groups==k
            weights = (self.avg[(k+1)%3]+self.avg[(k+2)%3])/2

            def dot(p,q):
                return (weights*p*q).sum(axis=1,keepdims=True)

            def project(p,q):
                scale = dot(p,p)
                if np.any(scale<1e-18):
                    rank_issues += int(np.sum(scale<1e-18))
                    raise ArithmeticError('rank issue in fixed design')
                return p*(dot(p,q)/scale)

            residual = y-j
            adj = project(h,residual)
            results[:,keep,1] = np.maximum(0,j[:,keep]+.8*adj[:,keep])
            total = 0.
            terms = []
            for i,raw in enumerate((j,g,h,h*d)):
                q = raw
                for p in terms:
                    q = q-project(p,q)
                terms.append(q)
                total = total+project(q,residual)
                if i>0:
                    results[:,keep,i+1] = np.maximum(0,j[:,keep]+.8*total[:,keep])
        if check:
            for i in sorted({0,len(y)-1}):
                rows = list(zip(self.days,self.j,self.g,h[i],d[i],y[i]))
                np.testing.assert_allclose(results[i,:,1:],reference(rows),rtol=0,atol=1e-8)
        loss = abs(y[...,None]-results)
        daily = self.avg@loss
        gain = daily[:,:,2:4]-daily[:,:,3:]
        delta = gain.mean(axis=1)
        ok = ((delta>=.010)&(delta>=.05*daily[:,:,2:4].mean(axis=1))
              &(gain>tol).all(axis=1))
        return delta,ok,daily,loss


main = Forecast(data)
aligned,gate,errors,raw = main.score(check=True)
observed = aligned[0]
if len(data)==68:
    assert abs((errors[0,:,0]-errors[0,:,1]).mean()-.03853776)<1e-8


def fit():
    print('VT-02 MAE mm J/H/Own/Both/Timing, motion and timing gains')
    for day,e in zip((*dates,'equal','row'),[*errors[0],errors[0].mean(0),raw[0].mean(0)]):
        print(day,mm([*e,*(e[2:4]-e[3:])]))
    print('relative %',mm(observed/errors[0].mean(0)[2:4]/10),'size and sign',gate[0])
    z = []
    for i in range(len(data)):
        remaining = data[:i]+data[i+1:]
        if min(w['sizes'](remaining))>=2:
            z.append(Forecast(remaining).score(check=True)[0][0])
    z = np.asarray(z)
    print('delete-one',len(z),'positive',(z>tol).sum(axis=0),'min',mm(z.min(0)),'max',mm(z.max(0)))
    if min(w['sizes'](distinct))<2:
        print('disjoint unassessable')
    else:
        print('disjoint',mm(Forecast(distinct).score(check=True)[0][0]))
    print('rank issues',rank_issues)


if stage in ('fit','all'):
    fit()
if stage=='fit':
    sys.exit(0)

def rotations():
    stale = np.array([r['speed'] for r in data]).T
    val = main.score(a=stale,check=True)[0]
    np.testing.assert_allclose(val[0],observed,atol=tol,rtol=0)
    for sec,gain in zip(delays,val):
        print('delay',sec,'gains mm',mm(gain),'aligned minus this',mm(observed-gain))
    print('VT-03 stale margin',np.all(observed-val[1:]>=.005,axis=0))
    columns = [np.array(sorted((i for i,r in enumerate(data) if r['tag']==tag),
               key=lambda i:(data[i]['t'],data[i]['keys']))) for tag in sorted(w['calls'])]
    counts = [len(c) for c in columns]
    assert min(counts)>0 and len(counts)==6
    moves = product(*(range(n) for n in counts))
    scores = []
    while batch:=list(islice(moves,384)):
        ix = np.zeros((len(batch),len(data)),int)
        for k,c in enumerate(columns):
            ix[:,c] = c[(np.arange(len(c))-np.array(batch)[:,k,None])%len(c)]
        first = not scores
        byspeed = main.score(a=main.a[ix],check=first)[0]
        bytiming = main.score(d=main.d[ix],check=first)[0]
        np.testing.assert_allclose(bytiming[:,0],observed[0],atol=tol,rtol=0)
        scores.append(np.column_stack((byspeed,bytiming[:,1])))
    s = np.vstack(scores)
    assert len(s)==prod(counts)
    np.testing.assert_allclose(s[0],observed[[0,1,1]],atol=tol,rtol=0)
    print('rotations',counts,len(s),'rank issues',rank_issues)
    for name,x in zip(('a-motion','a-timing','D-timing'),s.T):
        n = int((x>=x[0]-tol).sum())
        print(name,'aligned, min, p05, median, p95, max mm',mm([x[0],*np.quantile(x,[0,.05,.5,.95,1])]),
              'at least',n,'fraction %.6f'%(n/len(x)),'pass',n/len(x)<=.025)


if stage in ('rotate','all'):
    rotations()
if stage=='rotate':
    sys.exit(0)

def plant():
    wgt = main.avg.mean(0)
    rng = np.random.default_rng(260126)
    noise = (.2*rng.standard_normal((500,len(data)))
             +.1*rng.standard_normal((500,3))[:,main.groups])
    h = np.sign(main.a)*abs(main.v-main.a)
    def orthogonal(raw,*covariates):
        x = np.column_stack(covariates)
        s = np.sqrt(wgt)
        z = raw-x@np.linalg.lstsq(x*s[:,None],raw*s,rcond=1e-10)[0]
        rms = np.sqrt(np.dot(wgt,z*z))
        assert rms>1e-6
        z = z/rms
        assert np.max(abs(x.T@(wgt*z)))<1e-9
        return z
    m = orthogonal(h,main.j,main.g)
    t = orthogonal(h*main.d,main.j,main.g,h)
    print('VT-04 scenario, m RMS, motion and timing gates out of 500, median gains mm')
    for label,z in (('noise',0),('motion',m),('timing',t)):
        for amplitude in ([0] if label=='noise' else [.10,.20]):
            y = np.maximum(0,main.j+noise+amplitude*z)
            gain,passes,*_ = main.score(y=y,check=True)
            print(label,amplitude,*passes.sum(0),mm(np.median(gain,axis=0)))
    print('reference checks PASS, rank issues',rank_issues)


if stage in ('plant','all'):
    plant()
