"""Matched target-shift test on the seven near T-2061 dates and one far pair."""
from collections import defaultdict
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
assert stage in ('rebuild','primary','controls','refit','check','all')
upstream,folder = Path(upstream),Path(folder)
pins = {
    'buzz-hunt-control/score.py':'43008733b3b99befd4067833e0da8c1ed7281e329635d772ff7fcdc6dbb68bf7',
    'buzz-distance/score.py':'040d7ba20614240668e4556d0aaeb3772a89a22b398f734aea599063a0e333a9',
    'towards-buzz/towards_buzz.py':'51676bf35d3bdde2ea92ceb8261ff733a8188a1f83336eaebc682a9a03a0e497',
    'towards-buzz/other_dates.py':'50c8b60639d099f761582fb9a6cc14fb0975292c785b149241667b67d2902fb8'}
for path,h in pins.items():
    assert sha256((upstream/path).read_bytes()).hexdigest()==h, path
od = runpy.run_path(str(upstream/'towards-buzz/other_dates.py'))
tb = od['tb']
bd = runpy.run_path(str(upstream/'buzz-distance/score.py'))
hc = bd['base']
check = runpy.run_path(str(Path(__file__).with_name('locality_check.py')))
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


@dataclass
class Row:
    date: str
    name: str
    a: object
    b: object
    pair: object
    d: np.ndarray
    f: np.ndarray
    m: np.ndarray
    side: list
    phase: list


def build(shift=0):
    rows = []
    for date,tags in (tb.NEAR | extra | tb.FAR).items():
        for src,dst in permutations(tags,2):
            a = tb.Whale(clicks[src],tags[src]+shift,base.get(src))
            b = tb.Whale(clicks[dst],tags[dst],base.get(dst))
            b.learn(60)
            p = tb.Pair(date,a,b)
            if len(p.g)<=96 or not len(p.at):
                continue
            g = p.g
            d = a.depth(g-5)-b.depth(g)
            f = b.past(g) @ b.w
            m = b.depth(g+60)-b.depth(g)
            assert np.isfinite(d+f+m).all() and np.min(abs(d))>=30
            side = hc['strata'](a,b,g)[2]
            phase = [(*k,(z-k[1])//300) for k,z in zip(side,g)]
            rows.append(Row(date,src[2:]+'>'+dst[2:],a,b,p,d,f,m,side,phase))
    return rows


def matched(values,keys,at):
    cells = defaultdict(list)
    for j,key in enumerate(keys):
        cells[key].append(j)
    means = {k:values[v].mean(axis=0) for k,v in cells.items()}
    return np.asarray([means[keys[i]] for i in at])


def rebuild(rows):
    first = [r for r in rows if r.date in hc['DATES']]
    assert [len(r.pair.at) for r in first]==hc['EXPECTED']
    assert sum(len(set(r.pair.at)) for r in first)==436
    actual = []
    for r in first:
        p = r.pair
        v = bd['endpoints'](r.a,r.b,p)[:,1]
        np.testing.assert_allclose(v,abs(r.d-r.f)-abs(r.d-r.m),atol=1e-8,rtol=0)
        i = (p.at[:,None]+np.arange(24,len(p.g)-24))%len(p.g)
        for control in (v[i].mean(axis=1),matched(v,r.side,p.at),matched(v,r.phase,p.at)):
            actual.append((v[p.at]-control).mean())
    published = [1.2575,1.5262,.3989, 2.7619,-3.6552,-4.5607,
                 4.9800,5.9719,3.2285, -3.7341,1.2352,.7022,
                 7.1892,3.5010,2.4408, -2.7591,-3.8156,-3.6425,
                 -1.3877,-2.1169,-1.5298, 7.8522,6.7114,5.3486]
    np.testing.assert_allclose(actual,published,atol=.00006,rtol=0)
    counts = [sum(len(r.pair.at) for r in rows if r.date in ds)
              for ds in (tb.NEAR,extra,tb.FAR)]
    assert counts==[823,484,79], counts
    if stage in ('rebuild','all'):
        print('BL-01 verified input hashes, 440 cases, 436 distinct, 24 distance contrasts')
        print('cases first four, other three, far', *counts)
        print('date directions cases')
        for t in near+[far]:
            cases = [len(r.pair.at) for r in rows if r.date==t]
            print(t[:10],len(cases),sum(cases))


rows = build()
rebuild(rows)
if stage=='rebuild':
    sys.exit()

def scores(d,f,m,radius=30):
    targets = np.array([d,d-np.sign(d)*radius,d+np.sign(d)*radius])
    gains = abs(targets-f)-abs(targets-m)
    q = gains[0]-gains[1:].mean(axis=0)
    live = np.minimum(abs(d-m),abs(d-f))<radius
    assert abs(q[~live]).max(initial=0)<1e-7
    return np.column_stack([gains.T,q,live])


def bydate(items,ds=near):
    return {t:np.concatenate([x for date,x in items if t==date and len(x)])
            for t in ds if any(date==t and len(x) for date,x in items)}


def avgdate(dates):
    assert dates
    return np.mean([v.mean(axis=0) for v in dates.values()],axis=0)


def fmt(values):
    return ' '.join(f'{x:+.5f}' for x in values)


def primary():
    print('BL-02 directions then dates')
    print('unit n either_inside both_out D0 Dnear Dfar Q Qcase Qcontrol')
    table = []
    chosen = {'03_253b>03_253a','03_253c>03_253a','18_140b>18_140a'}
    raw = []
    def show(name,z):
        n = int(z[:,0].sum())
        print(name,len(z),n,len(z)-n,fmt(z[:,1:].mean(axis=0)))
    for r in rows:
        v = scores(r.d,r.f,r.m)
        at = r.pair.at
        x,y = v[at],matched(v,r.side,at)
        z = np.column_stack([x[:,4],x[:,:4]-y[:,:4],x[:,3],y[:,3]])
        show(r.name,z)
        table.append((r.date,z))
        if r.name in chosen:
            raw.append((r.name,x[:,:3].mean(axis=0)))
    assert len(raw)==3
    print('raw gain on highlighted directions before matching, D0 Dnear Dfar')
    for key,v in raw:
        print(key,fmt(v))
    dates = bydate(table)
    assert len(dates)==7
    print('date n either_inside both_out D0 Dnear Dfar Q Qcase Qcontrol')
    for t,v in dates.items():
        show(t[:10],v)
    far_table = bydate(table,[far])
    show('far',far_table[far])
    pooled = np.concatenate(list(dates.values()))
    print('near n, inside, outside',len(pooled),int(pooled[:,0].sum()),int((1-pooled[:,0]).sum()))
    mean = avgdate(dates)[1:]
    print('equal near dates D0 Dnear Dfar Q Qcase Qcontrol',fmt(mean))
    outside = {t:x for t,x in dates.items() if t not in hc['DATES']}
    print('equal other five',fmt(avgdate(outside)[1:]))
    q = np.array([x[:,4].mean() for x in dates.values()])
    omit = (q.sum()-q)/6
    print('delete one date Q in above order',fmt(omit))
    assert abs(mean[3]-q.mean())<1e-8
    decision = [q.mean()>=1.,sum(q>0)>=5,min(omit)>0,q.mean()>avgdate(far_table)[4]]
    print('threshold, positive dates, all deletions, far, overall',*map(bool,decision),all(decision))


if stage in ('primary','all'):
    primary()
if stage=='primary':
    sys.exit()

def distant(ref,g,keys,at):
    cells = defaultdict(list)
    for j,k in enumerate(keys):
        cells[k].append(j)
    ok,alone,obs = [],0,[]
    for a in at:
        indices = cells[keys[a]]
        alone += len(indices)==1
        other = [i for i in indices if abs(g[i]-g[a])>=60]
        ok.append(bool(other))
        if other:
            obs.append(ref[a]-ref[other].mean())
    return np.array(ok),alone,np.array(obs)


def sensitivity(items,label):
    dates = bydate(items)
    if dates:
        mean = avgdate(dates)
        print(label,len(dates),sum(len(v) for v in dates.values()),f'{mean:+.5f}',
              sum(v.mean()>0 for v in dates.values()),len(dates)==7 and mean>0)
        return mean
    print(label,'no data')
    return np.nan


def controls():
    print('BL-03 matching and support, near only')
    print('variant n_dates n Q dates_positive positive_with_all_dates')
    for kind in ('side','phase','phase-gap','distinct','radius15'):
        all_cases,remote_cases,same = [],[],[]
        blocked = alone = 0
        for r in rows:
            if r.date==far:
                continue
            keys = r.side
            if kind=='phase':
                keys = r.phase
            if kind=='phase-gap':
                keys = [(*k,int(abs(d)//30)) for k,d in zip(r.phase,r.d)]
            at = np.unique(r.pair.at) if kind=='distinct' else r.pair.at
            rad = 15 if kind=='radius15' else 30
            q = scores(r.d,r.f,r.m,rad)[:,3]
            gap = q[at]-matched(q,keys,at)
            check['verify'](r.d,r.f,r.m,at,keys,rad,gap.mean())
            all_cases.append((r.date,gap))
            if kind in ('side','phase','phase-gap'):
                mask,n_one,alt = distant(q,r.pair.g,keys,at)
                alone += n_one
                blocked += sum(~mask)
                remote_cases.append((r.date,alt))
                same.append((r.date,gap[mask]))
        sensitivity(all_cases,kind)
        if remote_cases:
            print('  singleton and without alternative at least 60s away',alone,blocked)
            sensitivity(same,'  matched on retained')
            sensitivity(remote_cases,'  exclude +/-60s (keep equality)')


if stage in ('controls','all'):
    controls()
if stage=='controls':
    sys.exit()

def heldout(b,g):
    # All training endpoints lie in the hunt generating their grid.
    design = np.concatenate([np.arange(s+60,e-60,5) for s,e in zip(b.start,b.end)])
    x,y = b.past(design),b.depth(design+60)-b.depth(design)
    use = np.isfinite(x).all(axis=1)&np.isfinite(y)&(b.depth(design)>=200)
    x,y = x[use],y[use]
    train_hunt = b.hunt(design[use])
    test_hunt = b.hunt(g)
    assert np.isfinite(train_hunt).all() and np.isfinite(test_hunt).all()
    np.testing.assert_allclose(np.linalg.lstsq(x,y,rcond=None)[0],b.w,atol=1e-8,rtol=0)
    out = np.full(len(g),np.nan)
    for h in np.unique(test_hunt):
        train = train_hunt!=h
        if train.sum()<50:
            continue
        w,_,rank,_ = np.linalg.lstsq(x[train],y[train],rcond=None)
        if rank==7:
            test = test_hunt==h
            out[test] = b.past(g[test]) @ w
    return out


def refit():
    print('BL-04 refit other hunts and shift sender clock')
    print('date n used Qsame Qrefit')
    items,orig = [],[]
    missing = total = 0
    for r in rows:
        if r.date==far:
            continue
        f = heldout(r.b,r.pair.g)
        ok = np.isfinite(f)
        total += len(ok)
        missing += sum(~ok)
        at = r.pair.at
        ix = at[ok[at]]
        if not len(ix):
            continue
        # Side cells already condition on B hunt. No retained control can
        # belong to a different hunt or use a different fitted model.
        assert not set(k for k,t in zip(r.side,ok) if t).intersection(
            k for k,t in zip(r.side,ok) if not t)
        keys = [k for k,t in zip(r.side,ok) if t]
        pos = (np.cumsum(ok)-1)[ix]
        for fit,dest in [(r.f,orig),(f,items)]:
            q = scores(r.d[ok],fit[ok],r.m[ok])[:,3]
            gap = q[pos]-matched(q,keys,pos)
            check['verify'](r.d[ok],fit[ok],r.m[ok],pos,keys,30,gap.mean())
            dest.append((r.date,gap))
    a,z = bydate(orig),bydate(items)
    for t in near:
        n = sum(len(r.pair.at) for r in rows if r.date==t)
        if t in z:
            print(t[:10],n,len(z[t]),fmt([a[t].mean(),z[t].mean()]))
        else:
            print(t[:10],n,0,'unavailable')
    print('missing grid ticks, total',missing,total)
    print('variant n_dates n Q dates_positive positive_with_all_dates')
    sensitivity(orig,'original-same')
    sensitivity(items,'other-hunts')
    for shift in (-20,20):
        table = []
        for r in build(shift):
            if r.date!=far:
                q = scores(r.d,r.f,r.m)[:,3]
                at = r.pair.at
                gap = q[at]-matched(q,r.side,at)
                check['verify'](r.d,r.f,r.m,at,r.side,30,gap.mean())
                table.append((r.date,gap))
        sensitivity(table,'A'+str(shift))
        for t,v in bydate(table).items():
            print(' ',t[:10],len(v),f'{v.mean():+.5f}')


if stage in ('refit','all'):
    refit()
if stage=='refit':
    sys.exit()

def validate():
    print('BL-05 algebra and independent matched grouping')
    check['fixtures']()
    scenarios = defaultdict(list)
    for r in rows:
        at = r.pair.at
        forced = r.m.copy()
        forced[at] = r.d[at]
        for name,m in [('original',r.m),('equal-fit',r.f),('forced-target',forced)]:
            q = scores(r.d,r.f,m)[:,3]
            gap = q[at]-matched(q,r.side,at)
            check['verify'](r.d,r.f,m,at,r.side,30,gap.mean())
            if name=='equal-fit':
                assert not np.any(gap)
            if r.date!=far:
                scenarios[name].append((r.date,gap))
    print('fixtures and all primary directions, including far, matched within 1e-7')
    print('variant n_dates n Q dates_positive positive_with_all_dates')
    scores_out = {k:sensitivity(v,k) for k,v in scenarios.items()}
    assert scores_out['forced-target']>=scores_out['original']-1e-7
    assert scores_out['equal-fit']==0


if stage in ('check','all'):
    validate()
