"""WY-01 | python -IB outside_descent.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from hashlib import sha1,sha256
from math import floor
from pathlib import Path
from subprocess import check_output
import sys

import numpy as np
from scipy.io import loadmat

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MANIFEST = 'ba75fa00ff52f33f84a180628845c864930b138c'
DEPLOYMENTS = 'ae798904cb481f66eba65af4ebf4f6c482e9cdde'

# Order: shallow, down, up, level. Cell counts then occupied tag x 300 s bins.
REF = {
    ('own','5R1'):([2,240,0,5],[2,29,0,1]),
    ('own','1+1+3'):([555,91,117,58],[54,12,17,7]),
    ('own','rest'):([149,151,42,13],[36,35,15,3]),
    ('other','5R1'):([3,242,1,22],[2,25,1,7]),
    ('other','1+1+3'):([800,116,278,166],[71,15,22,11]),
    ('other','rest'):([434,250,95,103],[68,38,15,10])
}


def blob(repo,oid):
    b = check_output(['git','-C',str(repo),'cat-file','blob',oid])
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==oid
    return b.decode('utf-8-sig').splitlines()


def block(tag):
    key = tag[2:5]
    for combo in ['090+091','097+100','133+134']:
        if key in combo.split('+'):
            return combo
    return key


@dataclass
class Track:
    z: np.ndarray
    filled: np.ndarray
    start: int
    end: int
    day: str

    def ok(self,*indices):
        return min(indices)>=self.start and max(indices)<self.end and np.isfinite(self.z[list(indices)]).all()


def calendar(r):
    d,m,y = r['Date'].split('-')
    m = {'מרץ':'03','מאי':'05'}.get(m,m)
    value = date(int(y),int(m),int(d))
    assert value.strftime('%j')==r['Tag'][2:5]
    return value


def load(repo,table,*paths):
    if not __debug__:
        raise ValueError('enable assertions')
    assert sha256(table.read_bytes()).hexdigest()==PIN
    manifest = {name:pin for pin,name in (s.split() for s in blob(repo,MANIFEST) if s.strip())}
    ranges = {d['tag']:d for d in csv.DictReader(blob(repo,DEPLOYMENTS))}
    rows = defaultdict(list)
    with table.open(encoding='utf-8-sig',newline='') as src:
        for r in csv.DictReader(src):
            rows[r['Tag']].append(r)
    tracks = {}
    for tag,seq in sorted(rows.items()):
        day, = {calendar(r) for r in seq}
        key = 'sw'+day.strftime('%y')+'_'+tag[2:]
        d = ranges[key]
        name, = [k for k in manifest if k.startswith(key+'prh') and k.endswith('.mat')]
        path = next((folder/name for folder in paths if (folder/name).is_file()),None)
        if path is None:
            raise FileNotFoundError(name)
        assert sha256(path.read_bytes()).hexdigest()==manifest[name],name
        mat = loadmat(path,variable_names=['fs','p'])
        fs = float(np.ravel(mat['fs'])[0])
        p = np.ravel(mat['p'])
        seconds = np.arange(floor(len(p)/fs))
        z = p[np.floor(seconds*fs).astype(int)].astype(float)
        t0,t1 = int(d['on_whale_s']),min(int(d['off_whale_s']),len(z))
        assert 0<=t0<t1
        tracks[tag] = Track(z,np.nan_to_num(z),t0,t1,day.isoformat())
    print('check hashes, calendars and movement files',sum(map(len,rows.values())),len(tracks))
    return rows,tracks


def role(r):
    if r['Focal'] in ('0','0.0'):
        return 'outside'
    if r['Focal'] in ('1','1.0'):
        return 'own'
    return 'unknown'


def state(z,i):
    if z[i]<30:
        return 0
    rate = (z[i+10]-z[i-10])/20
    return 1 if rate>.5 else 2 if rate<-.5 else 3


def deep(z):
    above = np.flatnonzero(z>10)
    for segment in np.split(above,np.flatnonzero(np.diff(above)>1)+1):
        if len(segment) and segment[0]>10 and z[segment].max()>300:
            yield int(segment[0]),int(segment[-1])+1


def dives(rows,tracks,explicit):
    totals = np.zeros(9,dtype=int)
    for tag,track in tracks.items():
        calls = [(float(r['TsTo']),r['guy_coda_type'],role(r) if explicit else
                  ('own' if r['Focal']=='1.0' else 'outside')) for r in rows[tag]]
        for a,_ in deep(track.filled):
            views = [(k,who) for t,k,who in calls if a<=t<a+300]
            own = any(w=='own' for _,w in views)
            other = any(w=='outside' for _,w in views)
            x = ('5R1','own') in views
            y = ('5R1','outside') in views
            totals += [1,other,own,x,y,x and other,x and not other,x and y,own and not x and y]
    print('summary dives',('explicit' if explicit else 'original'),*totals)
    return list(totals)


def replay(rows,tracks):
    bins = defaultdict(lambda:defaultdict(set))
    votes = defaultdict(Counter)
    for tag,track in tracks.items():
        for r in rows[tag]:
            i = floor(float(r['TsTo']))
            if i<10 or i+10>=len(track.z):
                continue
            kind = r['guy_coda_type']
            key = ('own' if r['Focal']=='1.0' else 'other',kind if kind in ('5R1','1+1+3') else 'rest')
            st = state(track.filled,i)
            bins[key][st].add((tag,i//300))
            votes[key][st] += 1
    ok = set(votes)==set(REF)
    for k,target in REF.items():
        result = [votes[k][i] for i in range(4)],[len(bins[k][i]) for i in range(4)]
        print('check published',*k,*result,result==target)
        ok &= result==target
    ok &= dives(rows,tracks,False)==[146,34,38,24,18,21,3,11,6]
    assert ok,'reconcile published counts before credit audit'


def credits(rows,tracks):
    totals = Counter()
    print('audit 5R1, all vs on whale, order shallow down up level')
    for tag,t in tracks.items():
        counter = Counter()
        for r in rows[tag]:
            i = floor(float(r['TsTo']))
            if r['guy_coda_type']!='5R1' or i<10 or i+10>=len(t.z):
                continue
            st = state(t.filled,i)
            for field in ['all']+(['covered'] if t.ok(i-10,i,i+10) else []):
                counter[role(r),field,st] += 1
        totals.update(counter)
        for who in ('outside','unknown','own'):
            counts = [counter[who,k,i] for k in ['all','covered'] for i in range(4)]
            if sum(counts):
                print('tag',t.day,tag,who,*counts)
    for who in ('outside','unknown','own'):
        for field in ('all','covered'):
            counts = [totals[who,field,i] for i in range(4)]
            print('summary',who,field,*counts,'total',sum(counts))
    dives(rows,tracks,True)


if __name__=='__main__':
    rows,tracks = load(*map(Path,sys.argv[1:]))
    replay(rows,tracks)
    credits(rows,tracks)
