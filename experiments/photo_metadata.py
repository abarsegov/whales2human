"""PF-09. Same arguments as photo_coverage.py."""
from photo_coverage import inputs,shallow,read,WEAR
from scipy.io import loadmat
from openpyxl import load_workbook
from collections import Counter,defaultdict
from datetime import datetime,time
from pathlib import Path
import sys
import numpy as np

def sec(t):
    if isinstance(t,(time,datetime)): return t.hour*3600+t.minute*60+t.second
    if isinstance(t,(float,int)): return round(t%1*86400)
    return None

def metadata(book):
    x = load_workbook(book,read_only=True,data_only=True)
    rows = x.worksheets[0].values
    keys = list(next(rows))
    out = defaultdict(list)
    for v in rows:
        r = dict(zip(keys,v))
        dt = r['DateTime']
        if not isinstance(dt,datetime) or dt.date().isoformat() not in WEAR: continue
        if not r['IDN'] or not str(r['Part']).upper().startswith('F'): continue
        d = dt.date().isoformat()
        i = int(float(r['IDN']))
        hms = [r[key] for key in ['Hour','Min','Sec']]
        h = sum(float(y)*w for w,y in zip([3600,60,1],hms)) if all(isinstance(y,(int,float)) for y in hms) else None
        out[d,i,sec(dt)].append((r['Part'],r['Organization'],sec(r['TrueTime']),h))
    x.close()
    return out

def series(tags,dirs):
    tracks = {}
    for k,(d,origin,lo,hi,_) in tags.items():
        name = 'sw'+d[2:4]+'_'+k+'prh10.mat'
        z = loadmat(next(p/name for p in dirs if (p/name).exists()),variable_names=['p'])['p'].ravel()
        low,high = np.flatnonzero(z<10),np.flatnonzero(z>100)
        idx = np.unique(low.searchsorted(high)-1)
        starts = low[idx[idx>=0]]/10
        tracks[k] = z,starts,origin,lo,hi
    return tracks

def check(track,k,t,step=13,radius=60):
    z,starts,origin,lo,hi = track
    cut,gap = {'091a':(6432,11.23),'078c':(16346,step)}.get(k,(1e8,0))
    u = t-origin
    matched = bool(np.any(abs(starts+(starts>cut)*gap-u)<=10))
    if u+radius>cut and u-radius<cut+gap: return matched,None
    if u>cut: u -= gap
    if u-radius<lo or u+radius>hi: return matched,None
    samples = z[int(np.ceil(10*(u-radius)-1e-6)):int(np.floor(10*(u+radius)+1e-6))+1]
    if len(samples)<radius*20 or not np.isfinite(samples).all(): return matched,None
    return matched,float(samples.min())

if __name__=='__main__':
    book,table,bounds,*dirs = map(Path,sys.argv[1:])
    events,meta = read(book),metadata(book)
    tags = inputs(table,bounds,dirs)
    tracks = series(tags,dirs)
    records = []
    for d,ids in WEAR.items():
        for k,i in zip(sorted(q for q,tag in tags.items() if tag[0]==d),ids):
            for t,ident,seen in events[d]:
                if ident!=i or shallow(k,tags[k],t,13)<0: continue
                labels = meta[d,i,t]
                part,org,alt,hms = labels[0]
                hit,depth = check(tracks[k],k,t)
                records.append((k,t,hit,depth,part,org,alt,hms,len(labels)))
    assert len(records)==51 and sum(r[2] for r in records)==40
    for hit in [False,True]:
        group = [r for r in records if r[2]==hit]
        print('matched',hit,'F',sum(r[4]=='F' for r in group),'organizations',len({r[5] for r in group}),
              'ties',sum(r[8]>1 for r in group))
        for col in [6,7]:
            print('time column',col,'differences',Counter(None if r[col] is None else round(r[col]-r[1]) for r in group).most_common(5))
        for k in sorted({r[0] for r in group}):
            dep = [r[3] for r in group if r[0]==k and r[3] is not None]
            print(k,'complete, min >10,50,100',len(dep),*[sum(v>x for v in dep) for x in (10,50,100)])
        for shift in [0,-3600,3600,'alternate','hms']:
            test = []
            for k,t,_,_,_,_,alt,hms,_ in group:
                target = alt if shift=='alternate' else hms if shift=='hms' else t+shift
                if target is not None: test.append(check(tracks[k],k,target))
            print(shift,'matches, complete, >50',sum(v for v,w in test),sum(w is not None for v,w in test),
                  sum(w is not None and w>50 for v,w in test))
    march = [r[:3] for r in records if r[0].startswith('078')]
    for step in [9,13,17]:
        keep = []
        for shift in range(-3600,3601):
            ok = 0
            for k,t,hit in sorted(march,key=lambda r:not r[2]):
                same,depth = check(tracks[k],k,t+shift,step,15)
                if (hit and not same) or depth is None: break
                ok += depth<=10
            else: keep.append((shift,ok))
        print('March',step,'events',len(march),'anchors',sum(r[2] for r in march),'allowed shifts',len(keep),
              'best near surface',max((n for x,n in keep),default=None))
