"""Cross row-indexed frames and original time kernels. Add physical-time interpolation."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s141_common import P,BASE,METHODS,WIDTH,TOL,read,sha,save,dump,pin,source
from s140_extract import weights,clock


def grid(i):
    a,b=clock(i),clock(1-i)
    assert np.all(np.diff(a)==24576000) and np.all(b-a==(1-2*i)*6816000)
    assert 2*6816000<24576000
    return a,b


def align(x,i,mask):
    """x is the opposite series, destination i. Never fill off-grid active rows."""
    dst,src=grid(i)
    rows=np.flatnonzero(np.any(mask,axis=0))
    hi=np.searchsorted(src,dst[rows])
    assert np.all(hi>0) and np.all(hi<len(src))
    alpha=((dst[rows]-src[hi-1])/(src[hi]-src[hi-1]))[:,None]
    assert np.all((alpha>0)&(alpha<1))
    y=np.zeros_like(x,dtype=float)
    y[rows]=x[hi-1]*(1-alpha)+x[hi]*alpha
    return y


def measure(x,pair):
    a,b,use=pair
    assert not np.any(a[~use]) and not np.any(b[~use])
    return np.hstack((a@x,b@x))


def extract(ids):
    new={m:np.empty((*BASE,3,4,WIDTH[m])) for m in METHODS}
    with np.load(P/'s140-cells.npz',allow_pickle=False) as z:
        old={n:z[n] for n in ('H','D','masks','peaks')}
    chunks=read('s140-cell-lock.json')['chunks']
    worst=0.
    for s,n in enumerate((131,135)):
        for d in range(12):
            name=f's{n}-chunk-{12+d:02d}.npz'
            assert sha(name)==chunks[name]==read(f's{n}-seal.json')['files'][name]
            with np.load(P/name,allow_pickle=False) as z:
                for c,r in np.ndindex(2,2):
                    key=s,d,c,r
                    stems=[str(u)+'_' for u in ids[s][d+12,c,r]]
                    waves=[z[h+'x'] for h in stems]
                    assert waves[0][4800:108800].tobytes()==waves[1][5280:109280].tobytes()
                    times=old['peaks'][key]
                    for i,h in enumerate(stems):
                        for det,k in enumerate(('wh','ac')):
                            assert np.array_equal(times[:,det,i],z[h+k])
                    frames={m:[z[h+m.lower()].astype(float) for h in stems] for m in METHODS}
                    for j,t in enumerate((times[:,0,0],times[:,0,1],times[:,1].sum(1)//2)):
                        for i in range(2):
                            w=weights(i,t)
                            assert np.array_equal(np.packbits(w[2],axis=1),old['masks'][key][:,i,j])
                            for m in METHODS:
                                own,other=frames[m][i],frames[m][1-i]
                                assert own.shape==other.shape==(459,WIDTH[m]//2)
                                diff=measure(own,w)-old[m][key][:,i,j]
                                assert np.max(abs(diff))<=TOL
                                worst=max(worst,float(np.max(abs(diff))))
                                new[m][key][:,j,1-i]=measure(other,w)
                                new[m][key][:,j,2+i]=measure(align(other,i,w[2]),w)
    assert len(chunks)==24 and all(np.isfinite(x).all() for x in new.values())
    return new,chunks,worst


def main():
    start=time.process_time()
    files,ids,_=source()
    code=pin()
    bank,chunks,error=extract(ids)
    with (P/'s141-cells.npz').open('xb') as f:
        np.savez(f,**bank)
    save('s141-cell-lock.json',dump(dict(code=code,inputs=files,chunks=chunks,
         cells=sha('s141-cells.npz'),diagonal_error=error)))
    print('PASS S141 crossed and interpolated',sha('s141-cell-lock.json'),'diagonal',error,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
