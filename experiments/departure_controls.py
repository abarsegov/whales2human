"""DW-03. Frozen controls on the 31-alert DW-02 panel and own-coda timers."""
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import departure_alarm as da


def labels(table):
    own = defaultdict(set)
    with table.open(encoding='utf-8-sig',newline='') as h:
        for r in csv.DictReader(h):
            if float(r['Focal'] or -1)==1:
                own[r['Tag']].add(float(r['TsTo']))
    return {k:np.asarray(sorted(v)) for k,v in own.items()}


def timers(table,folders):
    calls = [{},labels(table)]
    sides = [[],[]]
    periods = []
    for tag,z,other in da.source(table,folders):
        P,_ = da.periods(tag,z)
        periods.extend(P)
        calls[0][tag] = other
        for side in [0,1]:
            times = calls[side].get(tag,np.array([]))
            times = times[(times>=0)&(times<len(z))]
            calls[side][tag] = times
            alarms = da.reference(z,times)
            for i,(start,hit) in sorted(alarms.items()):
                p, = [p for p in P if p.start==start and p.end>i]
                assert hit==(p.result(i) is not None) and p.usable(i)
                sides[side].append((p,i))
    assert len(sides[0])==31 and sum(p.result(i) is not None for p,i in sides[0])==13
    return periods,sides,calls


def distances(x,y):
    a,b = [np.clip(p.z[i-59:i+1],0,10) for p,i in (x,y)]
    assert len(a)==len(b)==60 and np.isfinite(a+b).all()
    return float(np.mean((a-b)**2)+(a[-1]-b[-1])**2)


def match(P,A,C,kind='all',motion=False,omit=None):
    result = []
    for p,i in A:
        date = p.tag[:-1]
        if date==omit:
            continue
        refs = defaultdict(list)
        for g in P:
            day = g.tag[:-1]
            if day in (date,omit):
                continue
            t = i-p.start+g.start
            if t>=g.end or not g.z[t]<10 or not g.usable(t):
                continue
            onsets = C[g.tag]
            j = onsets.searchsorted(t,side='right')-1
            if kind!='all':
                if j<0 or onsets[j]<g.start:
                    continue
                gap = t-onsets[j]
                if (kind=='old' and gap<300) or (kind=='recent' and gap>=300):
                    continue
            d = distances((p,i),(g,t)) if motion else 0.
            refs[day].append((d,g.tag,g.start,int(g.result(t) is not None)))
        if len(refs)<2:
            result.append(None)
            continue
        if motion:
            picked = [min(v) for v in refs.values()]
            base = np.mean([e[-1] for e in picked])
            dist = [e[0]**.5 for e in picked]
        else:
            base = np.mean([np.mean([e[-1] for e in v]) for v in refs.values()])
            dist = []
        result.append((date,(p.tag,p.start),int(p.result(i) is not None),base,dist))
    return result


def averages(records,key):
    g = defaultdict(list)
    for r in records:
        g[r[key]].append(r[2]-r[3])
    return {k:float(np.mean(v)) for k,v in g.items()}


def avg(x):
    return np.mean(list(x)) if len(x) else np.nan


def show(name,out):
    keep = [r for r in out if r is not None]
    d = averages(keep,0)
    dist = [v for r in keep for v in r[4]]
    alarm = avg([r[2]-r[3] for r in keep])
    hits = sum(r[2] for r in keep)
    wins = sum(v>1e-12 for v in d.values())
    print('%-22s hit %2d/%2d out %2d wins %d/%d date %+7.3f alarm %+7.3f'%(
        name,hits,len(keep),len(out)-len(keep),wins,len(d),100*avg(d.values()),100*alarm),
        'd %.3f'%np.median(dist) if dist else '')
    return d,alarm,len(keep),wins


def stability(rows,dates):
    groups = averages(rows,1)
    bydate = defaultdict(list)
    for (tag,_),value in groups.items():
        bydate[tag[:-1]].append(value)
    no_single = [v for k,v in dates.items() if sum(r[0]==k for r in rows)>1]
    tail = [sum(a*b for a,b in zip(sign,dates.values())) for sign in product((-1,1),repeat=len(dates))]
    print('equal periods %+.3f pp, periods then dates %+.3f pp, nonsingle dates %+.3f pp (%d)'%(
        100*avg(groups.values()),100*avg([np.mean(v) for v in bydate.values()]),100*avg(no_single),len(no_single)))
    print('date sign flips >= observed',sum(v>=sum(dates.values())-1e-12 for v in tail),'of',len(tail))


def main(table,folders):
    if not __debug__:
        raise RuntimeError('requires assertions')
    P,(A,B),(C,D) = timers(table,folders)
    raw = match(P,A,C)
    baseline = show('age',raw)[0]
    assert len(baseline)==8 and abs(avg(baseline.values())-.174725)<1e-6 and None not in raw
    stability(raw,baseline)
    show('age + nonwearer',match(P,A,C,'any'))
    show('age + motion',match(P,A,C,'all',True))
    joint,alarm,n,wins = show('joint',match(P,A,C,'any',True))
    show('joint older cue',match(P,A,C,'old',True))
    show('joint recent cue',match(P,A,C,'recent',True))
    first = {}
    for p,i in A:
        first.setdefault((p.tag,p.start),(p,i))
    one = show('joint first',match(P,list(first.values()),C,'any',True))[0]
    show('wearer age',match(P,B,D))
    own = show('wearer joint',match(P,B,D,'any',True))[0]
    shared = sorted(set(joint)&set(own))
    differences = [joint[d]-own[d] for d in shared]
    print('shared dates',len(shared),'difference pp %+.3f'%(100*avg(differences)),
          'wins',sum(v>1e-12 for v in differences))
    for d in sorted(set(joint)|set(own)):
        print(d,'nonwearer %+.3f wearer %+.3f'%(100*joint.get(d,np.nan),100*own.get(d,np.nan)))
    far = [(p,i) for p,i in A if not any(p.tag==g.tag and abs(i-t)<=60 for g,t in B)]
    print('near wearer warning',len(A)-len(far),'of',len(A))
    separate = show('joint apart',match(P,far,C,'any',True))[0]
    ok = n>=10 and len(joint)>=5 and wins>len(joint)/2 and avg(joint.values())>=.1 and alarm>=.1
    for d in sorted({p.tag[:-1] for p in P}):
        gone = show('joint without '+d,match(P,A,C,'any',True,d))[0]
        ok &= avg(gone.values())>0
    ok &= all(len(g)>=3 and avg(g.values())>0 for g in [one,separate])
    source = len(shared)>=4 and avg(differences)>0 and sum(v>1e-12 for v in differences)>len(shared)/2
    print('DW-03 timing',bool(ok),'caller contrast',bool(source),'both',bool(ok and source))


if __name__=='__main__':
    main(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
