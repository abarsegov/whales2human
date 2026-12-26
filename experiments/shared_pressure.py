"""SPX. Exact sensitivity to reuse of raw observations in fixed forecasts."""
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
import math
from pathlib import Path
import random
import runpy
from statistics import mean
import sys

import numpy as np


if not __debug__:
    raise RuntimeError('Enable assertions')
stage, upstream, table, pressure = sys.argv[1:]
assert stage in ('rebuild','support','bounds','stress','all')
source = Path(upstream)
dates = ('078','090','091')
ids = (6529,3735)
modes = ('links','6529','3735','main','audit','span')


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
    return rows,cases


def raw(r,ident):
    # Scalar reconstruction from the linked gaps and the one-second medians.
    def velocity(w):
        return (w[4]-w[0])/4
    def feature(gaps):
        a,b,c,d = map(float,gaps)
        if ident==6529:
            return math.log(c/b)
        return (abs(a-b)+abs(b-c)+abs(c-d))/(a+b+c+d)
    def sign(z):
        return (z>0)-(z<0)
    prior,now = map(velocity,r['a_windows'])
    current,future = r['windows'][-2:]
    v = velocity(current)
    delta = abs(feature(r['gaps'][0])-feature(r['gaps'][1]))
    z = delta*abs(now-v)*sign(now-prior if ident==6529 else now)
    steps = [b-a for a,b in zip([current[-1]]+future,future)]
    if ident==6529:
        return z,4*max(-v,0),sum(max(-s,0) for s in steps[:4])
    return z,5*abs(v),sum(abs(s) for s in steps)


def gains(rows,cases):
    _,labels,x,m,g,_,projection,_,y,*_ = api['inputs'](rows)
    for ident in ids:
        batch,j = divmod(ident-1,2000)
        slot,col = divmod(j,20)
        index,activity = divmod(slot,10)
        z = g[batch]*x[:,index]*m[:,activity]
        p = api['fit'](labels,z[:,None],projection,y)[0][:,col]
        parent = abs(projection[:,col]-y[:,col])-abs(p-y[:,col])
        values = [raw(r,ident) for r in cases]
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
                r['gains'] = r.get('gains',())+(gain,)


def greedy(cases):
    used = set()
    for r in cases:
        keys = {r['key'],r['reference_key']}
        if keys.isdisjoint(used):
            used.update(keys)
            yield r


def bydate(cases):
    return [[r for r in cases if r['day']==d] for d in dates]


def rebuild():
    rows,cases = collect()
    current = {r['key'] for r in cases}
    refs = {r['reference_key'] for r in cases}
    extra = sum(bool(r['starts']) for r in cases)
    assert len(current)==len(refs)==len(cases)==68 and len(current&refs)==24 and extra==53
    gains(rows,cases)
    print('SPX-01 unique reference and current counts',len(refs),len(current),'shared',len(current&refs),'further B',extra)
    for name,data,counts in [('parent',cases,[3,41,24]),('greedy',list(greedy(cases)),[2,28,20])]:
        panels = bydate(data)
        assert list(map(len,panels))==counts
        print(name,*counts)
        for k,ident in enumerate(ids):
            scores = [1000*mean(r['gains'][k] for r in panel) for panel in panels]
            if name=='parent' or k==0:
                target = ((69.43,-5.02,-4.54) if k==0 else (129.53,16.60,5.07)) if name=='parent' else (114.88,-3.47,-5.09)
                np.testing.assert_allclose(scores,target,atol=.01,rtol=0)
            print(ident,'date mm and mean',*[f'{x:+.5f}' for x in scores+[mean(scores)]])
    return cases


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
cases = rebuild()
if stage=='rebuild':
    sys.exit(0)

def conflicts(r,k):
    # Work in the two native clocks. Scale decimal annotation times to tenths.
    keys = frozenset((r['key'],r['reference_key']))
    if k=='links':
        return keys,{}
    s,t = r['s'],r['t']
    left = (s-(49 if k=='3735' else 99),s)
    right = (t-{'6529':49,'3735':49,'main':99}.get(k,199),t+(40 if k=='6529' else 50))
    def span(pair,i):
        if k!='span':
            return pair
        return (min(pair[0],*(10*Decimal(r[key][i]) for key in ('reference_times','times'))),
                max(pair[1],*(10*Decimal(r[key][i+1]) for key in ('reference_times','times'))))
    a,b = (v.split(':')[0] for v in r['key'].split('/'))
    return keys,{a:span(left,0),b:span(right,2)}


def graph(rows,k):
    adj = [0]*len(rows)
    footprints = [conflicts(r,k) for r in rows]
    counts = Counter()
    for i,j in combinations(range(len(rows)),2):
        keys,w = footprints[i]
        keys2,v = footprints[j]
        linked = bool(keys&keys2)
        assert v.keys()==w.keys()
        shared = any(max(w[tag][0],v[tag][0])<=min(w[tag][1],v[tag][1]) for tag in w)
        if shared or linked:
            counts['link' if linked else 'ticks'] += 1
            counts['shared'] += int(shared)
            counts['swap'] += int(shared and rows[i]['key'].split(':')[0]!=rows[j]['key'].split(':')[0])
            adj[i] |= 1<<j
            adj[j] |= 1<<i
    return adj,counts


def bits(z):
    while z:
        bit = z & -z
        yield bit.bit_length()-1
        z -= bit


def clusters(adj):
    mask = (1<<len(adj))-1
    sizes = []
    while mask:
        frontier = mask & -mask
        size = 0
        while frontier:
            size += frontier.bit_count()
            mask ^= frontier
            new = 0
            for i in bits(frontier):
                new |= adj[i]
            frontier = new&mask
        sizes.append(size)
    return sorted(sizes,reverse=True)

# A state retains only future exclusions, maximum count, multiplicity and
# coordinatewise attainable extrema. It forgets every other past choice.
zero = (0,1,(0.,0.),(0.,0.))


def extend(result,v):
    n,count,lo,hi = result
    return n+1,count,tuple(map(sum,zip(lo,v))),tuple(map(sum,zip(hi,v)))


def unite(x,y):
    if x is None or x[0]<y[0]:
        return y
    if x[0]>y[0]:
        return x
    return x[0],x[1]+y[1],tuple(map(min,x[2],y[2])),tuple(map(max,x[3],y[3]))


def pack(rows,adj):
    def clock(i):
        a,b = rows[i]['key'].split('/')
        return Decimal(rows[i]['times'][0 if a<b else 2])
    states = {0:zero}
    future = (1<<len(rows))-1
    for i in sorted(range(len(rows)),key=clock):
        future ^= 1<<i
        nxt = {}
        for blocked,result in states.items():
            left = blocked&future
            nxt[left] = unite(nxt.get(left),result)
            if not blocked&(1<<i):
                dest = left|(adj[i]&future)
                nxt[dest] = unite(nxt.get(dest),extend(result,rows[i]['gains']))
        states = nxt
    assert len(states)==1
    return states[0]


def brute(rows,adj):
    allsets = []
    for m in range(1<<len(rows)):
        if all(not adj[i]&m for i in bits(m)):
            allsets.append(m)
    largest = max(x.bit_count() for x in allsets)
    schedules = [x for x in allsets if x.bit_count()==largest]
    ends = [[sum(rows[i]['gains'][j] for i in bits(x)) for x in schedules] for j in (0,1)]
    return largest,len(schedules),tuple(map(min,ends)),tuple(map(max,ends))


checker = runpy.run_path(str(Path(__file__).with_name('pressure_graph.py')))['check']


def checked(rows,mode):
    adj,counts = graph(rows,mode)
    result = pack(rows,adj)
    checks = [checker(rows,mode)]
    if len(rows)<=12:
        checks.append(brute(rows,adj))
    for test in checks:
        assert result[:2]==test[:2]
        np.testing.assert_allclose(result[2:],test[2:],rtol=0,atol=1e-8)
    return result,counts,clusters(adj)


def synthetic():
    def row(i,s,t,swap=False):
        a,b = ('078c','078a') if swap else ('078a','078c')
        def key(j):
            return f'{a}:{j}/{b}:{j}'
        def times(delta):
            return [str((z+delta)/10) for z in (s+10,s+15,t-15,t-10)]
        return dict(key=key(2*i),reference_key=key(2*i+1),s=s,t=t,times=times(0),
                    reference_times=times(-50),gains=(i-1.5,2-i))
    x = row(0,200,2000)
    for y,k in ((row(1,299,2400),1),(row(1,300,2400),2),
                (row(1,2149,600,True),1),(row(1,2150,600,True),2)):
        assert checked([x,y],'main')[0][0]==k
    y = row(1,500,2500)
    y['reference_key'] = x['key']
    assert checked([x,y],'links')[0][:2]==(1,2)
    rng = random.Random(3533)
    for count in range(12):
        trial = []
        for i in range(count):
            offset = rng.randint(0,950)
            u,v = 200+offset,2000+offset+rng.randint(-2,2)
            trial.append(row(i,v,u,True) if rng.randrange(2) else row(i,u,v))
        for k in modes:
            checked(trial,k)
    print('SPX-02 synthetic contact, swapped roles and 72 subset checks passed')


def support():
    print('rule day n link_edges pressure_only_edges all_pressure_edges reversed_pressure_edges components largest max ways')
    for mode in modes:
        for d,part in zip(dates,bydate(cases)):
            # Suppress gains throughout the support-only step.
            trial = [dict(r,gains=(0.,0.)) for r in part]
            res,c,cc = checked(trial,mode)
            print(mode,d,len(part),c['link'],c['ticks'],c['shared'],c['swap'],len(cc),cc[0],*res[:2])


synthetic()
if stage in ('all','support'):
    support()
if stage=='support':
    sys.exit(0)

def bounds(rows,mode):
    results = [checked(part,mode)[0] for part in bydate(rows)]
    counts = [u[0] for u in results]
    print(mode,'input',*(len(p) for p in bydate(rows)),'max',*counts,'floor',min(counts)>=2)
    for k,ident in enumerate(ids):
        if mode.isnumeric() and mode!=str(ident):
            continue
        pairs = [(lo[k]*1000/n,hi[k]*1000/n) if n else None for n,_,lo,hi in results]
        if all(counts):
            pairs.append(tuple(map(mean,zip(*pairs))))
        else:
            pairs.append(None)
        print(ident,*['NA' if z is None else '%+.5f..%+.5f'%z for z in pairs])


if stage in ('bounds','all'):
    print('SPX-03 gain bounds in mm for 078 090 091 and equal-date mean')
    for mode in modes:
        bounds(cases,mode)

if stage in ('stress','all'):
    print('SPX-04 main connected components by size')
    for day,part in zip(dates,bydate(cases)):
        print(day,*clusters(graph(part,'main')[0]))
    print('no further B onset, retrospective only')
    bounds([r for r in cases if not r['starts']],'main')
