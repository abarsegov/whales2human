"""S30. Fixed temporal contrasts at unchanged pulse candidates."""
from pathlib import Path
import json
import sys
import time
from hashlib import sha256
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s28_select import sha,select,clock,VIEWS

ARMS=('H-G','H-S','H-C','H-T','HR-T','D-G','D-S','D-C','D-T','P')
CASES=('Binary','Spread','Plus','Minus','FlipPlus','FlipMinus','Noise')
TRACKS=ROOT/'s30-tracks.npz'
LOCK=ROOT/'s30-lock.json'


def contrasts(g):
    # All expressions are within one retained 230-frame window.
    weights=np.array([1.,2.,1.])
    flank=np.array([1.,0.,0.,0.,1.])
    ones=np.ones_like(g)
    smooth=np.convolve(g,weights,'same')/np.convolve(ones,weights,'same')
    base=np.convolve(g,flank,'same')/np.convolve(ones,flank,'same')
    return np.stack([g,smooth,g-base,smooth-base])


def toy():
    x=np.arange(230,dtype=float)
    z=contrasts(9+0*x)
    assert np.all(z[:2]==9) and np.all(z[2:]==0)
    g,s,c,t=contrasts(x)
    assert np.array_equal(g,x) and np.array_equal(s[1:-1],x[1:-1])
    assert np.all(c[2:-2]==0) and np.all(t[2:-2]==0)
    assert np.allclose(s[[0,-1]],[1/3,229-1/3]) and np.array_equal(c[[0,1,-2,-1]],[-2,-2,2,2])
    x.fill(0.)
    x[0]=1.
    g,s,c,t=contrasts(x)
    assert np.allclose(t[:4],[2/3,1/4,-.5,0]) and np.all(t[4:]==0)
    m=select(clock(0),np.r_[2.,2.,2.,2.,np.zeros(226)])
    assert np.array_equal(np.flatnonzero(m),[0,3])
    print('Kernel, edge behavior and threshold tests passed',flush=True)


def main():
    start=time.process_time()
    toy()
    assert not (TRACKS.exists() or LOCK.exists())
    def code(name):
        return sha256((ROOT/name).read_text('utf8').encode()).hexdigest()
    assert code('s28_select.py')=='3e95173c2811ad8f14ca0f654fadff5a982b348deb9fcad18ac032fcd76e0d50'
    seal=ROOT/'s30-seal.json'
    stamp=json.loads(seal.read_text())
    ref_path=ROOT/'s30-ref.json'
    raw_path=ROOT/'s30-raw.npz'
    assert sha(ref_path)==stamp['ref'] and sha(raw_path)==stamp['raw']
    meta=json.loads(ref_path.read_text())
    assert code('s30_collect.py')==meta['code'] and code('s30_source.py')==meta['source']
    assert len(stamp['entries'])==len({e['input'] for e in stamp['entries']})==504
    assert max(e['energy'] for e in stamp['entries'])<1e-10 and stamp['projection_error']<1e-8
    ref,bias=np.array(meta['ref']),np.array(meta['bias'])
    with np.load(raw_path,allow_pickle=False) as ar:
        raw,ticks=ar['raw'],ar['ticks']
    assert raw.shape==(24,7,3,4,230,2) and np.isfinite(raw).all()
    assert np.array_equal(ticks,np.stack([clock(v) for v in range(3)]))
    pred=np.empty((24,7,3,10,230,2))
    keep=np.zeros(pred.shape[:-1],dtype=np.uint8)
    for i,c,v in np.ndindex(24,7,3):
        z=raw[i,c,v]
        est=pred[i,c,v]
        masks=keep[i,c,v]
        est[9]=z[3]
        masks[9]=select(ticks[v],z[3,:,0])
        for ri,first in ((0,0),(2,5)):
            x=z[ri]
            power=(x-x.mean(0)+bias)[:,0]
            s=x[:,1]-ref[ri,1]+bias[1]
            est[first:first+4,:,0]=power
            est[first:first+4,:,1]=contrasts(s)
            masks[first:first+4]=select(ticks[v],power)
        est[4,:,0]=est[0,:,0]
        est[4,:,1]=contrasts(z[1,:,1]-ref[1,1]+bias[1])[3]
        masks[4]=masks[0]
        assert np.all(masks[:5]==masks[0]) and np.all(masks[5:9]==masks[5])
    assert np.isfinite(pred).all()
    with TRACKS.open('xb') as f:
        np.savez_compressed(f,arms=np.array(ARMS),cases=np.array(CASES),views=np.array(VIEWS),
                            ticks=ticks,pred=pred,keep=keep,raw=raw,ref=ref,bias=bias)
    cpu=time.process_time()-start
    assert cpu<180
    with LOCK.open('x') as f:
        json.dump(dict(predictions=sha(TRACKS),seal=sha(seal),script=code('s30_select.py'),cpu=cpu),f,indent=2)
    print('S30 sealed 5040 tracks, CPU',round(cpu,3),sha(TRACKS))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
    else:
        assert len(sys.argv)==1
        main()
