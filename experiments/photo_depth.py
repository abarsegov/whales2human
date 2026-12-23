"""PF-08. Arguments faults.csv followed by PF-05 arguments."""
from photo_coverage import inputs,shallow,read,WEAR
from scipy.io import loadmat
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import csv,sys
import numpy as np

def summary(z,j):
    med = np.nanmedian(z[j-20:j+21])
    def runs(depth,stop):
        # Find the beginning of each continuous excursion, including
        # an excursion already in progress before the allowed range.
        v = z[j-600:j+3300]
        hit = (v>=depth)&np.isfinite(v)
        change = np.diff(np.r_[False,hit,False].astype(int))
        a,b = np.flatnonzero(change==1),np.flatnonzero(change==-1)
        for x,y in zip(a,b):
            if y-x>=100 and 500<=x<=600+stop*10:
                if depth>10 or np.any(v[x-300:x]<10):
                    return True
        return False
    return [int(med>=10),int(runs(10,60)),int(runs(10,120)),int(runs(20,300)),int(runs(100,300))]

def audit(events,tags,dirs,faults,repair):
    rows = []
    for d,whales in WEAR.items():
        names = sorted(k for k,v in tags.items() if v[0]==d)
        for k,ident in zip(names,whales):
            tag = tags[k]
            _,origin,lo,hi,_ = tag
            name = 'sw'+d[2:4]+'_'+k
            f = next(p/(name+'prh10.mat') for p in dirs if (p/(name+'prh10.mat')).exists())
            z = loadmat(f,variable_names=['p'])['p'].ravel().astype(float)
            if repair and name in faults:
                bad = np.zeros(len(z),dtype=bool)
                for a,b in faults[name]: bad[a:b+1] = True
                z[bad] = np.interp(np.flatnonzero(bad),np.flatnonzero(~bad),z[~bad])
            low,high = np.flatnonzero(z<10),np.flatnonzero(z>100)
            idx = np.unique(low.searchsorted(high)-1)
            starts = low[idx[idx>=0]]/10
            cut,gap = {'091a':(6432,11.23),'078c':(16346,13)}.get(k,(1e8,0))
            starts += (starts>cut)*gap
            for t,i,s in events[d]:
                if i!=ident or shallow(k,tag,t,13)<0: continue
                u = t-origin
                match = min(abs(starts-u),default=float('inf'))<=10
                complete = u+330<=cut or u-60>=cut+gap
                if u>cut: u -= gap
                complete = complete and u-60>=lo and u+330<=hi
                j = int(np.ceil(u*10-1e-7))
                vals = summary(z,j)+[summary(z,j+x)[1] for x in (-150,150)] if complete else []
                rows.append((d,match,vals))
    print('repair',repair,'eligible',len(rows),'matches',sum(r[1] for r in rows))
    if not repair: assert (len(rows),sum(r[1] for r in rows))==(51,40)
    for match in [False,True]:
        group = [(d,x) for d,m,x in rows if m==match and x]
        days = Counter(d for d,x in group)
        print('matched',match,'complete',len(group),'dates',len(days),'median10 start60 start120 deep20 deep100 early late',
              *map(sum,zip(*(x for d,x in group))))
        if not match:
            for day,n in sorted(days.items()):
                print(day,n,*map(sum,zip(*(x for d,x in group if d==day))))
                if n==max(days.values()):
                    print('drop largest',day,sum(x[1] for d,x in group if d!=day),'of',len(group)-n)

if __name__=='__main__':
    file,book,table,bounds,*dirs = map(Path,sys.argv[1:])
    assert sha256(file.read_bytes()).hexdigest()=='0b0c6ab2e719f3957e5e0a24b25b65e72a3348939e396ac2d912b62111963585'
    faults = defaultdict(list)
    with file.open() as f:
        for r in csv.DictReader(f):
            faults[r['tag']].append([round(float(r[k])*10) for k in ('start_s','end_s')])
    events = read(book)
    tags = inputs(table,bounds,dirs)
    for repair in (False,True):
        audit(events,tags,dirs,faults,repair)
