"""TH-01. Inventory 60 s local trios from two published S09 extractions."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import dist, isfinite
from pathlib import Path
from statistics import median
import sys

PINS = {
    'voices': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'delays': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'decisive-A': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'decisive-B': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
    'sw_clicks_2023a': '31a40d56b32a11ebc5ddd476d45c10b73e4ae3c680e6e603ec7c4f770f1a5189',
    'sw_clicks_2023b': '4bb052023f6b64ec977fb8b0777435b62c541fde84ab25afa52dbb1a3b8d1d93',
    'sw_clicks_2023c': '9a1e52806febf5c70108b9288beb9cb9df9509664abb495e1dc3bff181ec2800',
    'sw_clicks_2024': '42aa383c59bb7dc1d8413824da18145d08c9ee5bf7e52dc33800495c1268ed93',
}
META = '879cc401790d76c47a7cfdd9c44172e82969e7df02908cc223f2703042ef01b3'


def table(root, name):
    p = root/(name+'.csv.gz')
    assert sha256(p.read_bytes()).hexdigest() == PINS[name]
    with gzip.open(p, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def hundredths(s):
    v = Decimal(s)*100
    assert v == int(v)
    return int(v)


@dataclass
class Train:
    key: tuple
    times: list
    position: object

    def __post_init__(self):
        assert all(0<=v<60000 for v in self.times) and self.times==sorted(self.times)
        self.early = sum(t<30000 for t in self.times)
        self.blocks = {i for i in range(3) if sum(t//10000==i for t in self.times)>=2}
        self.late = len(self.times)-self.early>=2


def bottom(root):
    def code(row):
        return row['site'],int(row['time']),row['way']
    anchor = {}
    for site in 'AB':
        for r in table(root,'decisive-'+site):
            assert r['site']==site
            if r['hydrophone'] == site+'1':
                k = code(r)
                assert k not in anchor
                t = [hundredths(s) for s in r['clicks'].split()]
                assert all(a<b for a,b in zip(t,t[1:]))
                anchor[k] = t
    seen = set()
    for r,s in zip(table(root,'voices'),table(root,'delays'),strict=True):
        k = site,second,way = code(r)
        assert k==code(s) and k not in seen
        seen.add(k)
        if k not in anchor:
            continue
        t = anchor[k]
        assert len(t) == int(r['clicks'])
        if not (t[0]>=0 and t[-1]<6000000 and float(r['share'])<.30
                and float(r['quality'])>=2 and isfinite(float(r['voice']))
                and float(r['voice'])>5.75):
            continue
        day = date(1970,1,1)+timedelta(days=(second+14400)//86400-1)
        delays = {j:hundredths(s[j]) for j in ('A1','A2','A3','C','B1','B2','B3') if s[j]}
        yield Train((day.isoformat(),site,second,way),[v//100 for v in t],delays)
    assert set(anchor)<=seen


def buoy(root):
    path = root/'dates_meta.json'
    assert sha256(path.read_bytes()).hexdigest()==META
    meta = json.loads(path.read_text())
    assert len(meta)==19 and '2023-12-15' not in meta
    buf = defaultdict(list)
    for shard in ('2023a','2023b','2023c','2024'):
        for r in table(root,'sw_clicks_'+shard):
            d = r['date']
            i = int(r['c'])
            assert d in meta and 0<=i<24000000
            tau = tuple(float(r['tau_'+str(z)]) for z in (1,2,3))
            assert all(map(isfinite,tau))
            buf[d,str(meta[d]['ref_buoy']),i//6000000,r['whale']].append((i%6000000//100,tau))
    for k,v in sorted(buf.items()):
        early = [p for t,p in v if t<30000]
        center = tuple(map(median,zip(*early))) if early else None
        yield Train(k,sorted(t for t,_ in v),center)


def separated(a,b,panel,strict):
    if panel=='buoy':
        return dist(a.position,b.position)>=(.080 if strict else .040)
    sensors = a.position.keys() & b.position.keys()
    if strict:
        sensors.discard(a.key[1]+'1')
    dif = sorted(a.position[s]-b.position[s] for s in sensors)
    return len(dif)>=4 and all(v-u>150 for u,v in zip(dif,dif[2:]))


def panels(root):
    for panel,trains in [('bottom',bottom(root/'who-clicks')),('buoy',buoy(root/'s09-wideband-rows'))]:
        groups = defaultdict(list)
        count = 0
        for t in trains:
            count+=1
            if t.early>=8 and len(t.blocks)>=2:
                groups[t.key[:3]].append(t)
        sets = {'before':[], 'main':[], 'strict':[]}
        for k in sorted(groups):
            for trio in combinations(sorted(groups[k],key=lambda t:t.key),3):
                if len(set.intersection(*(t.blocks for t in trio)))<2:
                    continue
                sets['before'].append(trio)
                for label in ('main','strict'):
                    if all(separated(a,b,panel,label=='strict') for a,b in combinations(trio,2)):
                        sets[label].append(trio)
        yield panel,count,sets


def inventory(trios):
    days = {x.key[0] for trio in trios for x in trio}
    slots = {x.key[:3] for trio in trios for x in trio}
    late = [x for trio in trios for x in trio if x.late]
    return (len(trios),len(slots),len(days),len(trios)*3,len(late),
            len({x.key[:3] for x in late}),len({x.key[0] for x in late}))


if __name__=='__main__':
    for panel,n,sets in panels(Path(sys.argv[1])):
        print(panel,'local minute-tracks',n)
        print('screen triples minutes dates choices late-choices late-minutes late-dates')
        for s,g in sets.items():
            print(s,*inventory(g))
        print('main by date')
        for d in sorted({t[0].key[0] for t in sets['main']}):
            print(d,*inventory([t for t in sets['main'] if t[0].key[0]==d]))
