"""IC30. Independent check of known data, never a scoring program for fresh tracks."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t as student

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
stage, folder = sys.argv[1:]
assert stage in ('dates','fit','omit','weeks','all')
folder = Path(folder)/'experiments'
table = folder/'nearer-together/table/distances.csv'
currents = folder/'gulf-water/currents.csv.gz'
tides = folder/'tide-inside/tides.json'
for f,expected in [(table,'6820c3f0ce14d4a1d49f2955c927fb591631889a3eb1f2bdc7e4483a710a0d8b'),
                   (currents,'631bed71cc823ffcdbb733f0e60e0975ea0d4defe06bc4d8cdebd5b2f011a44b'),
                   (tides,'9b807db58d18cbae48252b314429610ce387238aa83332059c9de23eff403049')]:
    data = f.read_bytes()
    if f!=currents:
        data = data.replace(b'\r\n',b'\n')
    assert sha256(data).hexdigest()==expected,f

# Ship calibration in recorders.csv. Positions and headings in true EN.
sites = {'second':{'AEON2-507':-95.7,'AEON2ECS-507':-75.1,'AE22023-705':86.8},
         'jordan':{'AEON4-504':12.9,'AEON4JOB-929':-9.6}}
epoch = datetime(2020,1,1)
ear23 = 'AE22023-705'
with table.open(newline='') as f:
    records = list(csv.DictReader(f))


def stamp(row):
    tm = row['recording']
    # The supplied time is UTC. Limits within the file are minutes.
    start = datetime.strptime(tm,'%Y%m%dT%H%M%SZ' if len(tm)==16 else '%Y%m%dT%H%MZ')
    minutes = (float(row['from'])+float(row['to']))/2
    return start+timedelta(minutes=minutes)


def right(b):
    return np.array([math.cos(b),-math.sin(b)])


def axis():
    # The derivative of clockwise azimuth from displaced positions.
    for deg in range(0,360,15):
        theta = math.radians(deg)
        ray = np.array([math.sin(theta),math.cos(theta)])
        for motion in (np.array([1,0]),np.array([0,1])):
            a,b = [math.atan2(*(ray+eps*motion)) for eps in (-1e-5,1e-5)]
            diff = math.remainder(b-a,2*math.pi)/2e-5
            assert abs(diff-right(theta)@motion)<1e-8
    print('IC30-01 48 finite-difference direction checks passed')


def calendars(site):
    raw = [r for r in records if r['recorder'] in sites[site]]
    use = [r for r in raw if r['distance'] and r['compass']]
    assert all(r['turn_deg_min'] and r['from'] and r['to'] for r in use)
    keys = Counter((r['recorder'],r['recording'],int(r['whale'])) for r in raw)
    def days(seq):
        return {r['recording'][:8] for r in seq}
    old = days(use)
    print(site,'rows, usable, duplicate keys',len(raw),len(use),sum(keys.values())-len(keys))
    print('file dates all, protected, left out',len(days(raw)),len(old),len(days(raw)-old))
    print('file dates outside mask',*sorted(days(raw)-old))
    print('unprotected rows and files',sum(r['recording'][:8] not in old for r in raw),
          len({(r['recorder'],r['recording']) for r in raw if r['recording'][:8] not in old}))
    print('cross midnight all with times, usable',*[sum(stamp(r).strftime('%Y%m%d')!=r['recording'][:8]
          for r in seq if r['from'] and r['to']) for seq in (raw,use)])
    for rec,north in sites[site].items():
        errors = [abs(math.remainder(float(r['bearing'])-north-float(r['compass']),360))
                  for r in raw if r['recorder']==rec and r['bearing'] and r['compass']]
        print(rec,'checked angles',len(errors),'max diff %.3f'%max(errors),'above .55',sum(v>.550001 for v in errors))
    return use


axis()
usable = {k:calendars(k) for k in sites}
if stage=='dates':
    sys.exit(0)

periods = {'M2':12.4206012,'N2':12.65834751,'S2':12.,'K1':23.93447213,'O1':25.81933871}


def hours(dt):
    return (dt-epoch).total_seconds()/3600


def harmonics(clock):
    return np.column_stack([f(2*math.pi*np.array(clock)/p)
                            for p in periods.values() for f in (np.cos,np.sin)])


def rebuild():
    with gzip.open(currents,'rt') as f:
        archive = list(csv.DictReader(f))
    ref = json.loads(tides.read_text())
    out = {}
    checks = 0
    for loc in sites:
        series = [r for r in archive if r['place']==loc]
        clock = [hours(datetime.fromisoformat(r['time'].replace('Z',''))) for r in series]
        x = np.column_stack((np.ones(len(clock)),harmonics(clock)))
        assert len(set(clock))==len(clock)
        for layer in ('mean','top'):
            w = []
            for name,letter in [('east','u'),('north','v')]:
                y = np.array([float(row[f'{layer}_{name}'] or 'nan') for row in series])
                m = np.isfinite(y)
                # Independent normal equations including the mean.
                coeff = np.linalg.solve(x[m].T@x[m],x[m].T@y[m])[1:].round(5)
                want = [a for k in periods for a in ref[loc][layer][letter][k]]
                np.testing.assert_array_equal(coeff,want)
                w.append(coeff)
                checks += len(coeff)
            if layer=='mean':
                out[loc] = np.column_stack(w)
    print('IC30-02 coefficients reproduced',checks)
    return out

def sample(site,subset):
    data = sorted([r for r in usable[site] if r['recorder'] in subset],
                  key=lambda r:(r['recorder'],stamp(r),int(r['whale'])))
    dt = [stamp(r) for r in data]
    ranges = np.array([float(r['distance']) for r in data])
    length = np.array([max(float(r['to'])-float(r['from']),1) for r in data])
    angle = np.array([right(math.radians(float(r['compass']))) for r in data])
    rate = np.array([math.radians(float(r['turn_deg_min']))/60 for r in data])
    at = harmonics([hours(t) for t in dt])@flow[site]
    x = (angle*at).sum(axis=1)
    y = np.clip(ranges*rate,-1.5,1.5)
    weight = 1/(.25+(ranges*math.radians(.4)/(60*length))**2)
    idx = [(r['recorder'],z.date()) for r,z in zip(data,dt)]
    return idx,angle,x,y,weight


def blocks(idx,weekday=None):
    codes = []
    for rec,day in idx:
        if weekday is not None:
            first = day-timedelta(days=(day.weekday()-weekday)%7)
        elif not codes or codes[-1][0]!=rec or (day-last).days>1 or (day-first).days>=7:
            first = day
        codes.append((rec,first))
        last = day
    return codes


def parts(sample,keys,signs=(1,1)):
    idx,a,x,y,w = sample
    x = signs[0]*x
    y = signs[1]*y
    # Eliminate the 2D steady velocity by a two-by-two weighted solve.
    pieces = np.zeros((len(x),2))
    members = defaultdict(list)
    for i,k in enumerate(keys):
        members[k].append(i)
    for ii in members.values():
        mat = a[ii]
        weights = w[ii,None]
        z = np.column_stack((y[ii],x[ii]))
        h = mat.T@(weights*mat)+np.eye(2)/.09
        adj = np.linalg.solve(h,mat.T@(weights*z))
        pieces[ii] = x[ii,None]*weights*(z-mat@adj)
    return pieces


def totals(pieces,keys):
    unique = sorted(set(keys))
    names = {k:i for i,k in enumerate(unique)}
    z = np.zeros((len(unique),2))
    np.add.at(z,[names[k] for k in keys],pieces)
    return unique,z


def interval(z):
    n = len(z)
    num,den = z.sum(0)
    point = num/den
    eff = den**2/(z[:,1]@z[:,1])
    rng = np.random.default_rng(5)
    inds = rng.integers(n,size=(4000,n))
    a,b = z[inds].sum(axis=1).T
    ci = np.percentile(a/b,[2.5,97.5])
    lo,hi = point+(ci-point)*student.ppf(.975,max(1.,eff-1))/1.96
    return np.array([point,lo,hi,eff])


def shown(v):
    return ' '.join(f'{x:+.6f}' for x in v)


targets = {
    'second': (1034,77,12.6,.4,.10,.68),
    'jordan': (1083,62,13.8,.46,.01,1.00),
    ear23: (183,24,6.5,1.02,.34,2.39),
    'AEON2-507': (352,28,4.5,.34,-.48,.79),
    'AEON2ECS-507': (499,25,5.6,.21,-.55,.93),
    'AEON4-504': (625,35,7.1,.34,0.,.96),
    'AEON4JOB-929': (458,27,7.2,.62,-.55,1.74)
}


def panel(loc,k):
    batch = sample(loc,sites[loc] if k==loc else {k})
    keys = blocks(batch[0])
    pieces = parts(batch,keys)
    names,z = totals(pieces,keys)
    value = interval(z)
    n,units,eff,*ref = targets[k]
    print(k,len(keys),len(z),shown(value))
    assert (len(keys),len(z))==(n,units)
    assert round(value[3],1)==eff and list(np.round(value[:3],2))==ref
    for sx,sy in [(-1,-1),(-1,1),(1,-1)]:
        other = parts(batch,keys,(sx,sy))
        np.testing.assert_allclose(other,pieces*np.array([sx*sy,1]),rtol=0,atol=1e-10)
    return batch,pieces,names,z


flow = rebuild()
fits = {key:panel(name,key) for name,recorders in sites.items() for key in (name,*recorders)}
if stage=='fit':
    sys.exit(0)

def leverage(key):
    _,_,names,z = fits[key]
    den = z[:,1]/z[:,1].sum()
    estimates = np.array([interval(np.delete(z,i,axis=0)) for i in range(len(z))])
    print(key,'remove one original stretch, min and max by column',shown(estimates.min(axis=0)),'/',shown(estimates.max(axis=0)))
    print('positive lower',sum(estimates[:,1]>0),'of',len(z))
    for label,i in [('heaviest',den.argmax()),('lowest point',estimates[:,0].argmin()),('lowest endpoint',estimates[:,1].argmin())]:
        print(label,*names[i],'weight %.5f'%den[i],shown(estimates[i]))
    for station in sorted({k[0] for k in names}):
        mask = [k[0]!=station for k in names]
        if sum(mask):
            print('omit recorder',station,shown(interval(z[mask])))


def weeks(key):
    batch,pieces,names,z = fits[key]
    for j in range(7):
        ids = blocks(batch[0],j)
        _,fixed = totals(pieces,ids)
        _,recalc = totals(parts(batch,ids),ids)
        assert np.all(fixed[:,1]>0) and np.all(recalc[:,1]>0)
        np.testing.assert_allclose(fixed.sum(axis=0),z.sum(axis=0),rtol=1e-10)
        print(key,'Mo Tu We Th Fr Sa Su'.split()[j],len(fixed),shown(interval(fixed)),shown(interval(recalc)))


if stage in ('omit','all'):
    print('IC30-03 share, lower, upper, equivalent weight count')
    for key in ('second',ear23,'jordan'):
        leverage(key)
if stage in ('weeks','all'):
    print('IC30-04 week count, fixed fit share lower upper weight count, regrouped share lower upper weight count')
    for key in ('second',ear23,'jordan'):
        weeks(key)
