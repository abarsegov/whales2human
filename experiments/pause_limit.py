"""BP-01. Python 3.12, numpy, rdata. See pause-limit.md for source pins."""
from fractions import Fraction
import hashlib
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from rotation_check import validate

HEAD = '4dd59f4b040c095f80f7d775f886f38f98d633b1'
BLOBS = {
    'stay-for-food/stay_for_food.py':'b512a0f5f978aca6244b0473cde7362fafaed741',
    'companion-stop/companion_stop.py':'481807e1bfea3e655ab7f81faf58f4df73fbb7ff',
    'silence-or-schedule/silence_or_schedule.py':'fe3449903f26020c79492467653aa05ffff6102a',
    'down-again/down_again.py':'20992c26a5110a487e4d31e3db8a83adce9bf4e8',
}
GRID = np.arange(120)*.005
TESTS = [0.,.075,-math.log(.9)]


def source(root):
    # Check the four upstream files before running the published case builder.
    for rel,sha in BLOBS.items():
        b = (root/rel).read_bytes().replace(b'\r\n',b'\n')
        if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\x00'+b).hexdigest()!=sha:
            raise ValueError('unexpected source '+rel)
    sys.path.insert(0,str(root/'down-again'))
    import down_again as d
    for m in (d,d.s,d.s.ss,d.s.cs):
        assert Path(m.__file__).resolve().relative_to(root.resolve()).as_posix() in BLOBS
    return d


def primary(d,folder):
    import rdata
    clicks = d.s.cs.read(folder/'clall.txt')
    path = folder/'Supplementary_data.Rdata'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==d.s.ss.FILES[path.name]
    # Only the 2019 Norway date is used. No 2017 negative control here.
    obj = rdata.read_rda(path)
    tbl = obj['mtab']
    mask = np.asarray(obj['fitBool_baseline'],bool)
    assert set(d.s.NEAR)=={'sw03_253','sw18_140','sw19_241','sw21_215'}
    minutes = {}
    for tag,start in d.s.ss.NORWAY['sw19_241'][0].items():
        keep = (tbl['ind'].astype(str)==tag).to_numpy()
        minutes[tag] = tbl['datetime'].to_numpy(float)[keep]-start,mask[keep]
    assert len(minutes)==2
    r = d.cases(d.load(clicks,d.s.NEAR,minutes))
    nd = np.unique(r[:,0],return_counts=True)[1].tolist()
    counts = np.unique(r[:,1],return_counts=True)[1]
    capped = sum(np.isclose(r[:,5],np.log(60),rtol=0,atol=1e-12))
    sd = d.parts(r)[0].std()
    med = np.exp(np.median(r[:,5]))
    print('date counts',nd,'listener counts',counts.tolist(),'cap',capped,
          'median %.4f spread %.5f'%(med,sd))
    assert nd==[14,14,19,10] and len(counts)==9 and capped==2
    assert '%.2f'%sd=='1.40' and '%.1f'%med=='14.2'
    assert np.isfinite(r).all()
    return r


def original(d,r):
    sd = d.parts(r)[0].std()
    for a in GRID:
        w = r.copy()
        w[:,5] = -(r[:,5]+a*r[:,2]/sd)
        _,p,_ = d.score(w,np.random.default_rng(2),1999)
        if p<=.05:
            print('published shuffle first rejection %.3f (%+.3f%%) tail %.6f'%
                  (a,100*np.expm1(-a),p))
            assert abs(a-.075)<1e-10
            return
    raise AssertionError('no crossing on grid')


def groups(r):
    return [[np.flatnonzero(r[:,1]==i) for i in np.unique(r[r[:,0]==day,1])]
            for day in np.unique(r[:,0])]


def summarize(r):
    c = r[:,2:].copy()
    for day in groups(r):
        for ix in day:
            c[ix] -= c[ix].mean(axis=0)
    x = c[:,0]/c[:,0].std()
    z = c[:,1:3]
    y = c[:,3]
    q = np.linalg.qr(z,mode='reduced')[0]
    assert np.linalg.matrix_rank(z)==2
    rx,ry = (v-q@(q.T@v) for v in (x,y))
    # For a rotated cue u use u'ry, u'rx, u'q1 and u'q2.
    # Norm of u is invariant to permutation.
    return x,np.column_stack([ry,rx,q]),float(rx@ry/(rx@rx))


def basis(x,parts,ix):
    return np.stack([np.roll(x[ix],k)@parts[ix] for k in range(len(ix))])


def options(r,x,parts,kind):
    out = []
    for day in groups(r):
        block = [basis(x,parts,ix) for ix in day]
        if kind=='listener':
            out += [np.column_stack([b,np.full(len(b),1/len(b))]) for b in block]
        else:
            # Exact lengths of the intervals on which every shift is constant.
            points = sorted({Fraction(k,len(ix)) for ix in day for k in range(len(ix)+1)})
            cells = []
            for a,b in zip(points,points[1:]):
                vals = sum(u[int(a*len(u))] for u in block)
                cells.append([*vals,float(b-a)])
            out.append(np.asarray(cells))
    return out


def combine(opts):
    table = np.array([[0.,0.,0.,0.,1.]])
    for v in opts:
        out = table[:,None,:]+v[None,:,:]
        out[:,:,4] = table[:,4,None]*v[None,:,4]
        table = out.reshape(-1,5)
    return table


def batches(opts):
    k = len(opts)
    while math.prod(map(len,opts[:k]))>160000:
        k -= 1
    t = combine(opts[:k])
    for u in product(*opts[k:]):
        batch = t.copy()
        for v in u:
            batch[:,:4] += v[:4]
            batch[:,4] *= v[4]
        yield batch


def coordinates(v,norm):
    # Compare t by comparing partial correlations. For a fixed cut,
    # the adjusted outcome norm and degrees of freedom are constant.
    den = np.sqrt(norm-v[:,2]**2-v[:,3]**2)
    assert np.all(den>1e-8)
    return v[:,0]/den,v[:,1]/den


def check_orders(d,r,x,parts):
    raw,rest = d.parts(r)
    ix = d.s.deal(r[:,1],137,np.random.default_rng(918))
    u = x[np.argsort(ix,axis=1)]
    lhs,slope = coordinates(u@parts,x@x)
    for a in TESTS:
        z = rest.copy()
        z[:,2] += a*x
        _,t = d.fit(r,raw,z[ix])
        rank = lhs+a*slope
        residual = parts[:,0]+a*parts[:,1]
        df = len(r)-len(np.unique(r[:,1]))-3
        predicted = rank*np.sqrt(df/(residual@residual-rank**2))
        np.testing.assert_allclose(t,predicted,atol=2e-9,rtol=0)


def evaluate(r,x,parts,kind):
    opts = options(r,x,parts,kind)
    norm = x@x
    d0,c0 = (v[0] for v in coordinates((x@parts)[None,:],norm))
    hist = np.zeros(len(GRID)+1)
    tails = np.zeros(len(TESTS))
    smaller = 0.
    count = 0
    eps = 1e-10
    for block in batches(opts):
        d,c = coordinates(block,norm)
        weight = block[:,4]
        count += len(weight)
        smaller += weight[d<=d0+eps].sum()
        # Rotated standardized covariance minus observed at cut a is
        # (d-d0)-a*(c0-c). Cauchy-Schwarz implies c0>=c.
        delta,rate = d-d0,c0-c
        assert min(rate)>-1e-10
        rate = np.maximum(rate,0)
        for i,a in enumerate(TESTS):
            tails[i] += weight[delta-a*rate>=-eps].sum()
        cross = np.full(len(rate),np.inf)
        cross[delta < -eps] = -np.inf
        np.divide(delta+eps,rate,out=cross,where=rate>0)
        accepted = np.searchsorted(GRID,cross,side='right')
        hist += np.bincount(accepted,weights=weight,minlength=len(hist))
    assert count==math.prod(map(len,opts)) and abs(hist.sum()-1)<1e-9
    survival = np.cumsum(hist[::-1])[::-1][1:]
    assert abs(survival[15]-tails[1])<1e-9 and abs(survival[0]-tails[0])<1e-9
    eligible = np.flatnonzero(survival<=.05+1e-12)
    first = GRID[eligible[0]] if len(eligible) else np.nan
    print('%-8s %9d lower0 %.7f upper075 %.7f upper10pct %.7f first %.3f (%.3f%%)'%
          (kind,count,smaller,tails[1],tails[2],first,-100*np.expm1(-first)))
    if kind=='date':
        targets = dict(zip(TESTS,tails))
        if len(eligible):
            for k in range(max(0,eligible[0]-1),eligible[0]+1):
                targets[GRID[k]] = survival[k]
        err = validate(r,kind,targets)
        print('  independent regression check',len(targets),'tails, error < 1e-7',err<1e-7)
    return np.array(tails)


def main(root,folder):
    if not __debug__:
        raise RuntimeError('requires assertions')
    d = source(root)
    full = primary(d,folder)
    original(d,full)
    deletions = []
    for skip in [None,0,1,2,3]:
        r = full if skip is None else full[full[:,0]!=skip]
        x,parts,beta = summarize(r)
        print('omit',skip,'n',len(x),'pause change %+.5f%%'%(100*np.expm1(beta)))
        check_orders(d,r,x,parts)
        both = np.array([evaluate(r,x,parts,kind) for kind in ('listener','date')])
        if skip is None:
            print('BP-01 both exclude 0.075',bool(np.all(both[:,1]<=.05)))
        else:
            deletions.append(both[:,2])
    print('exclude 10% after every date omission, listener and date',np.all(np.array(deletions)<=.05,axis=0))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
