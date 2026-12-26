"""AV-07/08. All common phases for the varying-activity quarter-second model."""
from collections import defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D, ROUND_CEILING
from io import StringIO
from pathlib import Path
import runpy
import sys
import numpy as np

if not __debug__:
    raise RuntimeError('Enable assertions')
stage = sys.argv[1]
assert stage in ('sweep','all')
sys.argv[1] = 'strata'
with redirect_stdout(StringIO()):
    ag = runpy.run_path(str(Path(__file__).resolve().with_name('active_groups.py')))
av, study = ag['av'], ag['study']
H, Z, END = D('.25'), D(0), D(15)
cases = study.cases


def phase_of(x):
    return (H - x % H) % H


def critical(k):
    now = k.t+1
    q = {Z, phase_of(k.next.t-now), phase_of(k.home.t[-1]-now)}
    for m in k.home.between(k.next.t,k.next.t+H):
        q.add(phase_of(m.t-now))
    for series in k.home.voices.values():
        prior = [u for u in series if u.t <= now]
        if prior and prior[-1].focal is not None and now-prior[-1].t <= 30:
            # A boundary crosses a rate cut at j/4-age iff phase = age mod H.
            q.add((now-prior[-1].t) % H)
    assert all(0 <= t < H for t in q)
    return sorted(q)


def window(delta, t):
    end = H*((delta+t)/H).to_integral_value(rounding=ROUND_CEILING)-t
    lo,hi = max(Z,end-H),min(END,end)
    assert lo < delta <= hi
    return lo,hi


def box(roles, past_end):
    lower = (int(1 in roles),int(0 in roles))
    return lower, ((1,1) if None in roles or past_end else lower)


def state(k,t):
    now = k.t+1
    lo,hi = window(k.next.t-now,t)
    marks = k.home.between(k.next.t,now+hi)
    y,top = box({m.focal for m in marks},now+hi > k.home.t[-1])
    assert y[k.y]
    n,parts,_ = av['components'](k,study.clocks(k.date),lo,hi)
    polys = []
    for opt in ('optional_both','full'):
        rates = []
        for dt,v in parts:
            assert dt>0
            w,low,high = av['limits'](v,opt,.001)
            rates.extend([(w,low),(w,high)])
        polys.append(tuple(av['geo']['varying'](rates)))
    return y,top,tuple(polys)


def prepare():
    # Index 2*i is the breakpoint, 2*i+1 is the open cell to its right.
    local = [critical(k) for k in cases]
    times = sorted(set().union(*local))
    pos = {t:2*i for i,t in enumerate(times)}
    changes = []
    for k,q in zip(cases,local,strict=True):
        seq = []
        for t,b in zip(q,q[1:]+[H],strict=True):
            for flag,u in enumerate((t,(t+b)/2)):
                item = state(k,u)
                if not seq or item != seq[-1][1]:
                    seq.append((pos[t]+flag,item))
        changes.append(seq)
    return times,changes


def directions(poly):
    for (a,b),(x,y) in zip(poly,poly[1:]+poly[:1]):
        dx,dy = x-a,y-b
        d = abs(dx)+abs(dy)
        if d>0:
            yield -dy/d,dx/d


def curve(sequences, count, variant):
    # For convex polygons, the exact distance to the observation box in
    # max norm occurs at an axis or an L1-normalized edge normal. Include
    # every possible normal across phases. Only changed cases need updates.
    updates = defaultdict(list)
    normals = {(1.,0.),(-1.,0.),(0.,1.),(0.,-1.)}
    for i,seq in enumerate(sequences):
        for step,(lo,hi,pair) in seq:
            poly = pair[variant]
            normals.update(directions(poly))
            updates[step].append((i,lo,hi,poly))
    v = np.array(sorted(normals))
    pos,neg = np.maximum(v,0),np.minimum(v,0)
    total = np.zeros(len(v))
    prev = {}
    out = np.empty(count)
    for step in range(count):
        for i,lo,hi,poly in updates.get(step,()):
            if i in prev:
                total -= prev[i]
            value = (v @ np.asarray(poly).T).min(axis=1) - pos @ hi - neg @ lo
            total += value
            prev[i] = value
        out[step] = max(0.,float(total.max()))
    assert len(prev) == len(sequences)
    return out


def groups(rows):
    for cue in (1,0):
        g = [s for s in rows if s.joined == cue]
        yield g
        yield [s for s in g if s.n == 1]
        yield [s for s in g if s.n > 1]


def sweep(times,changes):
    index = {id(s):i for i,s in enumerate(av['rows'])}
    out = []
    for model in (0,1):
        scores = []
        for g in groups(av['rows']):
            seqs = [changes[index[id(s)]] for s in g]
            scores.append(curve(seqs,2*len(times),model))
        scores.append(np.maximum.reduce([scores[i] for i in (1,2,4,5)]))
        out.append(scores)
    return np.asarray(out)


def report(times,values):
    weights = np.array([float((b-t)/H) for t,b in zip(times,times[1:]+[H])])
    assert abs(weights.sum()-1)<1e-12 and min(weights)>0
    print('AV-07 common grid phases, open cells and exact boundary points each',len(times))
    print('group cell_min cell_max fraction_fit fraction_over5 point_min point_max points_fit')
    names = ['joined','joined-one','joined-many','plain','plain-one','plain-many','four-strata']
    for label,model in zip(['optional','retained'],values):
        print(label)
        for name,data in zip(names,model):
            cell,point = data[1::2],data[::2]
            vals = [cell.min(),cell.max(),weights[cell<=1e-5].sum(),weights[cell>5].sum(),
                    point.min(),point.max()]
            print(name,*(f'{x:.7f}' for x in vals),int(sum(point<=1e-5)))

def fixtures():
    eps = D('1e-12')
    t = D('.05')
    assert window(D('.20'),t)==(Z,D('.2'))
    assert window(D('.20'),t+eps)==(D('.2')-eps,D('.45')-eps)
    assert window(D('15'),t)==(D('14.95'),END)
    assert phase_of(D('.2'))==phase_of(D('1.45'))==t
    assert phase_of(D('15'))==Z
    # A mark is kept at the right boundary, the next hazard piece is not.
    def mock(x):
        lo,hi = window(D('.1'),x)
        roles = {r for delta,r in [(D('.1'),0),(D('.2'),1)] if lo<delta<=hi}
        return box(roles,hi>D('.2')),hi>D('.2')
    assert mock(t)==(((1,1),(1,1)),False)
    assert mock(t-eps)==(((1,1),(1,1)),True)
    assert mock(t+eps)==(((0,1),(0,1)),False)
    assert box({0,None},False)==box({0},True)==((0,1),(1,1))
    # Independent fine-grid enumeration with no ceiling or modulo.
    for delta in (D('.001'),D('.2'),H,D('14.875'),END):
        for p in [D(i)/1000 for i in range(250)]+[t-eps,t+eps]:
            edges = [Z]+[H*i-p for i in range(1,61) if H*i-p<END]+[END]
            a,b = next((l,r) for l,r in zip(edges,edges[1:]) if l<delta<=r)
            assert window(delta,p)==(a,b)


def direct(k,t):
    now = k.t+1
    # Construct all grid edges, then enumerate marks directly.
    edges = [Z]+[H*i-t for i in range(1,61) if H*i-t<END]+[END]
    lo,hi = next((l,r) for l,r in zip(edges,edges[1:]) if now+l<k.next.t<=now+r)
    roles = {m.focal for m in k.home.codas if k.next.t<=m.t<=now+hi}
    obs = int(1 in roles),int(0 in roles)
    top = (1,1) if now+hi>k.home.t[-1] or None in roles else obs
    if t in (0,H/2):
        assert (lo,hi,obs,top)==av['parent']['counts'](k,.25,t==H/2)
    n,parts,total = av['components'](k,study.clocks(k.date),lo,hi)
    return av['Slot'](k.cue,k.date,obs,top,n,parts,total)


def validate(times,values):
    from bisect import bisect_right
    data = values[0,-1,1::2]
    extrema = [(times[i]+(times+[H])[i+1])/2 for i in
               (int(np.argmin(data)),int(np.argmax(data)))]
    points = [D(x) for x in ('0','.03125','.0625','.125','.1875','.249999')]
    maxerr = 0.
    count = 0
    for t in points+extrema:
        i = bisect_right(times,t)-1
        s = 2*i + (times[i]!=t)
        rows = [direct(k,t) for k in cases]
        for variant in (0,1):
            comp = []
            for j,g in enumerate(groups(rows)):
                lp = t in extrema and j not in (0,3)
                result = ag['solve_group'](g,variant==0,.001,lp)[0]
                count += lp
                comp.append(result)
            comp.append(max(comp[j] for j in (1,2,4,5)))
            err = float(np.abs(values[variant,:,s]-comp).max())
            assert err < 1e-5, (t,variant,err)
            maxerr = max(maxerr,err)
    print('AV-08 synthetic boundaries and 1260 grid checks passed')
    print('direct recalculations',len(points+extrema),'phases, 2 models, 7 scores,',
          'maximum absolute difference below 1e-5, LP checks',count)


fixtures()
times,changes = prepare()
values = sweep(times,changes)
assert abs(values[0,-1,0]-2.9811306)<1e-5
assert abs(values[1,-1,0]-5.1779694)<1e-5
report(times,values)
if stage=='all':
    validate(times,values)
