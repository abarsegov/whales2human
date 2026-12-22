"""JA-02. python -I outside_report.py DATA_ROOT from experiments/."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import pairwise
from math import log, log1p
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import outside_prefix as op
from outside_prefix import np, U, beat

L2 = log(2)
NAMES = ['P','Q','R','F','M','early P','early Q','early R']


def extend(root,model):
    rows,dates,flags = beat.load(root)
    beat.add_roles(root,rows)
    iv,ctx = beat.intervals(rows,dates,flags,beat.wearer)
    ev,mem,_,first = beat.pairs(iv)
    assert np.array_equal(model.first,first) and len(model.X)==len(mem)
    assert all(iv[j]['date']==model.dates[k] for k,j in enumerate(ev[first]))
    by_id = {r['line']:r for r in rows}
    gaps = defaultdict(list)
    for r in rows:
        if r['focal']==0 and len(r['clicks'])>=2:
            gaps[dates[r['tag']]].append(r['clicks'][1]-r['clicks'][0])
    target,onsets,seconds = {},{},{}
    for tag,c in ctx.items():
        group = sorted(c['group'],key=lambda r:(r['start'],r['line']))
        B = [r for r in group if r['focal']==1]
        for a,b in pairwise(B):
            target[a['line']] = b['start']
        A = [r['clicks'] for r in group if r['focal']==0]
        onsets[tag] = [p[0] for p in A]
        seconds[tag] = sorted((p[1],p[0]) for p in A if len(p)>=2)
    second_times = {tag:[b for b,a in pairs] for tag,pairs in seconds.items()}
    extra,clocks = [],[]
    older = 0
    for k,(i,j) in enumerate(zip(ev,mem)):
        line = iv[i]['line']
        tag = iv[j]['tag']
        t = by_id[iv[j]['line']]['end']+target[line]-by_id[line]['end']
        clocks.append((onsets[tag],t))
        d = t-U//10
        R = bisect_right(second_times[tag],d)>bisect_right(second_times[tag],d-U)
        F = bisect_right(onsets[tag],d)>bisect_right(onsets[tag],d-U)
        bg = bisect_left(onsets[tag],t-3*U)-bisect_left(onsets[tag],t-60*U)
        assert bool(model.X[k,9])<=R
        assert bool(model.X[k,5])==(bisect_left(onsets[tag],t)>bisect_left(onsets[tag],t-U))
        if i==j:
            marks = [a for b,a in seconds[tag] if t-U<b+U//10<=t]
            assert R==bool(marks)
            assert bool(model.X[k,9])==any(a>=t-U for a in marks)
            older += int(R and all(a<t-U for a in marks))
        extra.append([L2*R,L2*F,0.,log1p(bg)])
    X = np.column_stack([model.X,np.array(extra)])
    print('R events with only older onsets',older)
    for name,k in [('R',11),('F',12)]:
        mask = X[first,k]>0
        print(name,'events / memberships / dates',mask.sum(),(X[:,k]>0).sum(),
              len(set(model.dates[mask])))
    assert (X[first,5]>0).sum()==258 and (X[first,9]>0).sum()==123
    return beat.Cox(X,first,model.dates),gaps,clocks


def fit(model,gaps,clocks,omit=None):
    d = model.dates
    keep = d!=omit if omit else np.ones(len(d),bool)
    training_days = set(d[keep])
    H = [0,1,2,3,4]
    E = [0,1,2,14,4]
    specs = [H]+[H+[i] for i in (5,9,11,12,13)]+[E]+[E+[i] for i in (5,9,11)]
    scores = np.full((len(d),len(specs)),np.nan)
    medians = []
    triggered = 0
    for day in sorted(training_days):
        test = d==day
        train = keep & ~test
        observed = sorted(g for t in training_days-{day} for g in gaps[t])
        n = len(observed)
        twice = observed[(n-1)//2]+observed[n//2]
        # Integer onset > lower and <= upper, both bounds shifted by exactly half.
        def M(starts,t):
            bound = t-U//10-(twice+1)//2
            return L2*(bisect_right(starts,bound)>bisect_right(starts,bound-U))
        model.X[:,13] = np.fromiter((M(a,t) for a,t in clocks),float,count=len(clocks))
        medians.append(twice/(2*U))
        triggered += int(sum(model.X[model.first[test],13]>0))
        for k,cols in enumerate(specs):
            b = model.fit(cols,train)
            _,_,_,grad,lp = model.terms(cols,b)
            assert np.max(abs(grad[train].sum(0)-b))<1e-6
            scores[test,k] = lp[test]
    gain = np.column_stack([scores[:,1:6]-scores[:,:1],scores[:,7:10]-scores[:,6:7]])
    means = []
    print('omit',omit,'M median range',min(medians),max(medians),'active events',triggered)
    print('order',*NAMES)
    def show(z):
        return ' '.join(f'{v:.8f}' for v in z)
    for day in sorted(training_days):
        means.append(gain[d==day].mean(0))
        if not omit:
            print(day,show(means[-1]))
    out = gain[keep].mean(0)
    for name,result in [('pooled',out),('equal-date',np.mean(means,axis=0))]:
        print(name,show(result),'R/P %.6f' % (result[2]/result[0]))
    expected = [.04177576,.01520819] if omit else [.05313799,.02254599]
    np.testing.assert_allclose(out[:2],expected,rtol=0,atol=1e-6)
    return out


def main(root):
    base = op.setup(root)
    model,gaps,clocks = extend(root,base)
    outcome = fit(model,gaps,clocks)
    mask = model.X[model.first,11]>0
    assert mask.sum()>=20 and len(set(model.dates[mask]))>=3
    print('R less than half P',outcome[2]<outcome[0]/2)
    fit(model,gaps,clocks,'2015-03-02')
    print('checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
