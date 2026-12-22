"""JA-01. python -I outside_prefix.py DATA_ROOT, from experiments/."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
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
for fname,digest in [('off-beat/score.py','cc68a06b45715e677409f2cefd665d815bd6fff3'),
                     ('wearer_join.py','1c6f10c8dadcbbe28dacc21f43ad1d014ede2110'),
                     ('wearer-join.sha256','c5ff1c96b278a75efd370ea2d82020367efe4a53')]:
    b = (HERE/fname).read_bytes()
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==digest
spec = spec_from_file_location('beat', HERE/'off-beat/score.py')
beat = module_from_spec(spec)
spec.loader.exec_module(beat)
U = beat.wj.U
NAMES = ['base','onset','count','first100','second0','second100','third100']


def series(group):
    own, other, roles, beats = [],[],defaultdict(list),[]
    for r in group:
        if r['focal']==1:
            own.append(r['start'])
        if r['focal']==0:
            other.append(r['start'])
            roles[r['role']].append(r['start'])
    for visits in roles.values():
        for x,y in pairwise(visits):
            period = y-x
            if 3*U<=2*period<=16*U:
                beats.append(y+period)
                if period<=6*U:
                    beats.append(y+2*period)
    return own,other,sorted(beats)


def history(t,due,s):
    own,other,beats = s
    n_b = bisect_left(own,t)-bisect_left(own,t-60*U)
    n_a = bisect_left(other,t-U)-bisect_left(other,t-60*U)
    return (due is not None and abs(beat.sec(t)-due)<=.5, due is None,
            log1p(n_b),log1p(n_a),bisect_left(beats,t-U//2)<bisect_right(beats,t+U//2))


def setup(root):
    rows,dmap,flags = beat.load(root)
    beat.add_roles(root,rows)
    iv,ctx = beat.intervals(rows,dmap,flags,beat.wearer)
    event,member,_,first = beat.pairs(iv)
    assert (len(flags),len(iv),len(first))==(457,1002,959)
    assert np.array_equal(event[first],member[first])
    byid = {r['line']:r for r in rows}
    target,inputs = {},{}
    for tag,c in ctx.items():
        group = sorted(c['group'],key=lambda r:(r['start'],r['line']))
        wearer = [r for r in group if r['focal']==1]
        for a,b in pairwise(wearer):
            target[a['line']] = b['start']
        outside = [r['clicks'] for r in group if r['focal']==0]
        series_all = series(group)
        assert [p[0] for p in outside]==series_all[1]
        # Independent availability check indexes confirmations by second click.
        pairs = sorted((p[1],p[0]) for p in outside if len(p)>=2)
        seconds = [a for a,b in pairs]
        latest = np.maximum.accumulate(np.asarray([b for a,b in pairs],dtype=object))
        inputs[tag] = group,series_all,outside,seconds,latest
    X = []
    for i,j in zip(event,member):
        start = iv[i]['line']
        end = byid[iv[j]['line']]['end']
        t = end+target[start]-byid[start]['end']
        group,s,outside,seconds,latest = inputs[iv[j]['tag']]
        H = history(t,iv[j]['due'],s)
        if i==j:
            before = [v for v in group if v['start']<t]
            assert H==history(t,iv[j]['due'],series(before))
        lo = bisect_left(s[1],t-U)
        hi = bisect_left(s[1],t)
        window = outside[lo:hi]
        cutoff = t-U//10
        def ready(k,limit):
            return any(len(p)>=k and p[k-1]<=limit for p in window)
        P = bool(window)
        early = ready(1,cutoff)
        second = ready(2,t-1)
        Q = ready(2,cutoff)
        third = ready(3,cutoff)
        assert third<=Q<=early<=P and Q<=second<=P
        limit = bisect_right(seconds,cutoff)
        assert Q==(limit>0 and latest[limit-1]>=t-U)
        X.append((*H,log(2)*P,log1p(len(window)),log(2)*early,log(2)*second,log(2)*Q,log(2)*third))
    days = np.array([iv[i]['date'] for i in event[first]])
    assert len(set(days))==14 and (days=='2015-03-02').sum()==378
    model = beat.Cox(np.array(X,float),first,days)
    n = np.rint(np.expm1(model.X[first,6])).astype(int)
    assert n.max()==2 and (n==2).sum()==10
    print('flags / intervals / events / candidate rows',len(flags),len(iv),len(first),len(member))
    for k in (5,7,8,9,10):
        f = model.X[:,k]>0
        change = np.maximum.reduceat(f,first)!=np.minimum.reduceat(f,first)
        print(NAMES[k-4],'active returns / candidates / differing sets / dates',
              f[first].sum(),f.sum(),change.sum(),len(set(days[f[first]])))
    return model


def evaluate(model,omit=None):
    days = model.dates
    keep = (days!=omit) if omit is not None else np.ones(len(days),bool)
    scores = np.full((len(days),7),np.nan)
    summary = []
    print('omit',omit,'gains',*NAMES[1:])
    for d in sorted(set(days[keep])):
        test = days==d
        tr = keep & ~test
        for j in range(7):
            cols = list(range(5))+([4+j] if j else [])
            b = model.fit(cols,tr)
            _,_,_,gradient,lp = model.terms(cols,b)
            assert np.max(abs(gradient[tr].sum(0)-b))<1e-6
            scores[test,j] = lp[test]
        g = (scores[test,1:]-scores[test,:1]).mean(0)
        summary.append(g)
        if omit is None:
            print(d,'n P Q',test.sum(),(model.X[model.first[test],5]>0).sum(),
                  (model.X[model.first[test],9]>0).sum(),*(f'{x:.7f}' for x in g))
    means = (scores[keep,1:]-scores[keep,:1]).mean(0)
    date = np.mean(summary,axis=0)
    for label,result in [('pooled',means),('equal date',date)]:
        print(label,*(f'{x:.8f}' for x in result),'Q/P',f'{result[4]/result[0]:.6f}')
    return means


def main(root):
    model = setup(root)
    means = evaluate(model)
    assert abs(means[1]-.05017369)<1e-7 and abs(means[0]-.053138)<1e-6
    active = model.X[model.first,9]>0
    print('support',active.sum()>=20 and len(set(model.dates[active]))>=3,
          'Q below half',means[4]<means[0]/2)
    evaluate(model,'2015-03-02')
    print('timing, reference and fit checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
