"""S107 frame extraction. Never open either simulator truth file for parsing."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s107_common import ROOT,K,TICK,sources,encode,load,put,h,index


def grid(k):
    start=min(96,14+(441*k+384)//768)
    return (24000-160*k)*88200+(2*np.arange(start,start+459,dtype=np.int64)+1)*768*16000


def weights(ticks,peaks):
    dt=(ticks[None,:]-peaks[:,None])/TICK
    def lobe(center):
        v=np.exp(-.005*(dt-center)**2)*(np.abs(dt)<=45)
        denom=v.sum(axis=1,keepdims=True)
        assert np.all(denom>0)
        return v/denom
    left,right=lobe(-12.),lobe(12.)
    return right-left,right+left


def main():
    begin=time.process_time()
    refs=sources()
    put('s107-start.json',encode(refs))
    cache={}
    worst=0.
    for b,ks in K.items():
        tag=f's{b}-'
        seal=load(tag+'seal.json')['files']
        assert len(seal)==24
        ids=index(b)
        with np.load(ROOT/(tag+'events.npz'),allow_pickle=False) as z:
            for d in range(24):
                file=tag+f'chunk-{d:02d}.npz'
                assert h(file)==seal[file]
                with np.load(ROOT/file,allow_pickle=False) as raw:
                    assert len(raw.files)==60*len(ks)+1
                    for c,j,r in np.ndindex(5,len(ks),2):
                        i=ids[d,c,j,r]
                        prefix=str(i)+'_'
                        centers=raw[prefix+'wh']
                        assert np.array_equal(centers,z[prefix+'wh'])
                        assert np.array_equal(raw[prefix+'ac'],z[prefix+'ac'])
                        diff,total=weights(grid(ks[j]),centers)
                        for a,dim in [('H',1280),('D',32)]:
                            frames=raw[prefix+a.lower()]
                            assert frames.shape==(459,dim) and frames.dtype==np.float32
                            x=frames.astype(float)
                            delta=z[prefix+a]-diff@x
                            err=float(np.max(np.abs(delta),initial=0.))
                            assert err<1.e-7 and np.isfinite(x).all()
                            worst=max(worst,err)
                            cache[f'{b}_{i}_{a}']=total@x
    assert len(cache)==2880 and refs==sources()
    with (ROOT/'s107-cache.npz').open('xb') as f:
        np.savez(f,**cache)
    put('s107-cache.json',encode(dict(files=refs,cache=h('s107-cache.npz'),max_difference_error=worst)))
    cpu=time.process_time()-begin
    assert cpu<1800
    print('PASS S107 frame extraction',len(cache),'max error',worst,'CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
