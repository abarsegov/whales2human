"""PF-05. Arguments workbook S19A.csv deployments.csv MAT_directory [...]"""
from photo_windows import read,pack,WEAR
from scipy.io import loadmat
import numpy as np
from pathlib import Path
import sys,csv
from hashlib import sha256
from datetime import datetime

# Signed median differences from clocks.txt. Special cases set below.
DIFF = {'106a':-3,'106b':-2,'114a':-6,'114b':-8,'119a':4,'119b':6,
        '061b':40,'078a':None,'078b':251.5,'078c':195,'085a':196.5,
        '090a':162,'090b':-3437,'091a':None,'091b':None,'097a':-3436,
        '100a':-3434,'100b':-3435}
def inputs(table,bounds,dirs):
    assert sha256(table.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    assert sha256(bounds.read_bytes()).hexdigest()=='a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'
    on = {}
    with table.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            k = row['Tag'][2:]
            if k in DIFF and row['TagOnTime'].count(':')==2:
                on[k] = sum(int(float(x))*u for x,u in zip(row['TagOnTime'].split(':'),(3600,60,1)))
    origin = {k:on[k]-v for k,v in DIFF.items() if v is not None}
    origin['078a'] = origin['078c']-2466.84
    origin['091a'] = on['091a']+3600-162
    origin['091b'] = origin['091a']+2011.47
    with bounds.open(encoding='utf-8-sig') as f:
        span = {r['tag']:(float(r['on_whale_s']),float(r['off_whale_s'])) for r in csv.DictReader(f)
                if r['tag'][5:] in DIFF}
    tags = {}
    for k in DIFF:
        year = 2014 if k[:3] in ('106','114','119') else 2015
        d = datetime.strptime(str(year)+k[:3],'%Y%j').date().isoformat()
        name = 'sw'+str(year)[2:]+'_'+k
        file = next(p/(name+'prh10.mat') for p in dirs if (p/(name+'prh10.mat')).exists())
        mat = loadmat(file,variable_names=['p','fs'])
        p = mat['p'].ravel()
        fs = float(mat['fs'].item())
        assert fs==10
        lo,hi = span[name]
        valid = np.isfinite(p)&(p<10)
        tags[k] = d,origin[k],lo,min(hi,len(p)/fs),np.r_[0,valid.cumsum()]
        print(name,sha256(file.read_bytes()).hexdigest())
    return tags

def shallow(k,tag,t,step):
    d,origin,lo,hi,cum = tag
    stop = t-origin
    if k in ('091a','078c'):
        cut,gap = (6432,11.23) if k=='091a' else (16346,step)
        if stop-300>=cut+gap: stop -= gap
        elif stop>cut: return -1
    if stop-300<lo or stop>hi: return -1
    right = int(np.ceil(round(stop*10,5)))
    return int(cum[right]-cum[right-3000])

def screen(events,tags,shift=0,step=13,detail=False):
    rows = []
    for d in WEAR:
        wearer = [t for t,i,s in events[d] if i in WEAR[d]]
        candidates = [(t,s) for t,i,s in events[d] if i not in WEAR[d]]
        support = {k:[shallow(k,v,t+shift,step) for t,s in candidates] for k,v in tags.items() if v[0]==d}
        peak = [max(col) for col in zip(*support.values())]
        def subset(thresh,v=peak):
            return [t for (t,s),n in zip(candidates,v) if n>=thresh]
        primary = subset(2700)
        apart = [t for t in primary if all(abs(t-u)>300 for u in wearer)]
        seen = [t for (t,s),n in zip(candidates,peak) if s and n>=2700]
        result = [len(subset(0)),pack(subset(0)),len(primary),pack(primary),pack(apart),
                  pack(seen),pack(subset(1500)),pack(subset(3000)),
                  max(pack(subset(2700,v)) for v in support.values())]
        if detail: print(d,*result)
        rows.append(result)
    print('shift',shift,'gap',step,*map(sum,zip(*rows)))
    if detail: print('drop largest per column',*[sum(x)-max(x) for x in zip(*rows)])

if __name__=='__main__':
    book,table,bounds,*dirs = map(Path,sys.argv[1:])
    events = read(book)
    tags = inputs(table,bounds,dirs)
    print('attached packAttached surface90 pack90 packApart90 packSeen90 pack50 pack100 packBestSingle90')
    screen(events,tags,detail=True)
    for change in [-15,15]: screen(events,tags,shift=change)
    for gap in [9,17]: screen(events,tags,step=gap)
