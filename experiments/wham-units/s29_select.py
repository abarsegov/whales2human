"""Apply preregistered constant offsets and seal masks. No event labels."""
from pathlib import Path
import json
import sys
import time
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s28_select import sha,select,clock,VIEWS

ARMS=('H-L','H-G','H-M','HR','D-L','D-G','D-M','P')
CASES=('Binary','Spread','Plus','Minus','FlipPlus','FlipMinus','Noise')
TRACKS=ROOT/'s29-tracks.npz'
LOCK=ROOT/'s29-lock.json'


def main():
    start=time.process_time()
    assert not (TRACKS.exists() or LOCK.exists())
    def code(name):
        return sha256((ROOT/name).read_text('utf8').encode()).hexdigest()
    assert code('s28_select.py')=='3e95173c2811ad8f14ca0f654fadff5a982b348deb9fcad18ac032fcd76e0d50'
    seal=ROOT/'s29-seal.json'
    stamp=json.loads(seal.read_text())
    ref_path=ROOT/'s29-ref.json'
    raw_path=ROOT/'s29-raw.npz'
    assert sha(ref_path)==stamp['ref'] and sha(raw_path)==stamp['raw']
    meta=json.loads(ref_path.read_text())
    assert code('s29_collect.py')==meta['code'] and code('s29_source.py')==meta['source']
    assert len(stamp['entries'])==len({e['input'] for e in stamp['entries']})==504
    assert max(e['energy'] for e in stamp['entries'])<1e-10 and stamp['projection_error']<1e-8
    ref,bias=np.array(meta['ref']),np.array(meta['bias'])
    with np.load(raw_path,allow_pickle=False) as ar:
        raw,ticks=ar['raw'],ar['ticks']
    assert raw.shape==(24,7,3,4,230,2) and np.isfinite(raw).all()
    assert np.array_equal(ticks,np.stack([clock(v) for v in range(3)]))
    pred=np.empty((24,7,3,8,230,2))
    keep=np.zeros(pred.shape[:-1],dtype=np.uint8)
    for i,c,v in np.ndindex(24,7,3):
        z=raw[i,c,v]
        est=pred[i,c,v]
        masks=keep[i,c,v]
        est[7]=z[3]
        for channel,base in [(0,0),(1,3),(2,4)]:
            x=z[channel]
            est[base]=x-x.mean(0)+bias
            if channel==1:
                continue
            est[base+1:base+3]=est[base]
            est[base+1,:,1]=x[:,1]-ref[channel,1]+bias[1]
            est[base+2,:,1]=x[:,1]-x[:,1].mean()+z[3,:,1].mean()
            assert np.max(abs(np.diff(est[base:base+3,:,1]-est[base,:,1],axis=1)))<1e-10
        for a,y in enumerate(est):
            masks[a]=select(ticks[v],y[:,0])
        for a in (0,4):
            assert np.all(masks[a:a+3]==masks[a]) and np.all(est[a:a+3,:,0]==est[a,:,0])
    assert np.isfinite(pred).all()
    with TRACKS.open('xb') as f:
        np.savez_compressed(f,arms=np.array(ARMS),cases=np.array(CASES),views=np.array(VIEWS),
                            ticks=ticks,pred=pred,keep=keep,raw=raw,ref=ref,bias=bias)
    cpu=time.process_time()-start
    assert cpu<180
    with LOCK.open('x') as f:
        json.dump(dict(predictions=sha(TRACKS),seal=sha(seal),script=code('s29_select.py'),cpu=cpu),f,indent=2)
    print('S29 sealed 4032 tracks, CPU',round(cpu,3),sha(TRACKS))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
