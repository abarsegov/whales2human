"""VR-04. python -I vertical_rate.py clall.txt. Keep the other three scripts together."""
from collections import Counter, defaultdict
from datetime import date,timedelta
from decimal import Decimal as D
from math import ceil, floor, isfinite
from pathlib import Path
from statistics import fmean
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import vertical_brackets as b
from vertical_brackets import m,v,DAYS,EPS

if not __debug__:
    raise RuntimeError("Run with assertions")
TYPE = re.compile(r'[a-z]{2}([0-9]{2}_[0-9]{3})[a-z]')
OMIT = {d[2:] for d in DAYS}


def daycode(code):
    year,doy = code.split('_')
    return date(2000+int(year),1,1)+timedelta(days=int(doy)-1)


def retain(bins,t,z):
    # Even numbers are closed measurement windows, odd are the open intervals.
    q = int(t//20)
    if t<q*20:
        q -= 1
    offset = t-q*20
    key = 2*q+(0 if offset==0 else 1 if offset<15 else 2)
    old = bins.get(key)
    if old is None:
        bins[key] = [t,z,t,z]
    else:
        if t<=old[0]:
            old[0],old[1] = t,z
        if t>=old[2]:
            old[2],old[3] = t,z


def compact(bins):
    rows = {}
    for p,x,q,y in bins.values():
        rows[p],rows[q] = x,y
    return v.Series(rows)


def synthetic():
    full,bins = {},{}
    for j,s in enumerate(['-25','-24','-20','-5','-0.5','0','0.25','1','14.999',
                          '15','17','20','20.001','0','15','-5','34.99','35','40','40']):
        t = D(s)
        full[t] = j+1
        retain(bins,t,j+1)
    a,c = v.Series(full),compact(bins)
    for tick in range(-80,101,20):
        assert a.z(tick)==c.z(tick) and b.flanks(a,tick)==b.flanks(c,tick)
    print('first/last compression with exact edges and repeats passed')


def read_others(path):
    bins = defaultdict(dict)
    rejected = Counter()
    tags = {}
    with path.open() as f:
        assert next(f).split()==['"sss"','"tag"','"z"']
        for row in f:
            _,s,tag,z = row.split()
            tag = tag.strip('"')
            if tag not in tags:
                match = TYPE.fullmatch(tag)
                tags[tag] = match.group(1) if match else None
            key = tags[tag]
            if key is None:
                rejected[tag] += 1
                continue
            if key in OMIT or s=='NA' or z=='NA':
                continue
            t,y = D(s),float(z)
            if t.is_finite() and isfinite(y):
                retain(bins[tag],t,y)
    print('other tags',len(bins),'nonmatching labels / rows',len(rejected),sum(rejected.values()))
    return bins


def profiles(path):
    byday = defaultdict(list)
    bins = read_others(path)
    n = Counter()
    while bins:
        tag,cuts = bins.popitem()
        code = TYPE.fullmatch(tag).group(1)
        assert code not in OMIT
        series = compact(cuts)
        for t in range(120*ceil(series.times[0]/120),floor(series.times[-1])+1,120):
            z = [series.z(j) for j in range(t-120,t+1,20)]
            if None in z or min(z[3],z[6])<100:
                continue
            n['eligible'] += 1
            for tick in (t+20,t+40,t+60):
                y = series.z(tick)
                if y is None:
                    n['unobserved'] += 1
                    continue
                sides = b.flanks(series,tick)
                if None in sides:
                    n['unbracketed'] += 1
                    continue
                byday[code].append((sides,y))
    print('eligible B / unknown nodes / lack two flanks',n['eligible'],n['unobserved'],n['unbracketed'])
    assert sum(map(len,byday.values()))+n['unobserved']+n['unbracketed']==n['eligible']*3
    return byday


def rate_summary(groups,V,limits,label):
    groups = {d:x for d,x in groups.items() if x}
    assert groups
    rates = {d:max(b.rate(pair,y) for pair,y in x) for d,x in groups.items()}
    print(label,'days / masks',len(groups),sum(map(len,groups.values())))
    for speed in (V,V*2):
        misses = {d:sum(not b.contains(b.interval(pair,speed),y) for pair,y in x) for d,x in groups.items()}
        print(' V multiple',round(speed/V),'misses / dates',sum(misses.values()),sum(n>0 for n in misses.values()),
              'equal-day fraction %.8f' % fmean(misses[d]/len(x) for d,x in groups.items()))
    for target,speed in limits:
        hits = {d:sum(b.rate(pair,y)>speed for pair,y in x) for d,x in groups.items()}
        print(' above tipping rate for',target,'m, masks / days',sum(hits.values()),sum(n>0 for n in hits.values()))
    rank = sorted(rates,key=lambda d:(-rates[d],d))
    print(' highest rates by day',[(d,round(rates[d],8)) for d in rank[:2]])
    return [rates[d] for d in rank[:2]]


def main(path):
    synthetic()
    data = v.source(path)  # verifies the complete SHA-256 before any scoring
    chosen,future,current = m.match(data)
    cap = max(m.scale(z) for z in future.values())
    V = cap/20
    pairs = {(key,i):b.flanks(data[key[0]],key[1]+20*i)
             for key,z in future.items() for i,x in enumerate(z) if x is None}
    def estimate(speed,days=DAYS):
        bounds = {k:b.vertices(z,cap,{i:b.interval(pairs[k,i],speed)
                 for i,y in enumerate(z) if y is None}) for k,z in future.items()}
        assert all(x is not None for x in bounds.values())
        return b.contrast(chosen,current,bounds,days)
    for speed,ref in [(V,(-4.049547,-.482187)),(2*V,(-4.799529,2.421490))]:
        result = estimate(speed)
        print('VR-03 replay',round(speed,8),[round(x,7) for x in result])
        assert all(abs(a-y)<1e-6 for a,y in zip(ref,result))
    tipping = []
    for target in (0,1):
        lo,hi = V,2*V
        for _ in range(32):
            mid = (lo+hi)/2
            if estimate(mid)[1]>=target:
                hi = mid
            else:
                lo = mid
        assert hi-lo<1e-7 and estimate(lo)[1]<target<=estimate(hi)[1]
        print('target',target,'tipping rate %.9f' % hi)
        tipping.append((target,hi))
    groups = profiles(path)
    assert len(groups)>1
    peaks = rate_summary(groups,V,tipping,'other dates')
    near = {d for d in groups if any(abs((daycode(d)-daycode(o)).days)<=1 for o in OMIT)}
    print('adjacent dates excluded',len(near))
    rate_summary({d:p for d,p in groups.items() if d not in near},V,tipping,'no adjacent dates')
    rate_summary({d:[(s,y) for s,y in p if s[0][0]+s[1][0]<=10.693365] for d,p in groups.items()},
                 V,tipping,'within real gap widths')
    for peak in peaks:
        speed = max(V,peak)
        print('cap rate %.9f' % speed,'four dates and no singleton',
              *[[round(x,7) for x in estimate(speed,days)] for days in (DAYS,DAYS[:2]+DAYS[3:])])
    print('compression, source, endpoints, inversion and outcome replay checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
