"""Compare timing corrections on the same matched series for each tagged animal."""
from contextlib import redirect_stdout
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
import csv
from itertools import product, islice
import math
from pathlib import Path
import runpy
from statistics import mean, median
from scipy.io import loadmat
import sys

import numpy as np


if not __debug__:
    raise RuntimeError('Enable assertions')
stage, upstream, table, pressure = sys.argv[1:]
assert stage in ('support','main','rotate','stress','plant','all','library')
source = Path(upstream)
dates = ('078','090','091')


class Local:
    """Use the pinned reader's normal hashes, allowing separate input locations."""
    def __truediv__(self,name):
        return Path(table) if name.endswith('.csv') else Path(pressure)/name


def collect():
    ctx = api['ctx']
    calls = ctx['markers'](Local())
    sensors = {t:ctx['sensors'](Local(),t) for t in calls}
    with redirect_stdout(StringIO()) as audit:
        rows = api['cohort'](calls,sensors,'main')
    info = [json.loads(line) for line in audit.getvalue().splitlines()]
    cases = [r for r in info if r['kind']=='case']
    assert list(rows)==[r['key'] for r in cases]
    for r in cases:
        a,b = r['key'].split('/')
        r['day'] = a[:3]
        assert a[:3]==b[:3]
        assert r['reference_key'].split('/')[0].split(':')[0]==a.split(':')[0]
        assert r['reference_key'].split('/')[1].split(':')[0]==b.split(':')[0]
        r['gaps'] = tuple(next(m.gaps for m in calls[b.split(':')[0]] if m.line==int(key.split(':')[-1]))
                          for key in (r['key'],r['reference_key']))
    return rows,cases,calls,sensors


def raw(r):
    # Scalar reconstruction from the linked gaps and the one-second medians.
    def velocity(w):
        return (w[4]-w[0])/4
    def feature(gaps):
        a,b,c,d = map(float,gaps)
        return (abs(a-b)+abs(b-c)+abs(c-d))/(a+b+c+d)
    def sign(z):
        return (z>0)-(z<0)
    _,now = map(velocity,r['a_windows'])
    current,future = r['windows'][-2:]
    v = velocity(current)
    delta = abs(feature(r['gaps'][0])-feature(r['gaps'][1]))
    z = delta*abs(now-v)*sign(now)
    steps = [b-a for a,b in zip([current[-1]]+future,future)]
    return z,5*abs(v),sum(abs(s) for s in steps)


def gains(rows,cases):
    _,labels,x,m,g,_,projection,_,y,*_ = api['inputs'](rows)
    ident = 3735
    batch,j = divmod(ident-1,2000)
    slot,col = divmod(j,20)
    index,activity = divmod(slot,10)
    z = g[batch]*x[:,index]*m[:,activity]
    p = api['fit'](labels,z[:,None],projection,y)[0][:,col]
    parent = abs(projection[:,col]-y[:,col])-abs(p-y[:,col])
    values = [raw(r) for r in cases]
    np.testing.assert_allclose(values,np.column_stack((z,projection[:,col],y[:,col])),rtol=0,atol=1e-10)
    for held in dates:
        train = [[v for v,r in zip(values,cases) if r['day']==d] for d in dates if d!=held]
        var = mean(mean(a*a for a,b,c in vs) for vs in train)
        beta = .8*mean(mean(a*(c-b) for a,b,c in vs) for vs in train)/var if var>1e-12 else 0
        for i,(r,(a,b,c)) in enumerate(zip(cases,values)):
            if r['day']!=held:
                continue
            forecast = max(0,b+beta*a)
            gain = abs(c-b)-abs(c-forecast)
            assert abs(gain-parent[i])<1e-9 and abs(forecast-p[i])<1e-9
            r.update(base=b, pred=forecast, outcome=c, gain=gain)


expected = {'experiments/inputs.sha256': 'dab192fd1443e1a41176ff4dabc7b92cec9c0d8bc9ca98e846005a1542174747',
    'experiments/paired_context.py': '8bad37a8550c3d3516df9ecf05f5209c45f8dab86a826e9af0aca0b0a8040526',
    'experiments/paired_quiet.py': 'c2f4124e1e051f0c7866f5a283dceb7f3e42527831cc56fb216327dd0cde6246',
    'experiments/paired_strength.py': '083ee3f5f669e58f5fb9bea3bd737fbf32b69431cd1065dc75307eb10c73d9ce',
    'experiments/paired_swing.py': 'f94d699e579600cd42e593bc060cf3ea8466818a574f9b2bc390f61d2319bcf5',
    'experiments/recipient-pace.sha256': '2f1ea3183e6a29eb35749841dbe4b6a85c52c405e36ef77b83efd2d5da542713',
    'tools/s06.py': '7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139'}
for name,digest in expected.items():
    assert sha256((source/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest,name
api = runpy.run_path(str(source/'experiments/paired_strength.py'))


reference = runpy.run_path(str(Path(__file__).with_name('mirror_check.py')))['reference']
tol = 1.e-10


def rough(m):
    g = list(map(float,m.gaps))
    assert len(g)==4 and min(g)>0
    return sum(abs(u-v) for u,v in zip(g,g[1:]))/sum(g)


def lookup(key):
    tag,num = key.split(':')
    return tag,index[tag][int(num)]


def measure(r,shift=0):
    tags,prior,now,travel,ds,clocks,intervals = [],[],[],[],[],[],[]
    for key,ref in zip(r['key'].split('/'),r['reference_key'].split('/')):
        tag,mark = lookup(key)
        tr,old = lookup(ref)
        assert tag==tr and old.end<=mark.start
        tags.append(tag)
        ds.append(abs(rough(mark)-rough(old)))
        t = math.floor((mark.end+1)*10)+shift
        s = math.floor((mark.start-1)*10)
        clocks.append(t)
        vals = []
        for lo,hi in ((s-49,s),(t-49,t+50)):
            values = sensors[tag][lo:hi+1]
            if len(values)!=hi-lo+1 or not np.isfinite(values).all():
                return None
            np.testing.assert_array_equal(values,original[tag][lo:hi+1])
            for x,y in api['ctx']['s06']['FAULTS'].get('sw15_'+tag,[]):
                assert hi<round(10*x)-10 or lo>round(10*y)+10
            intervals.append((tag,lo,hi))
            vals.append(np.median(values.reshape(-1,10),axis=1))
        before,at = vals
        prior.append((before[4]-before[0])/4)
        now.append((at[4]-at[0])/4)
        travel.append(sum(abs(np.diff(at[4:]))))
    h = np.sign(prior[::-1])*np.abs(np.subtract(now,prior[::-1]))
    j = 5*np.abs(now)
    assert clocks[1]==r['t']+shift
    if shift==0:
        z,b,c = raw(r)
        np.testing.assert_allclose([ds[1]*h[1],j[1],travel[1]],[z,b,c],atol=tol,rtol=0)
    offsets = {y:Decimal(str(d)) for x,y,d in api['q']['PAIRS']}
    return dict(date=r['day'],h=h,j=j,y=travel,d=ds,t=clocks[1],tag=tags[1],
                order=Decimal(r['times'][0])-offsets.get(tags[0],0),windows=intervals,
                keys=(r['key'],r['reference_key']),parent=r['pred'])


def sample(shift=0):
    return [m for r in cases if (m:=measure(r,shift)) is not None]


def sizes(data):
    return [sum(r['date']==day for r in data) for day in dates]


rows,cases,calls,sensors = collect()
gains(rows,cases)
assert len(cases)==68
score = [mean(r['gain'] for r in cases if r['day']==d)*1000 for d in dates]
np.testing.assert_allclose(score,[129.52670,16.60407,5.07474],atol=1e-5,rtol=0)
print('WT-01 parent B gains mm',*['%.5f'%x for x in score])
index = {t:{m.line:m for m in seq} for t,seq in calls.items()}
original = {tag:loadmat(Path(pressure)/f'sw15_{tag}prh10.mat',squeeze_me=True,
                         variable_names=['p'])['p'].astype(float) for tag in calls}
data = sample()
print('common support',sizes(data),'losses',68-len(data),'raw ticks exact')
assert min(sizes(data))>=2
assert [sum(r['day']==d for r in cases) for d in dates]==[3,41,24]
print('recipient counts',[(tag,sum(r['tag']==tag for r in data)) for tag in sorted(calls)])
with open(table,newline='') as f:
    meta = {tag:set() for tag in calls}
    for line in csv.DictReader(f):
        tag = line['Tag'][2:]
        if tag in meta:
            meta[tag].add((line['Name'],line['Unit']))
assert all(len(v)==1 for v in meta.values())
for which in (0,1):
    members = {d:{next(iter(labels))[which] for tag,labels in meta.items() if tag.startswith(d)}
               for d in dates}
    print(('wearers','units')[which],'distinct totals',len(set.union(*members.values())),
          'training dates free of each test group',
          [[x for x in dates if x!=d and members[d].isdisjoint(members[x])] for d in dates])
if stage=='support':
    sys.exit(0)

def ratio(top,bottom):
    return np.divide(top,bottom,out=np.zeros(np.broadcast_shapes(top.shape,bottom.shape)),
                     where=bottom>1.e-12)


class Design:
    def __init__(self,data):
        self.data = data
        self.n = len(data)
        self.group = np.array([dates.index(r['date']) for r in data])
        self.averages = np.stack([(self.group==k)/n for k,n in enumerate(sizes(data))])
        self.w = self.averages.mean(axis=0)
        self.h,self.j,self.y,self.d = [np.array([r[k] for r in data]) for k in ('h','j','y','d')]
        assert min(sizes(data))>=2

    def predict(self,d=None,y=None):
        # batch, row, role. Strictly training-only weighted Gram-Schmidt for H,HD.
        d = self.d[None,:,1:] if d is None else d
        y = self.y[None] if y is None else y
        out = np.empty((max(len(d),len(y)),self.n,2,3))
        h = self.h[None]
        z = h*d
        residual = y-self.j
        for k in range(3):
            test = self.group==k
            train = (self.averages[(k+1)%3]+self.averages[(k+2)%3])/2
            def dot(a,b):
                return np.sum(train[None,:,None]*a*b,axis=1,keepdims=True)
            hh = dot(h,h)
            q = z-h*ratio(dot(h,z),hh)
            assert abs(dot(q,h)).max()<1e-8
            base = h*ratio(dot(h,residual),hh)
            timing = z*ratio(dot(z,residual),dot(z,z))
            joint = base+q*ratio(dot(q,residual),dot(q,q))
            for i,adj in enumerate((base,timing,joint)):
                out[...,i][:,test,:] = np.maximum(0,self.j[test]+.8*adj[:,test,:])
        return out

    def losses(self,d=None,y=None,verify=False):
        forecasts = self.predict(d,y)
        y = self.y[None] if y is None else y
        if verify:
            t = self.d[None,:,1:] if d is None else d
            for k in range(min(2,len(forecasts))):
                sample = [(self.data[i]['date'],*self.h[i],*self.j[i],*y[k%len(y),i])
                          for i in range(self.n)]
                for role in (0,1):
                    truth = np.asarray(reference(sample,t[k%len(t),:,role%t.shape[2]]))
                    np.testing.assert_allclose(forecasts[k,:,role],
                        truth[:,role*3:role*3+3],atol=1e-9,rtol=0)
        matrix = np.concatenate((np.broadcast_to(self.j[None,:,:,None],
                                 forecasts.shape[:3]+(1,)),forecasts),axis=3)
        return abs(y[...,None]-matrix)

    def summary(self,d=None,y=None,verify=False):
        errors = self.losses(d,y,verify)
        daily = np.einsum('gn,bnrc->bgrc',self.averages,errors)
        gain = daily[:,:,:,1]-daily[:,:,:,3]
        bgain = gain[:,:,1]
        diff = bgain-gain[:,:,0]
        score = np.column_stack([bgain.mean(axis=1),diff.mean(axis=1)])
        passed = ((score[:,0]>=.05*daily[:,:,1,1].mean(axis=1)) & (score[:,1]>=.01)
                  & (bgain>tol).all(axis=1) & (diff>tol).all(axis=1))
        return daily,score,passed


def mm(vals):
    return ' '.join(f'{1000*x:+.5f}' for x in vals)


def show(label,obj,d=None,detail=False):
    daily,score,passed = obj.summary(d,verify=True)
    for name,loss in zip((*dates,'equal'),[*daily[0],daily[0].mean(axis=0)]):
        a,b = loss
        ga,gb = loss[:,1]-loss[:,3]
        if detail:
            print(label,name,mm([*a,*b,ga,gb,gb-ga]))
    if not detail:
        print(label,sizes(obj.data),mm(score[0]),'passed',bool(passed[0]))
    else:
        print('mean H minus joint as % of H MAE',*[f'{x:+.4f}' for x in 100*np.array([ga,gb])/loss[:,1]])
        print('mean J minus timing, J minus H mm',mm([a[0]-a[2],b[0]-b[2],a[0]-a[1],b[0]-b[1]]))
        print('WT-02 passed',bool(passed[0]))
    return score[0]


main = Design(data)
if stage in ('main','all'):
    if len(data)==68:
        np.testing.assert_allclose(main.predict()[0,:,1,1],
                                   [r['parent'] for r in data],atol=1e-9,rtol=0)
    print('WT-02 mm MAE for A then B J/H/HD/H+HD, incremental A, incremental B, B minus A')
    show('main',main,detail=True)
if stage=='main':
    sys.exit(0)

def rotate():
    ids = [np.array(sorted((i for i,r in enumerate(data) if r['tag']==tag),
                            key=lambda i:(data[i]['t'],data[i]['keys'])))
           for tag in sorted(calls)]
    ids = [g for g in ids if len(g)]
    counts = [len(g) for g in ids]
    total = math.prod(counts)
    if total<=250000:
        iterator = product(*(range(n) for n in counts))
    else:
        rng = np.random.default_rng(373526)
        iterator = iter([(0,)*len(ids),*rng.integers(counts,size=(9999,len(ids)))])
    scores,passes = [],0
    while batch:=list(islice(iterator,384)):
        shifts = np.asarray(batch)
        moved = np.empty((len(batch),len(data),1))
        for k,g in enumerate(ids):
            take = (np.arange(len(g))-shifts[:,k,None])%len(g)
            moved[:,g,0] = main.d[g[take],1]
        _,v,p = main.summary(moved,verify=not scores)
        scores.append(v)
        passes += sum(p)
    z = np.concatenate(scores)
    np.testing.assert_allclose(z[0],main.summary()[1][0],atol=tol,rtol=0)
    better = (z>=z[0]-tol).sum(axis=0)
    print('WT-03 rotations support, evaluated, WT-02 passes',total,len(z),int(passes))
    for k,label in enumerate(('B','B-A')):
        print(label,'observed, min/q05/median/q95/max mm',mm([z[0,k],*np.quantile(z[:,k],[0,.05,.5,.95,1])]),
              'at least',better[k],'fraction %.6f'%(better[k]/len(z)))
    print('WT-03 rotation rule',bool(np.all(better/len(z)<=.05)))


if stage in ('rotate','all'):
    rotate()
if stage=='rotate':
    sys.exit(0)

def independent(data):
    result = []
    marked = set()
    used = []
    for r in sorted(data,key=lambda row:(row['date'],row['order'],row['keys'])):
        if not marked.isdisjoint(r['keys']):
            continue
        if any(t==s and max(l,i)<=min(u,j) for t,l,u in r['windows'] for s,i,j in used):
            continue
        marked.update(r['keys'])
        used.extend(r['windows'])
        result.append(r)
    return result


def stress():
    print('WT-04 support by date, gains B and B-A in mm, WT-02 gate')
    results = [show('A-copy',main,main.d[None,:,:1]),show('own-copy',main,main.d[None])]
    early,late = sample(-5),sample(5)
    same = set.intersection(*[{r['keys'] for r in ds} for ds in (data,early,late)])
    for name,ds in (('-0.5',early),('+0.5',late),('disjoint',independent(data))):
        if name!='disjoint':
            ds = [r for r in ds if r['keys'] in same]
        if min(sizes(ds))>=2:
            results.append(show(name,Design(ds)))
        else:
            print(name,'insufficient',sizes(ds))
    deleted = []
    for i in range(len(data)):
        ds = data[:i]+data[i+1:]
        if min(sizes(ds))>=2:
            deleted.append(Design(ds).summary()[1][0])
    if deleted:
        z = np.array(deleted)
        results.extend(z)
        print('deletions',len(z),'positive counts',*np.sum(z>tol,axis=0),
              'min B B-A',mm(z.min(axis=0)),'max',mm(z.max(axis=0)))
    print('WT-04 positive throughout',bool((np.array(results)>tol).all()))


if stage in ('stress','all'):
    stress()
if stage=='stress':
    sys.exit(0)

def plant():
    x = main.h*main.d[:,1:]
    w = main.w[:,None]
    orth = x-main.h*ratio(np.sum(w*x*main.h,axis=0),np.sum(w*main.h**2,axis=0))
    scale = np.sqrt(np.sum(w*orth**2,axis=0))
    assert np.min(scale)>1e-6
    signal = orth/scale
    np.testing.assert_allclose(np.sum(w*signal*main.h,axis=0),0,atol=1e-10,rtol=0)
    rng = np.random.default_rng(2603735)
    n = 500
    noise = (.20*rng.standard_normal((n,len(data),1))
             +.20*rng.standard_normal((n,len(data),2))
             +.10*rng.standard_normal((n,3,1))[:,main.group,:])
    print('WT-05 planted RMS in m, WT-02 pass count / 500, median B and B-A mm')
    for name,vector in (('none',np.zeros_like(signal)),('shared',signal[:,1:]),
                        ('B-only',signal*np.array([0,1]))):
        for m in ([0.] if name=='none' else [.05,.10,.20]):
            target = np.maximum(0,main.j+noise+m*vector)
            _,score,passed = main.summary(y=target,verify=True)
            print(name,m,sum(passed),mm(np.median(score,axis=0)))


if stage in ('plant','all'):
    plant()
