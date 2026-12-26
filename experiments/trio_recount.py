import csv, gzip, itertools, math, statistics, sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

root = Path(sys.argv[1])

def rows(path):
    with gzip.open(path, 'rt', newline='') as f:
        yield from csv.DictReader(f)

def key(r):
    return r['site'], r['time'], r['way']

def indexed(path):
    result = defaultdict(list)
    for r in rows(path): result[key(r)].append(r)
    return result

def bottom():
    base = root / 'who-clicks'
    voices, delays = indexed(base/'voices.csv.gz'), indexed(base/'delays.csv.gz')
    groups = defaultdict(list)
    for site in ('A', 'B'):
        for r in rows(base/f'decisive-{site}.csv.gz'):
            if r['site'] != site or r['hydrophone'] != site+'1': continue
            k = key(r)
            if len(voices[k]) != 1 or len(delays[k]) != 1: continue
            v, d = voices[k][0], delays[k][0]
            try:
                voice, quality, share = float(v['voice']), float(v['quality']), float(v['share'])
                raw = [Decimal(x) for x in r['clicks'].split()]
                if not (math.isfinite(voice) and voice > 5.75 and quality >= 2 and share < .30): continue
                if len(raw) != int(v['clicks']) or not all(0 <= x < 60000 for x in raw): continue
                if any(a >= b for a,b in zip(raw,raw[1:])): continue
                marks = [int(x) for x in raw]
                ds = {h:int(Decimal(d[h])*100) for h in ('A1','A2','A3','C','B1','B2','B3') if d[h] and d[h].lower() != 'nan'}
            except (ValueError, ArithmeticError): continue
            night = (int(r['time'])+14400)//86400-1
            groups[(night,site,r['time'])].append((marks,ds,site+'1'))
    return groups

def buoy():
    groups = defaultdict(lambda: defaultdict(list))
    for path in sorted((root/'s09-wideband-rows').glob('sw_clicks_*.csv.gz')):
        for r in rows(path):
            c = int(r['c'])
            if not 0 <= c < 24000000: continue
            minute, sample = divmod(c, 6000000)
            groups[(r['date'], minute)][r['whale']].append((sample//100, tuple(float(r[f'tau_{i}']) for i in (1,2,3))))
    out = {}
    for k, tracks in groups.items():
        out[k] = []
        for track in tracks.values():
            track.sort(key=lambda x:x[0])
            early = [d for t,d in track if t < 30000]
            if not early: continue
            med = tuple(statistics.median(x[i] for x in early) for i in range(3))
            out[k].append(([t for t,d in track],med,None))
    return out

def separated(a,b,strict=False):
    common = a[1].keys() & b[1].keys()
    if strict: common = common - {a[2]}
    if len(common) < 4: return False
    diff = sorted(a[1][h]-b[1][h] for h in common)
    return all(diff[i+2]-diff[i] > 150 for i in range(len(diff)-2))

def buoy_sep(a,b,threshold):
    return math.dist(a[1],b[1]) >= threshold

def count(groups, kind):
    results = {s:[0,set(),set(),0] for s in ('before','primary','strict')}
    for k, tracks in groups.items():
        eligible=[]
        for t in tracks:
            early = [x for x in t[0] if x < 30000]
            blocks = {i for i in range(3) if sum(i*10000 <= x < (i+1)*10000 for x in early) >= 2}
            if len(early) >= 8 and len(blocks)>=2: eligible.append((t,blocks))
        for triple in itertools.combinations(eligible,3):
            if len(set.intersection(*(x[1] for x in triple))) < 2: continue
            ts=[x[0] for x in triple]
            pairs=list(itertools.combinations(ts,2))
            if kind=='bottom':
                primary=all(separated(a,b) for a,b in pairs)
                strict=all(separated(a,b,True) for a,b in pairs)
            else:
                primary=all(buoy_sep(a,b,.040) for a,b in pairs)
                strict=all(buoy_sep(a,b,.080) for a,b in pairs)
            late=sum(sum(x >= 30000 for x in t[0]) >= 2 for t in ts)
            for name,yes in (('before',True),('primary',primary),('strict',strict)):
                if yes:
                    z=results[name]; z[0]+=1; z[1].add(k); z[2].add(k[0]); z[3]+=late
    print(kind)
    for name,(n,mins,nights,late) in results.items():
        print(f'  {name}: triples={n} site-minutes={len(mins)} nights={len(nights)} directed-target-choices-with-late-gap={late} / {3*n}')

count(bottom(),'bottom')
count(buoy(),'buoy')
