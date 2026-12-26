"""Test one within-run timing statistic on held-out dates."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import runpy
import sys

import numpy as np

if not __debug__:
    raise RuntimeError("Enable assertions")
stage, upstream, folder = sys.argv[1:]
assert stage in ('pool','predict','order','stress','all')
upstream,folder = Path(upstream),Path(folder)
pins = {
    'towards-buzz/towards_buzz.py':'51676bf35d3bdde2ea92ceb8261ff733a8188a1f83336eaebc682a9a03a0e497',
    'towards-buzz/other_dates.py':'50c8b60639d099f761582fb9a6cc14fb0975292c785b149241667b67d2902fb8'}
for path,h in pins.items():
    assert sha256((upstream/path).read_bytes()).hexdigest()==h, path
od = runpy.run_path(str(upstream/'towards-buzz/other_dates.py'))
tb = od['tb']
check = runpy.run_path(str(Path(__file__).with_name('buzz_run_check.py')))
clicks,base = tb.read(folder)
other,minutes = od['read'](folder)
# Keep the first four dates' clocks. Recover each additional clock once.
extra = {}
for date,(_,tags) in od['DATES'].items():
    extra[date] = {}
    for t in tags:
        extra[date][t] = float(od['origin'](other[t],minutes[t])[0])
        clicks[t] = other[t]
        base[t] = (minutes[t][0],minutes[t][2])
near = list(tb.NEAR)+list(extra)
far, = tb.FAR


U = 1_000_000
catalog = tb.NEAR | extra | tb.FAR
base_us = {tag:(np.rint(t*U).astype(np.int64),mask) for tag,(t,mask) in base.items()}
for ti,mi in base_us.values():
    assert len(ti)==len(mi) and np.all(np.diff(ti)>0)


def allowed(tag,left,right):
    if tag not in base_us:
        return True
    times,mask = base_us[tag]
    i,j = np.searchsorted(times,[left,right],side='right')-1
    return (i>=0 and np.all(mask[i:j+1]) and right-times[j]<60*U
            and np.all(np.diff(times[i:j+1])<=60*U))


def latest(t,z,q):
    i = t.searchsorted(q,'right')-1
    if i<0 or q-t[i]>10*U:
        return None
    return float(z[i])


def history(t,z,q):
    past = [latest(t,z,q-k*U) for k in (0,20,60)]
    if None in past:
        return None
    n = t.searchsorted(q,'right')-t.searchsorted(q-20*U,'right')
    return (*past,np.log1p(n))


def runs(t):
    # Maximal rapid runs, inclusive click indices. Merge by retaining the
    # final qualifying run of each chain separated by <=1 s.
    edge = np.diff(np.r_[0,(np.diff(t)<100_000).astype(int),0])
    a,b = np.flatnonzero(edge==1),np.flatnonzero(edge==-1)
    keep = b-a>=10
    a,b = a[keep],b[keep]
    if not len(a):
        return []
    final = np.r_[t[a[1:]]-t[b[:-1]]>U,True]
    return list(zip(a[final],b[final]))


def online(t):
    # Independent recognition scan. Only intervals already observed enter
    # the pending state. A silent gap is settled by time e+5.
    start = 0
    pending = None
    out = []
    for i in range(1,len(t)):
        if pending is not None and t[i]>t[pending[1]]+5*U:
            out.append(pending)
            pending = None
        if t[i]-t[i-1]>=100_000:
            start = i
        elif i-start>=10:
            if pending is not None and t[start]>t[pending[1]]+U:
                out.append(pending)
            pending = start,i
    if pending is not None:
        out.append(pending)
    return out


def centroid(gaps):
    return float(np.mean(np.cumsum(gaps)[:-1]/gaps.sum())-.5)


@dataclass
class Trial:
    date: str
    src: str
    dst: str
    when: int
    key: tuple
    x: tuple
    gaps: np.ndarray
    y: object


def pool(shift=0,verbose=False):
    output = []
    if verbose:
        print('BM-01 candidates zero_gap history depth baseline issued missing scored unique_A')
    for date,tags in catalog.items():
        active = {k:(np.rint(clicks[k][0]*U).astype(np.int64)+round(o*U),clicks[k][1])
                  for k,o in tags.items()}
        issued,counts = [],Counter()
        for src,dst in permutations(tags,2):
            a,z = active[src]
            a = a+shift*U
            b,v = active[dst]
            cues = runs(a)
            assert cues==online(a)
            for i,j in cues:
                counts['n']+=1
                e = a[j]
                g = e+5*U
                gaps = np.diff(a[i:j+1])
                assert len(gaps)>=10 and gaps.max()<100_000
                if gaps.min()<=0:
                    counts['zero']+=1
                    continue
                u,w = history(a,z,e),history(b,v,g)
                if u is None or w is None:
                    counts['history']+=1
                    continue
                az,a20,a60,ac = u
                bz,b20,b60,bc = w
                d = az-bz
                if min(az,bz)<200 or abs(d)<30:
                    counts['depth']+=1
                    continue
                if not allowed(src,e-60*U,g) or not allowed(dst,g-60*U,g):
                    counts['baseline']+=1
                    continue
                s = np.sign(d)
                c = centroid(gaps)
                assert abs(c-check['timing'](gaps))<1e-10
                assert abs(c+centroid(gaps[::-1]))<1e-10
                feat = (az,bz,abs(d),s,s*(az-a20),s*(az-a60),s*(bz-b20),s*(bz-b60),
                        ac,bc,np.log(len(gaps)),np.log(gaps.sum()/U),gaps.std()/gaps.mean(),c)
                trial = Trial(date,src,dst,g,(date,src,int(j)),feat,gaps,None)
                issued.append(trial)
                # Follow-up has no role in deciding to issue this forecast.
                target = latest(b,v,g+60*U)
                if target is not None and allowed(dst,g,g+60*U):
                    trial.y = s*(target-bz)
        seen = [h for h in issued if h.y is not None]
        assert counts['n']==len(issued)+sum(counts[k] for k in ('zero','history','depth','baseline'))
        if verbose:
            print(date[:10],*(counts[k] for k in ('n','zero','history','depth','baseline')),
                  len(issued),len(issued)-len(seen),len(seen),len({h.key for h in seen}))
        output.extend(issued)
    return output


def scored(all_rows,dates=near,thin=False):
    out,last = [],{}
    for h in sorted(all_rows,key=lambda a:(a.date,a.dst,a.when,a.src)):
        pair = h.date,h.dst
        if h.date not in dates or (thin and pair in last and h.when<=last[pair]+60*U):
            continue
        last[pair] = h.when
        if h.y is not None:
            out.append(h)
    return out


check['fixtures']()
issued = pool(0,stage in ('pool','all'))
primary = scored(issued)
assert len({h.date for h in primary})>=5
if stage in ('pool','all'):
    print('near issued scored unique_A',sum(h.date in near for h in issued),
          len(primary),len({h.key for h in primary}))
    print('online runs, scaled times and reversal checks passed')
if stage=='pool':
    sys.exit()

def arrays(sample):
    x = np.array([h.x for h in sample])
    y = np.array([h.y for h in sample])
    dates = np.array([h.date[:10] for h in sample])
    assert np.isfinite(x).all() and np.isfinite(y).all()
    return x,y,dates


def model(x,y,dates,test):
    labels,inv,n = np.unique(dates,return_inverse=True,return_counts=True)
    w = 1./(n[inv]*len(n))
    assert abs(w.sum()-1)<1e-10
    mu,ybar = w@x,w@y
    dev = x-mu
    sd = np.sqrt(w@(dev**2))
    sd[sd<1e-10] = 1.
    z = dev/sd
    coef = np.linalg.solve((z.T*w)@z+.1*np.eye(z.shape[1]),z.T@(w*(y-ybar)))
    return ybar+((test-mu)/sd)@coef


def predict(x,y,dates,verify=False):
    result = np.zeros(len(y))
    for label in np.unique(dates):
        out = dates==label
        result[out] = model(x[~out],y[~out],dates[~out],x[out])
    if verify:
        check['verify'](x,y,dates,result)
    return result


def losses(x,y,d,verify=False):
    estimates = np.column_stack([predict(x[:,:k],y,d,verify) for k in (10,13,14)])
    return np.array([abs(y[d==t,None]-estimates[d==t]).mean(axis=0) for t in np.unique(d)])


def metric(v):
    hist,base,full = v
    return base-full,100*(base-full)/base


def display(label,n,v):
    print(label,n,*[f'{z:.5f}' for z in [*v,*metric(v)]])


def forecast():
    print('BM-02 n history baseline timing gain_m gain_percent')
    x,y,d = arrays(primary)
    lo = losses(x,y,d,True)
    for t,v in zip(np.unique(d),lo):
        display(t,int(sum(d==t)),v)
    display('equal-dates',len(y),lo.mean(axis=0))
    hist,b,f = lo.mean(axis=0)
    pos = int(sum(lo[:,1]>lo[:,2]))
    print('winning dates',pos,'one percent, five dates, beats history',
          bool(f<=.99*b),pos>=5,bool(f<hist))
    omit = []
    for t in np.unique(d):
        keep = d!=t
        v = losses(x[keep],y[keep],d[keep],True).mean(axis=0)
        display('without-'+t,int(sum(keep)),v)
        omit.append(metric(v)[0])
    print('positive after each complete-date removal and refit',bool(min(omit)>0))
    far_case = scored(issued,[far])
    if far_case:
        x0,y0,_ = arrays(far_case)
        display('far',len(y0),[np.mean(abs(y0-model(x[:,:k],y,d,x0[:,:k])))
                                for k in (10,13,14)])
    else:
        print('far no support')
    print('augmented least squares agreed on all near forecasts within 1e-6 m')


if stage in ('predict','all'):
    forecast()
if stage=='predict':
    sys.exit()

def scramble():
    print('BM-03 within-run order challenge, 199 replicates, seed 263503')
    x,y,d = arrays(primary)
    planted = y+10*np.clip(x[:,-1]/.05,-1.,1.)
    bykey,link = {},[]
    for h in primary:
        if h.key in bykey:
            assert np.array_equal(bykey[h.key][1],h.gaps)
        else:
            bykey[h.key] = len(bykey),h.gaps
        link.append(bykey[h.key][0])
    rng = np.random.default_rng(263503)
    dates = np.unique(d)
    mask = [d==t for t in dates]
    targets = [y,planted]
    observed = [losses(x,r,d,True).mean(axis=0) for r in targets]
    runs = np.empty((199,2))
    for j in range(199):
        z = [centroid(rng.permutation(g)) for _,g in bykey.values()]
        changed = x.copy()
        changed[:,-1] = np.array(z)[link]
        if j==0:
            assert all(changed[i,-1]==z[bykey[h.key][0]] for i,h in enumerate(primary))
        for k,r in enumerate(targets):
            # The first thirteen columns are invariant to gap permutations.
            error = abs(predict(changed,r,d,verify=(j==0))-r)
            runs[j,k] = observed[k][1]-np.mean([error[m].mean() for m in mask])
    print('label gain_m gain_percent min median max shuffled_gains count_beaten upper_fraction pass')
    for k,label in enumerate(('observed','planted')):
        gain,pct = metric(observed[k])
        n = int(sum(runs[:,k]<gain))
        print(label,*(f'{v:.6f}' for v in [gain,pct,*np.quantile(runs[:,k],[0,.5,1])]),
              n,f'{(200-n)/200:.4f}',bool(n>=190 and pct>=1))


if stage in ('order','all'):
    scramble()
if stage=='order':
    sys.exit()

def stress():
    print('BM-04 n history baseline timing gain_m gain_percent')
    for name,panel in [('A-20',scored(pool(-20))),('A+20',scored(pool(20))),
                       ('separated',scored(issued,thin=True)),
                       ('outside-Norway',scored(issued,[t for t in near if 'Norway' not in t]))]:
        nd = len({u.date for u in panel})
        if nd<3:
            print(name,'insufficient',nd)
            continue
        x,y,d = arrays(panel)
        result = losses(x,y,d,True)
        display(name,len(y),result.mean(axis=0))
        print('  dates, positive',nd,int(sum(result[:,1]>result[:,2])))


if stage in ('stress','all'):
    stress()
