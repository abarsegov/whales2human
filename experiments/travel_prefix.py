"""What can be known about ID 3735 before another marked onset?"""
from contextlib import redirect_stdout
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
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
assert stage in ('rebuild','main','timing','stress','all')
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

envelope = runpy.run_path(str(Path(__file__).with_name('travel_envelope.py')))['envelope']
eps = 1e-10


def sign(x):
    return int(x > eps) - int(x < -eps)


def bounds(start, visible, j, f):
    """The only partial median, if present, follows all completed steps."""
    n, r = divmod(len(visible), 10)
    prev, total = start, 0.
    for i in range(n):
        x = median(visible[10*i:10*i+10])
        total += abs(x-prev)
        prev = x
    low, high = total, total if n == 5 else math.inf
    if r >= 6:
        a = sorted(visible[10*n:])
        left, right = (a[r-6]+a[r-5])/2, (a[4]+a[5])/2
        low += max(left-prev, prev-right, 0.)
        if n == 4:
            high = total+max(right-prev, prev-left)
    def gain(y):
        return f-j if math.isinf(y) else abs(y-j)-abs(y-f)
    return (low, high, *sorted((gain(low), gain(high))))


def label(b):
    a, z = map(sign,b[-2:])
    return ('loss','tie','win')[a+1] if a == z else 'open'


def visible(t, start):
    if start is None:
        return 50
    return min(50,max(0,math.ceil(10*start)-1-t))


def checks():
    assert visible(10,Decimal('1.0'))==visible(10,Decimal('1.1'))==0
    assert visible(10,Decimal('1.10000001'))==1
    assert visible(10,Decimal('6'))==49 and visible(10,Decimal('6.0001'))==50
    assert visible(10,None)==50 and visible(10,Decimal('.9'))==0
    assert bounds(0,[0]*40+[1,2,3,4,5,6],2,4)==(1.5,5.5,-2,2)
    assert bounds(0,[0]*40+[1]*5,2,4)==(0,math.inf,-2,2)
    assert bounds(0,[0]*50,0,3)==(0,0,-3,-3)
    assert label(bounds(0,[],4,4))=='tie'
    assert label(bounds(0,[2]*10,3,0))=='loss'
    assert label(bounds(0,[2]*10,0,3))=='win'
    assert label(bounds(0,[],0,3))=='open'


def panel(rows,d):
    return [r for r in rows if r['day']==d]


def rebuild():
    checks()
    rows,cases,calls,sensors = collect()
    gains(rows,cases)
    assert len(cases)==68 and sum(bool(r['starts']) for r in cases)==53
    assert [len(panel(cases,d)) for d in dates]==[3,41,24]
    daily = [1000*mean(r['gain'] for r in panel(cases,d)) for d in dates]
    np.testing.assert_allclose(daily,[129.52670,16.60407,5.07474],atol=.00001,rtol=0)
    rawp = {tag:loadmat(Path(pressure)/f'sw15_{tag}prh10.mat',squeeze_me=True,
                        variable_names=['p'])['p'].astype(float) for tag in calls}
    for r in cases:
        a, b = r['key'].split('/')
        ta, tb = a.split(':')[0], b.split(':')[0]
        t,s = r['t'], r['s']
        for tag,lo,hi,w in [(ta,s-99,s,r['a_windows']), (tb,t-199,t+50,r['windows'])]:
            p = rawp[tag][lo:hi+1]
            assert len(p)==hi-lo+1 and np.isfinite(p).all()
            np.testing.assert_array_equal(p,sensors[tag][lo:hi+1])
            np.testing.assert_array_equal(np.median(p.reshape(-1,5,10),axis=2),w)
            for x,z in api['ctx']['s06']['FAULTS'].get('sw15_'+tag,[]):
                assert hi<round(10*x)-10 or lo>round(10*z)+10
        line = int(b.split(':')[1])
        begin,end = map(Decimal,r['times'][2:])
        assert t==math.floor(10*(end+1))
        other = [m.start for m in calls[tb] if m.line!=line]
        after = min((x for x in other if x>end), default=None)
        overlap = min((x for x in other if x>=begin), default=None)
        later = min((x for x in other if 10*x>t), default=None)
        assert (later is not None and 10*later<=t+50)==bool(r['starts'])
        r.update(marks=(after,overlap,later), start=r['windows'][-2][-1],
                 ticks=rawp[tb][t+1:t+51].tolist())
    print('VPF-01 parent and raw supports exact, cases 3 41 24, additional starts after issue 53')
    print('gain mm 078 090 091 equal-date',*[f'{x:+.5f}' for x in daily+[mean(daily)]])
    return cases


cases = rebuild()
if stage=='rebuild':
    sys.exit(0)

def mark(r, mode):
    m,early,later = r['marks']
    if mode=='overlap':
        return early
    if mode=='postissue':
        return later
    if m is not None and mode in ('earlier','later'):
        return m + Decimal('-.5' if mode=='earlier' else '.5')
    return m


def prefix(r, mode):
    k = visible(r['t'],mark(r,mode))
    return k//10*10 if mode=='seconds' else k


def evaluate(r, k):
    return bounds(r['start'],r['ticks'][:k],r['base'],r['pred'])


def counts(values, names):
    return '/'.join(str(values.count(n)) for n in names)


def mm(values):
    return ' '.join(f'{1000*v:+.4f}' for v in values)


def score(mode):
    print(mode,'day n preempt visible_s(0/1/2/3/4/5) win/loss/tie/open',
          'lower upper full mm | contributions win loss tie open | full-window truncated')
    stats = []
    for d in (*dates,'pooled'):
        data = cases if d=='pooled' else panel(cases,d)
        ks = [prefix(r,mode) for r in data]
        n = len(ks)
        pre = sum(mark(r,mode) is not None and 10*mark(r,mode)<=r['t'] for r in data)
        bs = [evaluate(r,k) for r,k in zip(data,ks)]
        groups = [label(b) for b in bs]
        gains = [r['gain'] for r in data]
        categories = ['win','loss','tie','open']
        parts = [sum(g for g,c in zip(gains,groups) if c==x)/n for x in categories]
        windows = [sum(g for g,k in zip(gains,ks) if (k==50)==x)/n for x in (True,False)]
        nums = [mean(b[i] for b in bs) for i in (2,3)]+[mean(gains)]+parts+windows
        assert abs(sum(parts)-nums[2])<eps and abs(sum(windows)-nums[2])<eps
        print(mode,d,n,pre,counts([k//10 for k in ks],range(6)),counts(groups,categories),mm(nums))
        if d!='pooled':
            stats.append(nums)
    print(mode,'equal-date',mm(map(mean,zip(*stats))),'all dates lower positive',all(row[0]>eps for row in stats))


if stage in ('main','all'):
    print('VPF-02')
    score('primary')
if stage=='main':
    sys.exit(0)

def latency(r):
    for k in range(51):
        cat = label(evaluate(r,k))
        if cat!='open':
            assert cat==('loss','tie','win')[sign(r['gain'])+1]
            return k
    raise AssertionError


def divergence(r, scale):
    total = 0.
    prev = r['start']
    for j in range(1,6):
        x = median(r['ticks'][10*(j-1):10*j])
        total += abs(x-prev)
        delta = total - j*r['base']/5
        if abs(delta)>=scale:
            return j,sign(delta)*sign(r['pred']-r['base'])
        prev = x
    return 0,0


def timing():
    print('VPF-03 day full win/loss/tie, earliest tick for realized wins and losses,',
          'locked before mark (truncated, full-window), no later listed mark at all')
    for d in (*dates,'pooled'):
        data = cases if d=='pooled' else panel(cases,d)
        print(d,counts([sign(r['gain']) for r in data],[1,-1,0]))
        for k in (1,-1):
            sub = [r for r in data if sign(r['gain'])==k]
            times = [latency(r) for r in sub]
            ready = [r for r,t in zip(sub,times) if t<=prefix(r,'primary')]
            full = sum(prefix(r,'primary')==50 for r in ready)
            print(d,'wins' if k==1 else 'losses',sorted(times),
                  len(ready)-full,full,sum(r['marks'][0] is None for r in sub))
    print('cm day first deviation second (1/2/3/4/5/none), before mark aligned/opposite/flat,',
          'later aligned/opposite/flat, before mark on truncated rows only aligned/opposite/flat')
    for cm in (5,2,10):
        for d in (*dates,'pooled'):
            data = cases if d=='pooled' else panel(cases,d)
            events = [divergence(r,cm/100) for r in data]
            ready,after,partial = [],[],[]
            for r,(j,direction) in zip(data,events):
                if j:
                    k = prefix(r,'primary')
                    (ready if 10*j<=k else after).append(direction)
                    if 10*j<=k<50:
                        partial.append(direction)
            print(cm,d,counts([j for j,_ in events],[1,2,3,4,5,0]),
                  *[counts(group,[1,-1,0]) for group in (ready,after,partial)])


if stage in ('timing','all'):
    timing()
if stage=='timing':
    sys.exit(0)

def crosscheck():
    for r in cases:
        previous = (0,math.inf,-math.inf,math.inf)
        for k in range(51):
            b = evaluate(r,k)
            ref = envelope(r['start'],r['ticks'][:k],r['base'],r['pred'])
            np.testing.assert_allclose(b,ref,atol=eps,rtol=0)
            for i,target in [(0,r['outcome']),(2,r['gain'])]:
                low, high = b[i:i+2]
                assert previous[i]-eps<=low<=target+eps
                assert target-eps<=high<=previous[i+1]+eps
                if k==50:
                    assert abs(low-target)<=eps and abs(high-target)<=eps
            previous = b
    print('VPF-05 two solvers, nested bounds, realized coverage and exact endpoints PASS',
          len(cases)*51,'prefixes')


if stage in ('stress','all'):
    print('VPF-04')
    for mode in ('overlap','postissue','earlier','later','seconds'):
        score(mode)
    crosscheck()
