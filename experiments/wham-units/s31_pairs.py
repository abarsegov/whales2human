"""S31. Calibrate on null comparisons only, then lock blind proposals before scoring."""
import csv
import json
import sys
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s31_select import ARMS,VIEWS,TRACKS,LOCK,sha,code
REFS=('Minus','Plus','Noise')
EDITS=(('Null','Minus','Plus'),('Cross','Plus','Minus'),('Within','Low','High'))
STEP=1536*16000
CAL=ROOT/'s31-thresholds.csv'
CAL_LOCK=ROOT/'s31-cal.json'
PROP=ROOT/'s31-proposals.csv'
PROP_LOCK=ROOT/'s31-proposed.json'


def save(path,rows):
    with path.open('x',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read(path):
    with path.open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


def register(source,target):
    assert np.all(np.diff(source)==STEP) and np.all(np.diff(target)==STEP)
    # Round exact tick offsets to the nearest position, ties down.
    q=(2*(source-target[0])+STEP-1)//(2*STEP)
    q=np.clip(q,0,len(target)-1)
    q[2*abs(source-target[q])>STEP]=-1
    valid=q>=0
    assert np.all(2*abs(source[valid]-target[q[valid]])<=STEP)
    return q


def propose(peaks,mapping,x,y):
    p=np.flatnonzero(peaks)
    ref=p[mapping[p]>=0]
    q=mapping[ref]
    if not len(ref):
        return len(p),-1,-1,0.
    d=y[q]-x[ref]
    j=np.argmax(abs(d))
    return len(p)-len(ref),int(ref[j]),int(q[j]),float(d[j])


def toy():
    x=STEP*np.arange(4)
    assert np.array_equal(register(x,x+STEP//2),[0,0,1,2])
    assert np.array_equal(register(x,x-STEP//2),[0,1,2,3])
    assert np.array_equal(register(x,x+STEP//2+1),[-1,0,1,2])
    m=register(x,x)
    assert propose([1,1,1,1],m,x,x+np.array([1.,-2.,2.,1.]))==(0,1,1,-2.)
    assert propose([0,0,0,0],m,x,x)==(0,-1,-1,0.)
    assert propose([1,0,0,0],np.full(4,-1),x,x)==(1,-1,-1,0.)
    assert propose([0,1,0,0],m,x,x)==(0,1,1,0.)


def main(mode):
    start=time.process_time()
    toy()
    if mode=='toy':
        print('Clock ties, missing edges, empty masks, tied and zero proposals passed')
        return
    locked=json.loads(LOCK.read_text())
    assert sha(TRACKS)==locked['predictions'] and code('s31_select.py')==locked['script']
    with np.load(TRACKS,allow_pickle=False) as z:
        ticks=z['ticks']
        mapping=[register(ticks[0],t) for t in ticks]
        keys=list(zip(z['draw'],z['case'],z['view']))
        assert len(keys)==len(set(keys))==720 and tuple(z['arms'])==ARMS
        ix={key:n for n,key in enumerate(keys)}
        values=z['pred'][:,:,:,1]
        masks=z['keep']
    def run(i,a,v,c,other):
        r=ix[i,c,'A']
        q=ix[i,other,VIEWS[v]]
        return propose(masks[r,a],mapping[v],values[r,a],values[q,a])
    if mode=='calibrate':
        rows=[]
        for a,arm in enumerate(ARMS):
            for v,view in enumerate(VIEWS):
                nulls=[abs(run(i,a,v,c,c)[3]) for i in range(20) for c in REFS]
                rows.append(dict(arm=arm,view=view,threshold=max(1e-10,max(nulls))))
        save(CAL,rows)
        with CAL_LOCK.open('x') as f:
            json.dump(dict(lock=sha(LOCK),code=code('s31_pairs.py'),thresholds=sha(CAL),
                           cpu=time.process_time()-start),f,indent=2)
        print('Sealed 16 thresholds',sha(CAL_LOCK))
        return
    assert mode=='propose'
    cal=json.loads(CAL_LOCK.read_text())
    assert cal['lock']==sha(LOCK) and cal['code']==code('s31_pairs.py') and cal['thresholds']==sha(CAL)
    thresholds={(r['arm'],r['view']):float(r['threshold']) for r in read(CAL)}
    rows=[]
    for i,a,v in np.ndindex(24,4,4):
        arm,view=ARMS[a],VIEWS[v]
        for k,c in enumerate(REFS):
            for spec in (EDITS if k<2 else EDITS[:1]):
                other=spec[k+1] if k<2 else c
                n,b,j,d=run(i+20,a,v,c,other)
                rows.append(dict(draw=i+20,arm=arm,view=view,ref=c,edit=spec[0],omitted=n,
                                 winner=b,query=j,delta=d,call=int(abs(d)>thresholds[arm,view])))
    assert len(rows)==2688
    save(PROP,rows)
    with PROP_LOCK.open('x') as f:
        json.dump(dict(cal=sha(CAL_LOCK),proposals=sha(PROP),cpu=time.process_time()-start),f,indent=2)
    print('Sealed 2688 test proposals',sha(PROP_LOCK))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert len(sys.argv)==2
    main(sys.argv[1])
