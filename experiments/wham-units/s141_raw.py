"""Recompute physical times, cross cells and interpolated cells directly from local rows."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.interpolate import interp1d
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_raw import clock,vectors
from s141_common import P,sha,read,sealed


def resampled(x,src,dst,used):
    # Evaluate only at requested rows. Bounds checking is mandatory.
    idx=used.any(axis=0)
    z=np.zeros_like(x,dtype=float)
    z[idx]=interp1d(src,x.astype(float),axis=0,bounds_error=True,assume_sorted=True)(dst[idx])
    return z


def main():
    tic=time.process_time()
    sealed()
    hashes=read('s141-cell-lock.json')['chunks']
    with np.load(P/'s141-cells.npz',allow_pickle=False) as f:
        new={m:f[m] for m in 'HD'}
    with np.load(P/'s140-cells.npz',allow_pickle=False) as f:
        old={m:f[m] for m in ['H','D','peaks','masks']}
    grids=[clock(k) for k in (0,3)]
    assert np.all(grids[1]-grids[0]==6816000)
    matches=np.abs(grids[1][:,None]-grids[0][None,:])
    for ax in (0,1):
        assert np.array_equal(matches.argmin(axis=ax),np.arange(459))
    worst=0.
    count=0
    for s,n in enumerate([131,135]):
        ids=np.random.Generator(np.random.PCG64([261231000+n,24,91])).permutation(288).reshape(24,3,2,2)
        for d in range(12,24):
            name=f's{n}-chunk-{d:02d}.npz'
            assert sha(name)==hashes[name]
            with np.load(P/name,allow_pickle=False) as z:
                for c,r in np.ndindex(2,2):
                    key=s,d-12,c,r
                    names=[str(i)+'_' for i in ids[d,c,:,r]]
                    wh,ac=[[z[h+t] for h in names] for t in ('wh','ac')]
                    assert np.array_equal(old['peaks'][key],np.array([wh,ac]).transpose(2,0,1))
                    mid=np.array([(int(a)+int(b))//2 for a,b in zip(*ac)])
                    waves=[z[h+'x'] for h in names]
                    for j,t in enumerate(wh+[mid]):
                        ix=t[:,None]//88200-24000+np.arange(-768,769)
                        assert waves[0][ix].tobytes()==waves[1][ix+480].tobytes()
                        for k,dst in enumerate(grids):
                            mask=abs(dst[None,:]-t[:,None])<=63504000
                            assert np.array_equal(np.packbits(mask,axis=1),old['masks'][key][:,k,j])
                            for m in 'HD':
                                raw=[z[h+m.lower()] for h in names]
                                interp=resampled(raw[1-k],grids[1-k],dst,mask)
                                q=new[m][key][:,j]
                                refs=[old[m][key][:,k,j],q[:,1-k],q[:,2+k]]
                                for x,ref in zip((raw[k],raw[1-k],interp),refs):
                                    v=np.hstack(vectors(x,dst,t))
                                    diff=float(np.max(abs(v-ref)))
                                    assert diff<=1.e-7
                                    worst=max(worst,diff)
                                    count+=len(v)
    assert count==103680
    print('PASS S141 raw clocks, masks, native support and',count,'vectors, max difference',worst,
          'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
