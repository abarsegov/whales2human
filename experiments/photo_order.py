"""PF-10. Same arguments as photo_depth.py."""
from photo_metadata import series,check,sec
from photo_coverage import inputs,shallow,WEAR
from collections import Counter, defaultdict
from itertools import combinations
from openpyxl import load_workbook
from pathlib import Path
from hashlib import sha256
import csv,sys
import numpy as np

def workbook(book):
    assert sha256(book.read_bytes()).hexdigest()=='10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f'
    x = load_workbook(book,read_only=True,data_only=True)
    rows = x.worksheets[0].values
    keys = list(next(rows))
    males = set()
    classes = defaultdict(Counter)
    photos = defaultdict(list)
    for row in rows:
        r = dict(zip(keys,row))
        if not r['IDN']: continue
        i = str(r['IDN'])
        if i=='0': continue
        day = r['DateTime'].date().isoformat()
        cls = str(r['Class'] or '').upper()
        if cls=='M': males.add(i)
        classes[day,i][cls[:1]] += 1
        if str(r['Part']).upper().startswith('F'):
            c = str(r['Cluster']) if r['Cluster'] is not None else ''
            if c.replace('.','',1).isdigit(): c = str(int(float(c)))
            photos[day,i].append((sec(r['DateTime']),c))
    x.close()
    events = {}
    for (d,i),v in photos.items():
        previous = -999
        for t,c in sorted(v,key=lambda a:a[0]):
            if t-previous>=120:
                key = (d,i,t)
                events[key] = [c,[]]
            events[key][1].append(t)
            previous = t
    excluded = {(d,i) for (d,i),v in classes.items() if i in males or v['C']>v['A']}
    return events,excluded

def score(events,excluded,remove):
    clusters = defaultdict(dict)
    for key in sorted(events):
        d,i,t = key
        c = events[key][0]
        if c and key not in remove and (d,i) not in excluded:
            clusters[d,c].setdefault(i,key)
    joint = defaultdict(list)
    for group in clusters.values():
        for a,b in combinations(sorted(group),2):
            x,y = group[a],group[b]
            if 3<=abs(x[2]-y[2])<=300:
                joint[a,b].append((x,y))
    scored = {}
    for pair,items in joint.items():
        if len({x[0] for x,y in items})<2: continue
        for x,y in items:
            margin = sum(1 if a[2]<b[2] else -1 for a,b in items if a[0]!=x[0])
            scored[x,y] = .5 if margin==0 else float((margin>0)==(x[2]<y[2]))
    result = (len(scored),len({(x[1],y[1]) for x,y in scored}),len({x[0] for x,y in scored}),
              round(100*sum(scored.values())/len(scored),1))
    return result,scored,[item for items in joint.values() for item in items]

if __name__=='__main__':
    file,book,table,bounds,*dirs = map(Path,sys.argv[1:])
    events,excluded = workbook(book)
    base,scored,joint = score(events,excluded,set())
    print('events and score',len(events),base)
    assert len(events)==4024 and base==(303,68,120,63.7)
    tags = inputs(table,bounds,dirs)
    tracks = series(tags,dirs)
    assert sha256(file.read_bytes()).hexdigest()=='0b0c6ab2e719f3957e5e0a24b25b65e72a3348939e396ac2d912b62111963585'
    with file.open() as f: faults = list(csv.DictReader(f))
    missing,conflict = set(),set()
    for d,ids in WEAR.items():
        for k,i in zip(sorted(q for q,v in tags.items() if v[0]==d),ids):
            anchors = []
            cases = []
            for key in events:
                if key[:2]!=(d,str(i)): continue
                t = key[2]
                if shallow(k,tags[k],t,13)<0: continue
                hit,dep = check(tracks[k],k,t)
                if hit: anchors.append(t)
                else:
                    missing.add(key)
                    if dep is not None and dep>100:
                        conflict.add(key)
                        cases.append(key)
            for key in cases:
                assert k in ('078b','085a')
                z,_,origin,lo,hi = tracks[k]
                frames = events[key][1]
                print('conflict',k,'frames',len(frames),'duration',max(frames)-min(frames),
                      'anchors before/after',sum(t<key[2] for t in anchors),sum(t>key[2] for t in anchors))
                bad = np.zeros(len(z),dtype=bool)
                for r in faults:
                    if r['tag'][5:]==k:
                        bad[round(float(r['start_s'])*10):round(float(r['end_s'])*10)+1] = True
                clean = z.copy()
                clean[bad] = np.interp(np.flatnonzero(bad),np.flatnonzero(~bad),z[~bad])
                for pad in (60,75):
                    start,end = min(frames)-origin-pad,max(frames)-origin+pad
                    assert lo<=start and end<=hi
                    sl = slice(int(np.ceil(10*start)),int(np.floor(10*end))+1)
                    assert np.isfinite(z[sl]).all()
                    print('pad',pad,'raw and fixed >100',bool(min(z[sl])>100),bool(min(clean[sl])>100),
                          'faults',int(bad[sl].sum()))
    assert (len(conflict),len(missing))==(2,11)
    for remove in (conflict,missing):
        affected = lambda items: sum(a in remove or b in remove for a,b in items)
        print('exclude',len(remove),'touch joint, scored, scored Knife',affected(joint),affected(scored),
              affected([(a,b) for a,b in scored if '5562' in (a[1],b[1])]))
        res,after,_ = score(events,excluded,remove)
        print('updated',res,'scored link difference',len(set(scored)^set(after)),
              'changed credit',sum(scored[x]!=after[x] for x in scored.keys()&after.keys()))
