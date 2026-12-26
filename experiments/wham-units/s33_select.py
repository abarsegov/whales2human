"""S33. Freeze per-record estimates without locations, edits or pair comparisons."""
import json
import sys
import time
from pathlib import Path
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s28_select import select,clock,sha

VIEWS=('A','B','E','F')
ARMS=('H-G','HR-G','D-G','P')
TRACKS=ROOT/'s33-tracks.npz'
LOCK=ROOT/'s33-lock.json'


def code(name):
    return sha256((ROOT/name).read_text('utf8').encode()).hexdigest()


def main():
    start=time.process_time()
    assert not (TRACKS.exists() or LOCK.exists())
    assert code('s28_select.py')=='3e95173c2811ad8f14ca0f654fadff5a982b348deb9fcad18ac032fcd76e0d50'
    seal=ROOT/'s33-seal.json'
    stamp=json.loads(seal.read_text())
    ref_path=ROOT/'s33-ref.json'
    raw_path=ROOT/'s33-raw.npz'
    assert sha(ref_path)==stamp['ref'] and sha(raw_path)==stamp['raw']
    meta=json.loads(ref_path.read_text())
    assert code('s33_collect.py')==meta['code'] and code('s33_source.py')==meta['source']
    rows=stamp['entries']
    assert len(rows)==864
    seen={}
    for i,r in enumerate(rows):
        assert seen.setdefault(r['input'],i)==r['origin']
    assert max(e['energy'] for e in rows)<1e-10 and stamp['projection_error']<1e-8
    ref,bias=np.array(meta['ref']),np.array(meta['bias'])
    with np.load(raw_path,allow_pickle=False) as ar:
        raw,ticks=ar['raw'],ar['ticks']
    assert raw.shape==(864,4,230,2) and np.isfinite(raw).all()
    assert np.array_equal(ticks,np.stack([clock(min(v,2)) for v in range(4)]))
    pred=raw.copy()
    keep=np.zeros(pred.shape[:-1],dtype=np.uint8)
    for k,r in enumerate(rows):
        p=pred[k]
        p[:3,:,0]=raw[k,:3,:,0]-raw[k,:3,:,0].mean(1,keepdims=True)+bias[0]
        p[1,:,0]=p[0,:,0]
        p[:3,:,1]=raw[k,:3,:,1]-ref[:,1,None]+bias[1]
        for a in (0,2,3):
            keep[k,a]=select(ticks[VIEWS.index(r['view'])],p[a,:,0])
        keep[k,1]=keep[k,0]
    assert np.isfinite(pred).all()
    for i,r in enumerate(rows):
        for x in (pred,keep,raw):
            assert np.array_equal(x[i],x[r['origin']])
    keys={x:np.array([r[x] for r in rows]) for x in ('draw','case','view')}
    with TRACKS.open('xb') as f:
        np.savez_compressed(f,arms=np.array(ARMS),ticks=ticks,pred=pred,keep=keep,raw=raw,
                            ref=ref,bias=bias,**keys)
    cpu=time.process_time()-start
    assert cpu<180
    with LOCK.open('x') as f:
        json.dump(dict(predictions=sha(TRACKS),seal=sha(seal),script=code('s33_select.py'),cpu=cpu),f,indent=2)
    print('S33 sealed 3456 tracks, CPU',round(cpu,3),sha(TRACKS))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
