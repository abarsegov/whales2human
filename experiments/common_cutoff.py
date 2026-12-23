"""CU-01. python -I common_cutoff.py DATA_ROOT, from experiments/."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import sha1
from importlib.util import spec_from_file_location, module_from_spec
from itertools import pairwise
from math import log1p, log
import os
from pathlib import Path
import sys

for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[var] = '1'
import numpy as np

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Enable assertions')
for fname,digest in [('click-edge/score.py','90011815281c8653aa3ca6385207c578a24f084c'),
                     ('translator/sensors.sha256','1f0e4342b66da34475bf528a455ea50086b9ed3d'),
                     ('off-beat/score.py','cc68a06b45715e677409f2cefd665d815bd6fff3'),
                     ('wearer_join.py','1c6f10c8dadcbbe28dacc21f43ad1d014ede2110'),
                     ('wearer-join.sha256','c5ff1c96b278a75efd370ea2d82020367efe4a53')]:
    b = (HERE/fname).read_bytes()
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==digest
spec = spec_from_file_location('edge', HERE/'click-edge/score.py')
edge = module_from_spec(spec)
spec.loader.exec_module(edge)
sc, U = edge.sc, edge.U
LAG = 3*U//10
assert LAG*10==3*U
BIG = '2015-03-02'
H, M = list(range(8)), list(range(10))
ARMS = [H,M,M+[10],M+[11],M+[12],H+[10]]


def score(model,arms,omit=None):
    dates = model.dates
    keep = dates!=omit
    out = np.full((len(dates),len(arms)),np.nan)
    for d in sorted(set(dates[keep])):
        test = dates==d
        train = keep & ~test
        for j,cols in enumerate(arms):
            beta = model.fit(cols,train)
            *_,g,lp = model.terms(cols,beta)
            assert np.max(np.abs(g[train].sum(0)-beta)) < 1e-6
            out[test,j] = lp[test]
    assert np.isfinite(out[keep]).all()
    return out[keep].T


def select(first,good,dates):
    keep = good[first] & (np.add.reduceat(good.astype(int),first)>=2)
    used = good & np.repeat(keep,np.diff(np.r_[first,len(good)]))
    slots = np.cumsum(used)[first[keep]]-1
    assert np.array_equal(np.flatnonzero(used)[slots],first[keep])
    return used,slots,dates[keep]


def gate(data):
    x,first,lines,tags,dates,good,_,_ = data
    use,slots,d = select(first,good,dates)
    assert (len(slots),use.sum())==(860,98058)
    model = sc.Cox(x[use],slots,d)
    base,now,lag = score(model,[H,H+[16,17],H+[43,44]])
    vals = [(now-base).mean(),(lag-base).mean()]
    print('parent acceleration gains',*vals,flush=True)
    assert [round(float(z),5) for z in vals]==[.10663,.07086]


def roster(root):
    rows,days,bad = sc.load(root)
    sc.add_roles(root,rows)
    waits,ctx = sc.intervals(rows,days,bad,sc.wearer)
    index = {r['line']:r for r in rows}
    target,streams = {},{}
    for tag,rec in ctx.items():
        g = sorted(rec['group'],key=lambda r:(r['start'],r['line']))
        for a,b in pairwise(r for r in g if r['focal']==1):
            target[a['line']] = b['start']
        streams[tag] = Stream(g)
    return waits,index,target,streams


class Stream:
    def __init__(self,g):
        self.group = g
        self.own = [r['start'] for r in g if r['focal']==1]
        self.pulses = [r['clicks'] for r in g if r['focal']==0]
        self.other = [p[0] for p in self.pulses]
        assert self.other==[r['start'] for r in g if r['focal']==0]
        self.beat = []
        last = {}
        for r in g:
            if r['focal']!=0:
                continue
            t,role = r['start'],r['role']
            gap = t-last.get(role,t)
            last[role] = t
            if 3*U<=2*gap<=16*U:
                self.beat.extend((t+q,t) for q in [gap,2*gap] if q<=12*U)
        self.beat.sort()
        self.times = [b[0] for b in self.beat]

    def cue(self,c):
        a,b = bisect_left(self.other,c-U),bisect_left(self.other,c)
        q = any(len(p)>=2 and p[1]<c for p in self.pulses[a:b])
        return log(2)*q,log(2)*(b>a)

    def features(self,t,c,due,duration,check):
        def count(seq,a,b=0):
            return log1p(bisect_left(seq,c-b*U)-bisect_left(seq,c-a*U))
        error = 4 if due is None else abs(t/U-due)
        a,b = bisect_left(self.times,t-U//2),bisect_right(self.times,t+U//2)
        beat = any(s<c for _,s in self.beat[a:b])
        h = [error<=.5,due is None,count(self.own,60),count(self.other,60,2),
             beat,count(self.own,12),duration,min(4,error)]
        q,p = self.cue(c)
        d,_ = self.cue(c-U)
        if check:
            cut = [r for r in self.group if r['start']<c]
            expected = edge.history(cut)(t,due,duration)
            assert all(h[j]==expected[j] for j in (0,1,4,6,7))
            assert q==log(2)*any(r['focal']==0 and r['start']>=c-U and
                                 len(r['clicks'])>=2 and r['clicks'][1]<c for r in cut)
        return h,[q,d,p]


def oldest(c,rate):
    # Return four times the sample index grid, then floor as in #1820.
    base = (4*rate*c-1)//(2*U)
    assert 2*U*(base//4)<c*rate
    return (base-4*rate)//4


def build(root):
    data,context = edge.build(root)
    gate(data)
    _,_,bounds,_ = context
    x,first,lines,tags,dates,good,_,_ = data
    waits,index,target,streams = roster(root)
    ev,mem,_,slots = sc.pairs(waits)
    assert np.array_equal(first,slots) and np.array_equal(ev[first],mem[first])
    assert all(waits[i]['tag']==tag for i,tag in zip(ev[first],tags))
    f = np.full((len(mem),13),np.nan)
    use = good.copy()
    rates = {}
    for tag in set(tags[good[first]]):
        file, = (root/'S06').glob('*_'+tag[2:]+'prh*.mat')
        rates[tag] = int(2*edge.loadmat(file,squeeze_me=True,variable_names=['fs'])['fs'])
    tied,early = np.zeros(len(mem),bool),np.zeros(len(mem),bool)
    for k in np.flatnonzero(good):
        i,j = ev[k],mem[k]
        w = waits[j]
        r = index[w['line']]
        tag = w['tag']
        a = waits[i]['line']
        elapsed = target[a]-index[a]['end']
        t = r['end']+elapsed
        if w['event']:
            assert target[w['line']]>=t
            tied[k] = i!=j and target[w['line']]==t
        c = t-LAG
        rate = rates[tag]
        if elapsed<=LAG or 2*U*oldest(c,rate)<bounds[tag][0]*rate:
            use[k] = False
            early[k] = elapsed<=LAG
            continue
        assert r['end']<c<t<=bounds[tag][1]
        h,cues = streams[tag].features(t,c,w['due'],(r['end']-r['start'])/U,i==j)
        assert all(x[k,jj]==h[jj] for jj in (0,1,4,6,7))
        f[k] = h+list(x[k,43:45])+cues
    active,slots,days = select(first,use,dates)
    print('elapsed <= .3s among good events',early[first].sum(),
          'tied event members',tied[active].sum(),
          'sets with ties',np.maximum.reduceat(tied & active,first).sum())
    assert np.isfinite(f[active]).all()
    return sc.Cox(f[active],slots,days)


def gains(model,omit=None):
    keep = model.dates!=omit
    dates = model.dates[keep]
    base,m,q,d,p,q0 = score(model,ARMS,omit)
    gain = np.column_stack([m-base,q-m,d-m,q-d,p-m,q0-base])
    flags = model.X[model.first[keep],10:]>0
    print('omit',omit,'n / Q / D / P / dates with Q',
          len(dates),*flags.sum(0),len(set(dates[flags[:,0]])))
    print('gains acceleration Q D Q-D P Q-without-acceleration')
    daily = []
    for day in sorted(set(dates)):
        mask = dates==day
        daily.append(gain[mask].mean(0))
        if omit is None:
            print(day,mask.sum(),flags[mask,0].sum(),*(f'{e:.6f}' for e in daily[-1]))
    out = gain.mean(0)
    print('pooled',*(f'{e:.8f}' for e in out))
    print('equal date',*(f'{e:.8f}' for e in np.mean(daily,axis=0)))
    vals = [gain[dates!=d,1].mean() for d in sorted(set(dates))]
    print('Q dates positive / deletion bounds',sum(v[1]>0 for v in daily),
          len(daily),min(vals),max(vals),flush=True)
    return out


def report(model):
    flags = model.X[:,10:]>0
    first,dates = model.first,model.dates
    assert np.all(flags[:,0]<=flags[:,2])
    changes = np.maximum.reduceat(flags,first,axis=0)!=np.minimum.reduceat(flags,first,axis=0)
    print('events, members, varying Q D P',len(first),len(flags),*changes.sum(0),flush=True)
    main = gains(model)
    drop = gains(model,BIG)
    hit = flags[first,0]
    support = hit.sum()>=50 and len(set(dates[hit]))>=5
    print('support',support,'pass',support and main[1]>=.01 and main[3]>0 and drop[1]>0)


if __name__=='__main__':
    report(build(Path(sys.argv[1])))
