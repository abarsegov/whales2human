"""M01 slope replication and calendar influence. Read data blobs only."""
from collections import defaultdict
import csv
from datetime import datetime, date
import gzip
from io import StringIO
import json
import subprocess
import sys

import numpy as np

stage, repo = sys.argv[1:]
if not __debug__ or stage not in ('water','main','stress','all'):
    raise ValueError('use water, main, stress or all with assertions enabled')
rev = '397a24d8cd7f16e44af40657a3740560f96cbc91'
PERIOD = np.array([12.4206012, 12.65834751, 12., 23.93447213, 25.81933871])
EPOCH = datetime(2020,1,1)
RAD = np.pi/180


def blob(repo, rev, name):
    v = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob', rev + ':experiments/' + name])
    return (gzip.decompress(v) if name.endswith('.gz') else v).decode('utf-8-sig')


def rows(repo, rev, name):
    return csv.DictReader(StringIO(blob(repo, rev, name)))


def harmonics(h):
    phase = 2 * np.pi * np.asarray(h)[:, None] / PERIOD
    return np.c_[np.cos(phase), np.sin(phase)]


def trajectory(name, series):
    t, b = np.array(series).T
    start = datetime.strptime(name.split('.')[1][:15], '%Y%m%dT%H%M%S')
    h = ((start - EPOCH).total_seconds() + t.mean()) / 3600
    # Explicit slope/intercept fit. Retain the table's continuous angle convention.
    a = (t - t.mean()) / 60
    design = np.c_[np.ones(len(a)), a]
    theta = np.linalg.lstsq(design, b, rcond=None)[0]
    error = b - design @ theta
    se = np.sqrt(2 * max(np.dot(error, error)/(len(t)-2), .05**2) / (a @ a))
    return h, b.mean(), theta[1], se


def wrap(x):
    return (x + 180) % 360 - 180


def compass(frame, swap, north, b):
    # Split the stored ray into x along first arm and y toward the second.
    # The hydrophone arms need not be exactly perpendicular in the estimated frame.
    def vector(deg):
        return np.stack([np.cos(deg * RAD), np.sin(deg * RAD)], axis=-1)
    x, v = [vector(frame[k]) for k in (('four', 'two') if swap else ('two', 'four'))]
    y = v - np.dot(v, x) * x
    y /= np.linalg.norm(y)
    handedness = np.sign(x[0]*y[1] - y[0]*x[1])
    rays = vector(np.asarray(b))
    return wrap(np.arctan2(rays @ y, rays @ x) / RAD - north), handedness


def read_tracks():
    frame = json.loads(blob(repo,rev,'gulf-water/frames.json'))
    ranges = {(r['recording'],int(r['whale'])): float(r['range_m'])
              for r in rows(repo,rev,'gulf-water/measured/ranges.csv')}
    locations = {'aeon4/AMAR504':(True,12.9),'aeon4-job/AMAR929':(False,-9.6)}
    raw = defaultdict(list)
    for r in rows(repo,rev,'aeon/built-inside.csv.gz'):
        name = r['recording']
        key = r['station_day'][:-8]+'/'+name.split('.')[0]
        k = name,int(r['whale'])
        if key in locations and k in ranges:
            raw[key,k,r['station_day'][-8:]].append((float(r['second']),float(r['bearing'])))
    data = []
    for (key,k,d),xy in raw.items():
        if len(xy)<4:
            continue
        h,b,drift,error = trajectory(k[0],xy)
        deg,sense = compass(frame[key],*locations[key],b)
        dist = ranges[k]*RAD/60
        data.append([int(key[-3:]),date.fromisoformat(d).toordinal(),h,deg,
                     sense*drift*dist,error*dist])
    assert len(data)==1045
    return np.array(sorted(data)).T


def channels(records,kind,unit):
    return np.array([[float(r[kind+'_'+side])/unit for side in ('east','north')] for r in records])


def fit(times,vector):
    h = (np.array(times,dtype='datetime64[s]')-np.datetime64('2020-01-01'))/np.timedelta64(1,'h')
    design = harmonics(h)
    coef = np.linalg.lstsq(np.c_[np.ones(len(h)),design],vector,rcond=None)[0][1:]
    return coef,design@coef


def rms(x):
    return np.sqrt(np.sum(x*x)/len(x))


def tide(kind):
    a = channels(measured,kind,100)
    coef,observed = fit([x['hour_utc'] for x in measured],a)
    model = channels([joint[k]['buoy'] for k in dates],kind,1)
    _,moored = fit(dates,model)
    _,remote = fit(dates,channels([joint[k]['jordan'] for k in dates],kind,1))
    u,v = moored.T
    # Least squares for one shared rotation and scale in east and north.
    design = np.block([[u[:,None],-v[:,None]],[v[:,None],u[:,None]]])
    x,y = np.linalg.lstsq(design,remote.T.ravel(),rcond=None)[0]
    mult,angle = np.hypot(x,y),np.arctan2(y,x)/RAD
    speeds = np.array([rms(moored),rms(model-moored),rms(observed),rms(a-observed)])
    print(kind,'model tide/rest, buoy tide/rest m/s',*['%.6f'%z for z in speeds],
          'residual ratio %.4f transfer %.6f angle %.4f'%(speeds[3]/speeds[1],mult,angle))
    ref = ([.148,.058,.140,.118],1.27,-18) if kind=='mean' else ([.185,.077,.227,.196],1.21,-17)
    np.testing.assert_allclose(speeds,ref[0],atol=.000501,rtol=0)
    assert abs(mult-ref[1])<=.00501 and abs(angle-ref[2])<=.501
    flow = harmonics(hours)@coef@np.array([[x,y],[-y,x]])
    return (flow*np.column_stack((np.cos(bearing*RAD),-np.sin(bearing*RAD)))).sum(axis=1)


device,day,hours,bearing,velocity,se = read_tracks()
day = day.astype(int)
weight = 1/(.5**2+se**2)
outcome = np.clip(velocity,-1.5,1.5)
measured = list(rows(repo,rev,'gulf-water/measured/M01-currents.csv.gz'))
joint = defaultdict(dict)
for r in rows(repo,rev,'gulf-water/buoy-model.csv.gz'):
    joint[r['time']][r['place']] = r
dates = sorted(k for k in joint if 'buoy' in joint[k] and 'jordan' in joint[k])
print('BS-01 tracks dates buoy hours model matches',len(day),len(set(day)),len(measured),len(dates))
water = {k:tide(k) for k in ('mean','top')}
if stage=='water':
    sys.exit(0)

def ratios(kind):
    x = water[kind]
    return x*weight*outcome,x*x*weight


def interval(kind,n,seed):
    rng = np.random.default_rng(seed)
    x = water[kind]
    slope = np.linalg.lstsq((x*np.sqrt(weight))[:,None],outcome*np.sqrt(weight),rcond=None)[0][0]
    num,den = ratios(kind)
    assert abs(slope-num.sum()/den.sum())<1e-10
    ends = []
    for offset in range(7):
        code = (day+offset)//7
        labels = sorted(set(code))
        pieces = np.array([(num[code==i].sum(),den[code==i].sum()) for i in labels])
        picks = rng.integers(len(labels),size=(n,len(labels)))
        counts = np.zeros((n,len(labels)),dtype=int)
        np.add.at(counts,(np.arange(n)[:,None],picks),1)
        top,bottom = (counts@pieces).T
        assert np.min(bottom)>0
        ends.append(np.quantile(top/bottom,[.025,.975]))
    lo,hi = np.array(ends).T
    print(kind,n,'slope %.6f envelope %.6f %.6f'%(slope,min(lo),max(hi)),
          'lower>0 upper<1',int(sum(lo>0)),int(sum(hi<1)))
    print('week offsets 0..6',*['[%+.5f,%+.5f]'%tuple(v) for v in ends])
    if n==2000:
        want = [.43,-.10,1.02] if kind=='mean' else [.28,-.07,.66]
        np.testing.assert_allclose([slope,min(lo),max(hi)],want,atol=.0051,rtol=0)


if stage in ('main','all'):
    print('BS-02')
    for k in water:
        interval(k,2000,5)
if stage=='main':
    sys.exit(0)


def omit(kind):
    a,b = ratios(kind)
    for k in sorted(set(device)):
        take = device==k
        print(kind,'device',int(k),sum(take),'slope %.6f'%(a[take].sum()/b[take].sum()))
    # Every seven-day interval hitting a recorded day starts 0..6 days before one.
    cuts = {tuple(d for d in sorted(set(day)) if s<=d<s+7)
            for s in {d-j for d in set(day) for j in range(7)}}
    values = []
    for cut in sorted(cuts):
        omit = np.isin(day,cut)
        values.append((a[~omit].sum()/b[~omit].sum(),b[omit].sum()/b.sum(),cut))
    def span(z):
        return '/'.join(date.fromordinal(int(i)).isoformat() for i in (z[2][0],z[2][-1]))
    light,heavy = min(values),max(values)
    largest = max(values,key=lambda v:v[1])
    print(kind,'positive / total',sum(q[0]>0 for q in values),len(values),
          'min %.6f'%light[0],span(light),'max %.6f'%heavy[0],span(heavy),
          'largest denominator share %.6f'%largest[1],span(largest))


print('BS-03')
for k in water:
    omit(k)
print('BS-04')
for k in water:
    interval(k,20000,20261226)
