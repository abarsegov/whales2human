"""WY-03 | python -IB outside_native.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
from decimal import Decimal as D
from math import ceil,floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_descent import dives,load,role,state
from outside_order import bounds,transition


def keep(tag,r):
    return tag!='sw106a' or D(r['TsTo'])<=30625


def revised(rows,tracks):
    fixed = {tag:[r for r in seq if keep(tag,r)] for tag,seq in rows.items()}
    counts = defaultdict(Counter)
    bins = defaultdict(set)
    for tag,seq in fixed.items():
        t = tracks[tag]
        for r in seq:
            i = floor(D(r['TsTo']))
            if r['guy_coda_type']!='5R1' or i<10 or i+10>=len(t.z):
                continue
            k = state(t.filled,i)
            group = 'own' if r['Focal']=='1.0' else 'other'
            counts[group][k] += 1
            bins[group,k].add((tag,i//300))
            if group=='other':
                counts[role(r)][k] += 1
                bins[role(r),k].add((tag,i//300))
    for group in ('own','other','outside','unknown'):
        cells = [counts[group][k] for k in range(4)]
        sections = [len(bins[group,k]) for k in range(4)]
        print('check revised',group,cells,sections)
        if group=='own':
            assert cells==[2,240,0,0] and sections==[2,29,0,0]
        if group=='other':
            assert cells==[3,242,1,21] and sections==[2,25,1,6]
    assert dives(fixed,tracks,False)==[146,34,38,24,18,21,3,11,6]
    dives(fixed,tracks,True)
    return fixed


def groups(rows,tracks):
    roster = {}
    eligible = {}
    for tag,seq in rows.items():
        t = tracks[tag]
        all_calls = sorted([(D(r['TsTo']),j,r) for j,r in enumerate(seq)
                            if role(r)=='outside' and r['guy_coda_type']=='5R1'])
        for k,(s,j,r) in enumerate(all_calls):
            if any(s-u<300 for u,_,_ in all_calls[:k]):
                continue
            key = (tag,s)
            roster[key] = r
            edge = bounds(r)
            if edge and s>=t.start+300 and transition(t,*edge,20) is not None:
                eligible[key] = r
    return roster,eligible


def endpoints(r,fs):
    t = D(r['TsTo'])
    last = t + max(D(r['Duration']),sum(D(r[f'ICI{i}']) for i in range(1,5)))
    rate = D(str(fs))
    a,b = ceil(t*rate)-1,floor(last*rate)+1
    assert a<t*rate<=last*rate<b
    return a,b


def native(tag,t,folders):
    name = 'sw'+t.day[2:4]+'_'+tag[2:]+'prh*.mat'
    path = next(f for d in folders for f in d.glob(name))
    mat = loadmat(path,variable_names=['p','fs'])
    p = np.ravel(mat['p']).astype(float)
    fs = float(np.ravel(mat['fs'])[0])
    assert np.array_equal(t.z,p[np.floor(np.arange(len(t.z))*fs).astype(int)],equal_nan=True)
    return p,fs


def raw_code(t,p,fs,r,width,gap):
    a,b = endpoints(r,fs)
    n = round(fs*width)
    a -= round(fs*gap)
    b += round(fs*gap)
    def speed(i):
        if i<t.start*fs or i+n>=min(len(p),t.end*fs) or not np.isfinite(p[i:i+n+1]).all():
            return None
        return int((p[i+n]-p[i])*fs/n>.5)
    return speed(a-n),speed(b)


def duration(p,fs,r):
    a = endpoints(r,fs)[0]
    k = round(300*fs)
    window = p[a-k:a+1]
    if len(window)<k+1 or not np.isfinite(window).all():
        return None
    last = np.flatnonzero(window<=10)
    if not len(last):
        return 300.
    # From the first deep sample in the run through the final pre-onset sample.
    return max(0,(k-last[-1]-1)/fs)


def vec(c):
    return [c[0,0],c[0,1],c[1,0],c[1,1],c['missing']]


def test(repo,table,*folders):
    rows,tracks = load(repo,table,*folders)
    fixed = revised(rows,tracks)
    roster,eligible = groups(rows,tracks)
    now,again = groups(fixed,tracks)
    print('check all first marks, eligible, after revision, changed eligible',
          len(roster),len(eligible),len(now),len(again),len(eligible.keys()^again.keys()))
    assert len(roster)==24 and len(eligible)==20
    modes = [(5,0),(20,0),(60,0),(20,10)]
    first = {m:defaultdict(Counter) for m in modes}
    down = {m:defaultdict(Counter) for m in modes}
    time = []
    old = Counter()
    for tag,t in tracks.items():
        events = [r for r in rows[tag] if r['guy_coda_type']=='5R1' and role(r)=='outside']
        if not events:
            continue
        p,fs = native(tag,t,folders)
        for r in events:
            key = tag,D(r['TsTo'])
            chosen = eligible.get(key) is r
            i = floor(key[1])
            original = 10<=i<len(t.z)-10 and state(t.filled,i)==1
            if chosen:
                prior = transition(t,*bounds(r),20)
                old[prior] += 1
                if prior==3:
                    time.append(duration(p,fs,r))
            for m in modes:
                u,v = raw_code(t,p,fs,r,*m)
                if chosen:
                    first[m][t.day]['missing' if None in (u,v) else (u,v)] += 1
                if original:
                    down[m][t.day][u] += 1
    assert old==Counter({3:15,0:5})
    print('audit width gap transitions neither new ended continuing missing. Original 239 prior slow fast missing')
    for m in modes:
        all_first,all_down = Counter(),Counter()
        for day in sorted(set(first[m])|set(down[m])):
            u = first[m][day]
            v = down[m][day]
            print('date',day,*m,vec(u),[v[0],v[1],v[None]])
            all_first.update(u)
            all_down.update(v)
        upper = all_first[0,1]+all_first['missing']+4
        assert sum(all_first.values())==20 and sum(all_down.values())==239
        print('summary',*m,vec(all_first),[all_down[0],all_down[1],all_down[None]],
              'upper of 24',upper,'common possible',upper>=12)
    good = [v for v in time if v is not None]
    print('summary 10 m prior duration n, missing, censored, at least 10s and 30s',len(time),
          len(time)-len(good),sum(x>=300 for x in good),sum(x>=10 for x in good),sum(x>=30 for x in good))
    print('decision strict zero survives all variants',all(not any(c[0,1] for c in by_day.values()) for by_day in first.values()))


if __name__=='__main__':
    test(*map(Path,sys.argv[1:]))
