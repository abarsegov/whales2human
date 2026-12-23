"""GP-05. python -IB gap_order.py CU_INPUTS MAY_INPUTS"""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise, product
from math import prod
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gap_local import assign, dominica, may, H, ct, wj, BIG

NAMES = ['P','Q','swap','equal','fixed']
checks = Counter()


def mix(opts):
    return 1-prod(1-(int(a)+int(b))/2 for a,b in opts)


def enumerate_orders(opts):
    return sum(any(x) for x in product(*opts))/2**len(opts)


def self_check():
    for n in range(1,5):
        for z in product([(0,0),(1,0),(0,1),(1,1)],repeat=n):
            assert mix(z)==enumerate_orders(z)
            checks['synthetic'] += 1


def delays(g,u,back):
    # Elapsed times of the first, second, reflected second, fixed
    # and expiry marks on the directional clock, in integer ticks.
    for row in g.other:
        p = [g.t-int(v) for v in reversed(row)] if back else [int(v)-g.e for v in row]
        a = p[0]
        z = a+u
        b = p[1] if len(p)>1 else z
        c = a+(p[-1]-p[-2]) if len(p)>1 else z
        assert b>=a and c>=a
        yield a,b,c,a+u//5,z


def exposure(rows,x2):
    current = [(2*b<x2,2*c<x2,2*f<x2) for a,b,c,f,z in rows if 2*a<x2<2*z]
    if not current:
        return [0.]*5
    opts = [(a,b) for a,b,_ in current]
    q = mix(opts)
    if 2<=len(current)<=7 and 0<q<1:
        assert q==enumerate_orders(opts)
        checks['overlap_segments'] += 1
    return [1,any(a for a,b in opts),any(b for a,b in opts),q,any(f for a,b,f in current)]


def integrate_local(gaps,u):
    step = 3*u//10
    lengths = sorted(g.t-g.e for g in gaps)
    knots = {v for d in lengths for v in (d,d-step)}
    n_hit = 0.
    score = np.zeros((2,5))
    # For one gap, risk and hit counts change only at duration knots.
    # Its own warning indicators have additional breakpoints.
    # Sum w_i * (hit_i - hits/at_risk) over the gaps still at risk.
    for g in gaps:
        d = g.t-g.e
        end = min(d,99*step)
        rows = [list(delays(g,u,b)) for b in (False,True)]
        extra = {x for group in rows for p in group for x in p}
        grid = sorted({step,end} | {v for v in knots|extra if step<v<end})
        for a,b in pairwise(grid):
            n = len(lengths)-bisect_right(lengths,a)
            if n<2:
                continue
            h = n-(len(lengths)-bisect_right(lengths,a+step))
            if h==0:
                continue
            dt = (b-a)/step
            hit = d<=a+step
            n_hit += dt*hit
            coeff = dt*(hit-h/n)
            score += coeff*np.array([exposure(s,a+b) for s in rows])
    return np.r_[n_hit,score.ravel()]


def stats(area):
    m = area[1:].reshape(2,5)/area[0]
    return m[0],m[1],m[0]-m[1]


def summarize(label,v):
    f,r,d = stats(v)
    print('detail',label,'hits',f'{v[0]:.8f}')
    for k,a,b,c in zip(NAMES,f,r,d):
        print('score',label,k,*(f'{z:+.8f}' for z in [a,b,c]))
    print('contrast',label,*(f'{z:+.8f}' for z in [*d,d[3]-d[1],d[0]-d[1]]))
    return d


def compute(label,groups,unit):
    areas = defaultdict(lambda:np.zeros(11))
    for (day,key),gaps in sorted(groups.items()):
        areas[day] += integrate_local(gaps,unit)
    ref = (Path(__file__).resolve().parent/'gp4.txt').read_text(encoding='utf8')
    prior = {x[2]:[float(y) for y in x[4:]] for line in ref.splitlines()
             if (x:=line.split())[:2]==['day',label] and x[3]=='local'}
    assert prior.keys()==areas.keys()
    errors = []
    for day,v in sorted(areas.items()):
        f,r,d = stats(v)
        vals = [v[0],f[1],r[1],d[1],f[0],r[0],d[0]]
        errors.append(max(abs(a-b) for a,b in zip(vals,prior[day],strict=True)))
    assert max(errors)<=1e-7
    print('check',label,'dates',len(areas),'largest_abs_error_gp4',f'{max(errors):.3g}')
    return areas


def main(folder,may_data):
    self_check()
    groups,dates = dominica(folder)
    blocks = defaultdict(list)
    for tag,seq in assign(folder,groups).items():
        for key,g in seq:
            blocks[dates[tag],key].append(g)
    s = compute('S19A',blocks,wj.U)
    m = compute('May',{(ct.DATES[k[:6]],k):v for k,v in may(may_data).items()},H)
    rest = {k:v for k,v in s.items() if k!=BIG}
    total = sum(rest.values())
    assert s[BIG][0]>=75 and total[0]>=75 and sum(v[0]>=5 for v in rest.values())>=4
    print('check',dict(checks))
    print('score columns forward reverse difference')
    print('contrast columns P Q swap equal fixed equal-Q P-Q')
    for day,v in sorted({**s,**m}.items()):
        summarize(day,v)
    summarize('S19A',sum(s.values()))
    summarize('May',sum(m.values()))
    d = summarize('without-March-2',total)
    changes = []
    for day,v in sorted(rest.items()):
        delta = stats(total-v)[2]
        changes.append((delta[3]-delta[1],day))
        print('omit_also',day,'equal-Q',f'{changes[-1][0]:+.8f}')
    assert d[0]>d[1]
    share = (d[3]-d[1])/(d[0]-d[1])
    print('decision fraction_closed',f'{share:+.6f}','min',*min(changes),
          'pass',bool(share>=.5 and min(changes)[0]>0))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
