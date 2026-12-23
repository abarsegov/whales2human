"""PF-06. Arguments as in photo_coverage.py."""
from photo_coverage import inputs,shallow,WEAR,pack,read
from pathlib import Path
from scipy.io import loadmat
import sys
import numpy as np

def possible(k,tag,t,tolerance):
    if not tolerance: return shallow(k,tag,t,13)
    d,origin,lo,hi,cum = tag
    spans = [(lo,hi,0)]
    if k in ('091a','078c'):
        cut,gap = (6432,11.23) if k=='091a' else (16346,13)
        spans = [(lo,cut,0),(cut,hi,gap)]
    best = -1
    for start,end,gap in spans:
        center = (t-origin-gap)*10
        l = max(round(start*10)+3000,int(np.ceil(center-10*tolerance-1.00001)))
        r = min(round(end*10),int(np.floor(center+10*tolerance+1.00001)))
        if r>=l:
            best = max(best,int((cum[l:r+1]-cum[l-3000:r-2999]).max()))
    return best

def score(events,tags,tolerance,width=300):
    totals = np.zeros(5,dtype=int)
    for d in WEAR:
        v = [(t,s,max(possible(k,tag,t,tolerance) for k,tag in tags.items() if tag[0]==d))
             for t,i,s in events[d] if i not in WEAR[d]]
        main = [t for t,s,n in v if n>=2700]
        totals += [len(main),pack(main,width),pack([t for t,s,n in v if n>=1500],width),
                   pack([t for t,s,n in v if s and n>=2700],width),pack([t for t,s,n in v if n>=0],width)]
    return totals

if __name__=='__main__':
    book,table,bounds,*dirs = map(Path,sys.argv[1:])
    events = read(book)
    tags = inputs(table,bounds,dirs)
    assert list(score(events,tags,0))==[45,28,34,2,69]
    more = read(book,True)
    assert all([(t,i) for t,i,s in events[d]]==[(t,i) for t,i,s in more[d]] for d in WEAR)
    print('depth tolerance spacing candidates90 pack90 pack50 witnessed90 attached')
    print('including unknown parts at baseline',*score(more,tags,0))
    for depth in [10,20,30]:
        if depth>10:
            for k,(d,origin,lo,hi,_) in tags.items():
                name = 'sw'+d[2:4]+'_'+k+'prh10.mat'
                f = next(p/name for p in dirs if (p/name).exists())
                z = loadmat(f,variable_names=['p'])['p'].ravel()
                tags[k] = d,origin,lo,hi,np.r_[0,(np.isfinite(z)&(z<depth)).cumsum()]
        for tol,width in [(0,300),(15,300),(60,300),(61,298),(300,300)]:
            print(depth,tol,width,*score(events,tags,tol,width))
