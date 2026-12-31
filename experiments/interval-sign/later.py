"""FL118. Apply frozen earlier-year forecasts to S04 without joining clip clocks."""
from collections import Counter,defaultdict
from dataclasses import replace
from decimal import Decimal as D
from hashlib import sha1
import importlib.util
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
import parts
from support import decode,load_inputs


def sheets(root,source):
    for name,key in [('score.py','8079c5f3883ca5684c7b275074c5d93081eaa683'),
                     ('inputs.sha256','4505732cb7914ff66d2904ac37d468b81e5447b6')]:
        raw = (source/name).read_bytes().replace(b'\r\n',b'\n')
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==key
    import xlrd
    assert xlrd.__version__=='2.0.2'
    spec = importlib.util.spec_from_file_location('s04_read',source/'score.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = mod.read_s04(root)
    assert (source/'inputs.sha256').read_text().count('S04/')==20
    assert len({r.rec for r in rows})==17 and {r.date for r in rows}=={'140','143'}
    assert all(r.focal in (0,1) and r.rec not in mod.SCREEN_ONLY for r in rows)
    return rows


def convert(s,rows):
    clips = defaultdict(list)
    bad = set()
    lost = 0
    for i,r in enumerate(rows):
        ts = [r.clicks[0]]
        for v in r.clicks[1:]:
            if not D('.001')<=v-ts[-1]<=3:
                break
            ts.append(v)
        lost += len(r.clicks)-len(ts)
        if r.disputed:
            assert r.focal==1
            bad.add(i)
        clips[r.rec].append(s.Call(i,r.rec,r.tag,2-r.focal,ts,len(ts)==len(r.clicks)))
        s.DATES[r.date] = r.date
    print('20 pinned sheets, scoring clips, calls, disputed, truncated, removed marks',
          len(clips),len(rows),len(bad),sum(not c.complete for x in clips.values() for c in x),lost)
    return clips,bad


def audit(calls,exclude):
    events = sorted((t,c.line,j) for c in calls for j,t in enumerate(c.times,1))
    out,seen = {},defaultdict(list)
    by = {r.line:r for r in calls}
    start = max(c.times[0] for c in calls)
    for t,i,k in events:
        b = by[i]
        seen[i].append(t)
        if i in out or k<3 or i in exclude or b.role!=1:
            continue
        options = []
        for other,v in seen.items():
            if other in exclude or by[other].role!=2 or len(v)<3 or v[0]<=seen[i][0]:
                continue
            # Same-time marks must be available even when ordered after the incumbent.
            seq = [x for x in by[other].times if x<=t]
            if seen[i][-2]<seq[-1] and t-seq[-1]>=D('.025'):
                options.append((other,seq))
        if not options:
            continue
        if len(options)>1:
            out[i] = (k,None,None,'multiple_partners')
            continue
        (j,v), = options
        state = 'eligible'
        if min(abs(x-y) for x in seen[i] for y in v)<=D('.001') or any(
                t-D('.001')<=x<=t and line not in (i,j) for x,line,_ in events):
            state = 'ambiguous_prefix'
        elif len(b.times)==k and not b.complete:
            state = 'incomplete_continuation'
        elif t+D('.60')>start:
            state = 'unbracketed'
        out[i] = (k,j,len(v),state)
    return out


def build(s,clips,bad,screen):
    result,totals = [],defaultdict(Counter)
    exclude = bad if screen else set()
    for name,calls in sorted(clips.items()):
        by = {r.line:r for r in calls}
        issued = s.opportunities([calls],set(),exclude)
        expected = audit(calls,exclude)
        assert len(issued)==len(expected)
        for c in issued:
            k,i,h,state = expected[c.b]
            assert k==c.k and (i is None or (i,h)==(c.a,c.h))
            assert state==('eligible' if c.y is not None else c.state)
            b = by[c.b]
            day = b.tag[2:5]
            z = totals[day]
            z['issued'] += 1
            z[c.state] += 1
            if c.y is None:
                continue
            t = D(c.t)
            pre = [replace(r,times=[v for v in r.times if v<=t],complete=False)
                   for r in calls if r.times[0]<=t]
            tmp, = [v for v in s.opportunities([pre],set(),exclude) if v.b==c.b]
            assert (tmp.a,tmp.k,tmp.h,tmp.features)==(c.a,c.k,c.h,c.features)
            a = by[c.a]
            x,y = a.times[:c.h],b.times[:c.k]
            duplicate = (sum(min(abs(p-q) for q in y)<=D('.002') for p in x)>=2 or
                         (len(x)==len(y) and all(abs((q-p)-(v-u))<=D('.002')
                                                 for p,q,u,v in zip(x,x[1:],y,y[1:]))))
            future = [(v-t,r.line) for r in calls if r.role==1 for v in r.times if v>t]
            wait = min([s.HORIZON]+[v for v,_ in future])
            assert float(wait)<=c.y
            sign = decode(c.features[:-1])
            if sign is not None:
                assert abs(sign*c.features[9]-c.features[-1])<1e-9
            z['crossing_change'] += float(wait)!=c.y
            z['prefix_copy'] += duplicate
            z['unresolved'] += sign is None
            z['issue_disputed'] += c.b in bad
            z['endpoint_disputed'] += wait<s.HORIZON and any(v==wait and j in bad for v,j in future)
            z['scored'] += 1
            result.append((name,duplicate,cdf.Trial(day,day,c.features,sign,c.y,float(wait))))
    for d in ('140','143'):
        print('screen',screen,d,'represented clips',len({n for n,_,v in result if v.day==d}),
              'states',sorted(totals[d].items()))
    return result


def limits(e,x,y):
    # d CRPS(F,t)/dt = 2F(t)-1 between successive forecast knots.
    z = np.diff(e)@((1-x)**2-(1-y)**2)
    diff = z+np.r_[0.,np.cumsum(2*(x-y)*np.diff(e))]
    check = [parts.crps(e,x,t)-parts.crps(e,y,t) for t in e]
    assert np.max(np.abs(diff-check))<1e-9
    return float(min(diff)),float(max(diff))


def evaluate(train,test):
    ext,forecasts,scores = {},{},{}
    train_x = np.array([r.x for r in train])
    test_x = np.array([r.x for r in test])
    outside = (test_x<train_x.min(0))|(test_x>train_x.max(0))
    print('extrapolated cases',sum(outside.any(1)),'per feature',*outside.sum(0))
    for arm in 'ABDS':
        edges,fs = parts.predict(train,test,arm)
        if forecasts:
            assert np.array_equal(edges,e)
        e = edges
        forecasts[arm] = fs
        scores[arm] = []
        for (r,crps,brier),f in zip(cdf.curves(train,test,'across',arm),fs):
            loss = parts.crps(e,f,r.across)
            assert abs(loss-crps)<1e-9 and abs((f[-1]-(r.across<.6))**2-brier)<1e-9
            scores[arm].append((loss,brier))
    for a,b in ('AB','DS'):
        values = []
        for i,r in enumerate(test):
            ca,ba = scores[a][i]
            cb,bb = scores[b][i]
            lo,hi = limits(e,forecasts[a][i],forecasts[b][i])
            assert lo-1e-9<=ca-cb<=hi+1e-9
            values.append((r,(1000*(ca-cb),ba-bb,1000*lo,1000*hi)))
        for day in ('140','143','equal'):
            use = [(r,x) for r,x in values if day=='equal' or r.day==day]
            z = [cdf.aggregate([(r,x[j]) for r,x in use]) for j in range(4)]
            print(a+'-'+b,day,len(use),'CRPS gain ms, Brier gain, attainable ms interval',
                  *('%.8f'%v for v in z))


def main(args):
    if len(args)==6:
        sys.path.insert(0,args[5])
    s,_,_ = load_inputs(args[:3])
    train = cdf.panel(args[:3])
    clips,bad = convert(s,sheets(Path(args[3]),Path(args[4])))
    primary,allcases = [build(s,clips,bad,screen) for screen in (True,False)]
    assert not {r.day for r in train}&{'140','143'}
    if len({r.day for _,_,r in primary})<2:
        print('stop at primary date coverage')
        return
    for label,selection in [('primary',primary),('no dispute exclusion',allcases),
                            ('prefix screened',[v for v in primary if not v[1]])]:
        test = [r for _,_,r in selection]
        if len({r.day for r in test})<2:
            print(label,'insufficient coverage',len(test))
            continue
        for fit in (train,[r for r in train if r.block!='061']):
            print(label,'training size',len(fit),'test size',len(test))
            evaluate(fit,test)
    print('paired transfer checks passed')


if __name__=='__main__':
    main(sys.argv[1:])
