"""ED-01 | python -IB duration_clock.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha1,sha256
from itertools import product
from math import expm1,floor,isfinite,log
from pathlib import Path
from statistics import mean
from subprocess import check_output
import sys

import numpy as np
from scipy.io import loadmat

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MANIFEST = 'ba75fa00ff52f33f84a180628845c864930b138c'
DEPLOYMENTS = 'ae798904cb481f66eba65af4ebf4f6c482e9cdde'
REF = [[(143,180,28),(5,9,47),(13,19,67),(5,35,44),(18,10,114)],
       [(91,70,13),(10,71,21),(28,253,16),(38,52,19),(30,55,54)]]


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
class Sensor:
    t: np.ndarray
    z: np.ndarray

    def at(self,*points):
        if min(points)<self.t[0] or max(points)>self.t[-1]:
            return None
        p = np.interp(points,self.t,self.z)
        return p if np.all(np.isfinite(p)) else None


def load(repo,table,*paths):
    if not __debug__:
        raise ValueError('enable assertions')
    assert sha256(table.read_bytes()).hexdigest()==PIN
    manifest = {name:pin for pin,name in (s.split() for s in blob(repo,MANIFEST) if s.strip())}
    ranges = {'sw'+d['tag'][5:]:d for d in csv.DictReader(blob(repo,DEPLOYMENTS))}
    rows = defaultdict(list)
    with table.open(encoding='utf-8-sig',newline='') as src:
        for r in csv.DictReader(src):
            if r['Tag']!='sw133b':
                rows[r['Tag']].append(r)
    sensors = {}
    freq = Counter()
    for tag in rows:
        d = ranges[tag]
        name, = [k for k in manifest if k.startswith(d['tag']+'prh') and k.endswith('.mat')]
        path = next((folder/name for folder in paths if (folder/name).is_file()),None)
        if path is None:
            raise FileNotFoundError(name)
        assert sha256(path.read_bytes()).hexdigest()==manifest[name],name
        mat = loadmat(path,variable_names=['fs','p'])
        fs = float(np.ravel(mat['fs'])[0])
        p = np.ravel(mat['p'])
        freq[fs] += 1
        start,end = int(d['on_whale_s']),int(d['off_whale_s'])
        seconds = np.arange(start,min(end,floor(len(p)/fs)))
        assert len(seconds)>0 and fs>0 and start>=0
        depth = p[np.floor(seconds*fs).astype(int)]
        sensors[tag] = Sensor(seconds,depth)
    print('check hashes, on-whale seconds, sample rates',len(sensors),dict(sorted(freq.items())))
    return rows,sensors


def valid(r):
    if r['decision_tree_coda_type']!='1+1+3' or r['Focal'] not in ('0','0.0') or int(r['nClicks'])!=5:
        return False
    gaps = [Decimal(r[f'ICI{i}'] or '0') for i in range(1,5)]
    duration = Decimal(r['Duration'])
    return all(g.is_finite() and g>0 for g in gaps) and duration.is_finite() and duration>0 and abs(sum(gaps)-duration)<=Decimal('.002')


def audit(rows,sensors):
    groups = [defaultdict(dict),defaultdict(dict)]
    counts = Counter()
    for tag,seq in rows.items():
        buckets = [[defaultdict(list),defaultdict(list)] for _ in range(2)]
        for r in seq:
            if r['decision_tree_coda_type']!='1+1+3':
                continue
            counts['kind'] += 1
            if r['Focal'] in ('0','0.0'):
                counts['outside'] += 1
                counts['time_agree'] += int(valid(r))
            t,duration = float(r['TsTo']),float(r['Duration'])
            z = sensors[tag].at(t-15,t,t+15)
            if z is None or duration<=0:
                continue
            speed = (z[-1]-z[0])/30
            if z[1]>=10 and abs(speed)>.4:
                buckets[0][int(speed<0)][int(t//300)].append(log(duration))
            if abs(speed)<.2 and (z[1]<4 or 8<=z[1]<=25):
                buckets[1][int(z[1]>=8)][int(t//300)].append(log(duration))
        for i,b in enumerate(buckets):
            groups[i][block(tag)][tag] = b
    print('check kind, explicit nonwearer, duration agrees',counts['kind'],counts['outside'],counts['time_agree'])
    for i,arm in enumerate(groups):
        measured = []
        effects = []
        for candidates in arm.values():
            def sizes(pair):
                return tuple(sum(map(len,side.values())) for side in pair)
            pair = max(candidates.values(),key=lambda p:(min(sizes(p)),sum(sizes(p))))
            if min(sizes(pair))<5:
                continue
            a,b = (mean(mean(v) for v in side.values()) for side in pair)
            effects.append(b-a)
            measured.append((*sizes(pair),round(100*expm1(b-a))))
        pct = round(100*expm1(mean(effects)))
        wins = sum(mean(v*s for v,s in zip(effects,signs)) >= mean(effects)-1e-12
                   for signs in product([-1,1],repeat=len(effects)))
        print('summary',i,measured,'mean increase %',pct,'signs',wins,'of',2**len(effects))
        assert sorted(measured)==sorted(REF[i]) and pct==[57,24][i] and min(effects)>0 and wins==1
    print('decision source and convention reproduced')


if __name__=='__main__':
    audit(*load(*map(Path,sys.argv[1:])))
