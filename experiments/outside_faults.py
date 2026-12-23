"""WY-06 | python -IB outside_faults.py FAULTS_CSV CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
import csv
from dataclasses import replace
from decimal import Decimal as D
from hashlib import sha1
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_descent import deep,load,role,state
from outside_first import firsts,start
from outside_order import transition,bounds
from outside_native import endpoints,groups,keep,native,raw_code


def faults(p,fs):
    # #1927 sample criteria, reconstructed to avoid rounding input boundaries.
    z = np.where(np.isfinite(p),p,0.)
    bad = ~np.isfinite(p) | (z < -5) | (z>2000)
    bad |= abs(z-median_filter(z,size=int(5*fs)|1,mode='reflect'))>5
    w = round(fs)
    for k in np.flatnonzero(abs(z[w:]-z[:-w])>10):
        bad[k:k+w+1] = True
    found = []
    for k in np.flatnonzero(bad):
        if not found or k-found[-1][1]>=10*fs:
            found.append([k,k,1])
        else:
            found[-1][1:] = [k,found[-1][2]+1]
    return found


def fix(p,fs,found):
    gap = np.zeros(len(p),dtype=bool)
    w = round(fs)
    for i,j,n in found:
        gap[max(0,i-w):j+w+1] = True
    fixed = p.copy()
    fixed[gap] = np.interp(np.flatnonzero(gap),np.flatnonzero(~gap),p[~gap])
    return fixed,gap


def catalogue(path):
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='3a642018223d3d7bc17b04badec4e4d7e3c267b6'
    by_tag = defaultdict(list)
    for r in csv.DictReader(raw.decode().splitlines()):
        by_tag[r['tag']].append((float(r['start_s']),float(r['end_s']),int(r['bad_samples'])))
    assert sum(map(len,by_tag.values()))==33
    return by_tag


def measures(rows,tracks):
    windows = {}
    counts = Counter()
    marks = {}
    for tag,t in tracks.items():
        calls = [r for r in rows[tag] if keep(tag,r) and role(r) in ('outside','own')
                 and r['guy_coda_type']=='5R1']
        calls.sort(key=start)
        for r in calls:
            i = floor(start(r))
            if 10<=i<len(t.z)-10:
                marks[id(r)] = state(t.filled,i)
        for a,_ in deep(t.filled):
            result = firsts(calls,a)
            members = {}
            for r in calls:
                if a<=start(r)<a+300:
                    members.setdefault(role(r),id(r))
            windows[tag,a] = (members,result)
            counts['all'] += 1
            counts['joint'] += int(len(members)==2)
            counts.update(members.keys())
    return windows,[counts[k] for k in ['all','own','outside','joint']],marks


def audit(file,repo,table,*folders):
    inventory = catalogue(file)
    rows,tracks = load(repo,table,*folders)
    verified = {}
    for tag,t in tracks.items():
        p,fs = native(tag,t,folders)
        found = faults(p,fs)
        filename = 'sw'+t.day[2:4]+'_'+tag[2:]
        records = [(round(i/fs,1),round(j/fs,1),n) for i,j,n in found]
        assert records==inventory[filename],(tag,records,inventory[filename])
        verified[tag] = found
    print('check interval boundaries and bad samples, tags, affected, intervals',
          len(verified),sum(bool(a) for a in verified.values()),sum(map(len,verified.values())))
    _,primary = groups(rows,tracks)
    assert len(primary)==20
    revised = {}
    exposures = Counter()
    changes = Counter()
    for tag,t in tracks.items():
        p,fs = native(tag,t,folders)
        q,gap = fix(p,fs,verified[tag])
        arr = q[np.floor(np.arange(len(t.z))*fs).astype(int)]
        u = revised[tag] = replace(t,z=arr,filled=np.nan_to_num(arr))
        for r in rows[tag]:
            if r['guy_coda_type']!='5R1' or role(r)!='outside' or not keep(tag,r):
                continue
            a,b = endpoints(r,fs)
            exposures['n'] += 1
            exposures['hit'] += int(gap[max(0,a-round(60*fs)):b+round(60*fs)+1].any())
            if primary.get((tag,start(r))) is not r:
                continue
            x = transition(t,*bounds(r),20)
            y = transition(u,*bounds(r),20)
            changes['grid'] += int(x!=y)
            for w,g in [(5,0),(20,0),(60,0),(20,10)]:
                x = raw_code(t,p,fs,r,w,g)
                y = raw_code(u,q,fs,r,w,g)
                changes[f'native_{w}_{g}'] += int(x!=y)
    before,n1,m1 = measures(rows,tracks)
    after,n2,m2 = measures(rows,revised)
    assert n1==[146,24,18,11] and m1.keys()==m2.keys()
    assert exposures['n']==248
    a = {k:v for k,v in before.items() if len(v[0])==2}
    b = {k:v for k,v in after.items() if len(v[0])==2}
    print('summary exposed of 248',exposures['hit'],'changed states of',len(m1),
          sum(m1[i]!=m2[i] for i in m1))
    print('summary changed transitions of 20',dict(changes))
    print('summary n own outside both',n1,n2,'same joint starts and order',a==b)
    for tag in tracks:
        old = {i for k,i in before if k==tag}
        new = {i for k,i in after if k==tag}
        print('tag',tag,len(old),len(new),'removed added',len(old-new),len(new-old))
    _,second = groups(rows,revised)
    print('summary removed and added dive starts',len(before.keys()-after.keys()),len(after.keys()-before.keys()))
    print('decision unaffected first decisions and joint windows',
          not any(changes.values()) and a==b and primary.keys()==second.keys())


if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
