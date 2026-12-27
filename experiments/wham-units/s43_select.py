"""S43. Freeze per-record estimates without locations, edits or pair comparisons."""
import json
import sys
import time
from pathlib import Path
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s43_acoustic as acoustic
from s28_select import select,clock as lateclock,sha

VIEWS=('A','B','E','F')
ARMS=('H-R','H-S','A-U','H-U')
TRACKS=ROOT/'s43-tracks.npz'
LOCK=ROOT/'s43-lock.json'


def code(name):
    return sha256((ROOT/name).read_text('utf8').encode()).hexdigest()


WINDOWS=('Early','Late','Full')


def spans(v):
    n=460-int(v>=2)
    return (slice(0,n-230),slice(n-230,n),slice(0,n))


def main():
    start=time.process_time()
    assert not (TRACKS.exists() or LOCK.exists())
    assert code('s28_select.py')=='3e95173c2811ad8f14ca0f654fadff5a982b348deb9fcad18ac032fcd76e0d50'
    seal=ROOT/'s43-seal.json'
    stamp=json.loads(seal.read_text())
    ref_path=ROOT/'s43-ref.json'
    raw_path=ROOT/'s43-raw.npz'
    assert sha(ref_path)==stamp['ref'] and sha(raw_path)==stamp['raw']
    meta=json.loads(ref_path.read_text())
    assert code('s43_collect.py')==meta['code'] and code('s43_source.py')==meta['source']
    assert sha(acoustic.PIN)==meta['calibration']
    _,aref,abias=acoustic.frozen()
    assert np.array_equal(aref,meta['ref'][2]) and np.array_equal(abias,meta['bias'])
    rows=stamp['entries']
    assert len(rows)==960
    seen={}
    for i,r in enumerate(rows):
        assert seen.setdefault(r['input'],i)==r['origin']
    assert max(e['energy'] for e in rows)<1e-10 and stamp['projection_error']<1e-8
    ref,bias=np.array(meta['ref']),np.array(meta['bias'])
    with np.load(raw_path,allow_pickle=False) as ar:
        raw,ticks=ar['raw'],ar['ticks']
    assert raw.shape==(960,4,460,2) and np.isfinite(raw).all()
    pred=np.zeros_like(raw)
    keep=np.zeros(pred.shape[:-1],dtype=np.uint8)
    seam=np.zeros((960,4,2),dtype=np.uint16)
    for v in range(4):
        early,late,full=spans(v)
        t=(16000-7000*(v>=2))*88200+(2*np.arange(575)+1)*768*16000
        t=t[(t>=32000*88200)&(t<160000*88200)]
        assert np.array_equal(ticks[v,full],t)
        assert np.array_equal(ticks[v,late],lateclock(min(v,2)))
        assert np.all(ticks[v,full.stop:]==-1)
    for k,r in enumerate(rows):
        v=VIEWS.index(r['view'])
        early,late,full=spans(v)
        assert np.all(raw[k,:,full.stop:]==0)
        for h in (early,late):
            p=pred[k,:,h,:]
            x=raw[k,:,h,:]
            p[:,:,0]=x[:,:,0]-x[:,:,0].mean(1,keepdims=True)+bias[0]
            p[:,:,1]=x[:,:,1]-ref[:,1,None]+bias[1]
        for a in range(4):
            keep[k,a,full]=select(ticks[v,full],pred[k,a,full,0])
            for h_id,h in enumerate((early,late)):
                m=select(ticks[v,h],pred[k,a,h,0])
                seam[k,a,h_id]=np.sum(m!=keep[k,a,h])
    assert np.isfinite(pred).all()
    for a in (1,3):
        assert np.array_equal(keep[:,0],keep[:,a]) and np.array_equal(pred[:,0,:,0],pred[:,a,:,0])
    for i,r in enumerate(rows):
        for x in (pred,keep,raw):
            assert np.array_equal(x[i],x[r['origin']])
    keys={x:np.array([r[x] for r in rows]) for x in ('draw','case','view')}
    with TRACKS.open('xb') as f:
        np.savez_compressed(f,arms=np.array(ARMS),ticks=ticks,pred=pred,keep=keep,seam=seam,raw=raw,
                            ref=ref,bias=bias,**keys)
    cpu=time.process_time()-start
    assert cpu<180
    with LOCK.open('x') as f:
        json.dump(dict(predictions=sha(TRACKS),seal=sha(seal),script=code('s43_select.py'),cpu=cpu),f,indent=2)
    print('S43 sealed 3840 tracks, CPU',round(cpu,3),sha(TRACKS))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
