"""S108 label-free local frame Gram lock from the archived inputs."""
import sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s108_common import ROOT,TICK,ARMS,K,anonymous,index,load,h,inputs,put,encode,supported

STEP=24576000


def grid(k):
    start=min(96,14+(441*k+384)//768)
    return (24000-160*k)*88200+(2*np.arange(start,start+459,dtype=np.int64)+1)*768*16000


def layout(bank,z):
    n=240*len(K[bank])
    assert len(z.files)==8*n
    counts={name:np.full(n,-1,dtype='i4') for name in ('wh','ac')}
    ready=np.zeros(n,dtype=bool)
    for fold in anonymous(bank):
        for g in fold:
            stamps=[]
            for i in g:
                for name in counts:
                    assert counts[name][i]<0
                    t=z[f'{i}_{name}']
                    counts[name][i]=len(t)
                    stamps.append(t)
            if supported(stamps):
                assert len(stamps[0])==30
                ready[list(g)]=True
    assert all((v>=0).all() for v in counts.values())
    return ready,counts


def window(times,peaks,width):
    delta=times[None,:]-peaks[:,None]
    size=(abs(delta)<=45*TICK).sum(axis=1)
    assert np.isin(size,[5,6]).all()
    which=np.sort(np.argsort(abs(delta),axis=1,kind='stable')[:,:width],axis=1)
    ticks=np.take_along_axis(delta,which,axis=1)
    active=abs(ticks)<=45*TICK
    assert np.array_equal(active.sum(axis=1),np.minimum(size,width))
    dt=ticks/TICK
    lobes=np.stack([np.exp(-((dt-c)**2)/200)*active for c in (-12.,12.)],axis=2)
    basis,tri=np.linalg.qr(lobes)
    assert np.min(abs(np.diagonal(tri,axis1=1,axis2=2)))>1.e-8
    rel=ticks.flatten()/STEP
    kernel=np.sinc(np.subtract.outer(rel,rel))
    return which,active[:,:,None].astype(float),basis,kernel,size


def kernel_data(times,peaks,hf,cf,interval,centroids,width):
    ix,mask,basis,sinc,size=window(times,peaks,width)
    def gram(z):
        x=z.reshape(-1,z.shape[2])
        return ((x@x.T)*sinc).reshape(len(z),width,len(z),width).sum(axis=(1,3))
    def split(v):
        p=basis@(basis.swapaxes(1,2)@v)
        q=v-p
        assert abs(np.sum(p*q))<1.e-10*np.sum(v*v)
        return p,q
    objects=[]
    for f in (hf,cf):
        v=mask*f[ix]
        u,p,q=[gram(z) for z in (v,*split(v))]
        assert np.allclose(np.diag(u),np.diag(p+q),atol=1.e-9,rtol=1.e-10)
        objects.extend([u,p,q])
    objects.extend([gram(split(mask)[1]),interval@interval.T,centroids@centroids.T])
    out=np.stack(objects)
    assert np.isfinite(out).all() and np.allclose(out,out.swapaxes(1,2))
    return out,size


def main():
    start=time.process_time()
    source=inputs()
    put('s108-start.json',encode(source))
    saved={}
    for b,ks in K.items():
        tag=f's{b}-'
        seals=load(tag+'seal.json')['files']
        assert len(seals)==24
        idx=index(b)
        with np.load(ROOT/(tag+'events.npz'),allow_pickle=False) as z:
            ready,counts=layout(b,z)
            saved[f'valid{b}']=ready
            for key,v in counts.items():
                saved[f'{key}{b}']=v
            matrices=np.zeros((len(ready),2,len(ARMS),30,30))
            sizes=np.zeros((len(ready),30),dtype='i1')
            for d in range(24):
                name=tag+f'chunk-{d:02d}.npz'
                assert h(name)==seals[name]
                with np.load(ROOT/name,allow_pickle=False) as raw:
                    assert len(raw.files)==60*len(ks)+1
                    for c,j,r in np.ndindex(5,len(ks),2):
                        i=idx[d,c,j,r]
                        key=str(i)+'_'
                        peaks=raw[key+'wh']
                        assert np.array_equal(peaks,z[key+'wh']) and np.array_equal(raw[key+'ac'],z[key+'ac'])
                        if not ready[i]:
                            continue
                        arrays=[raw[key+'h'],raw[key+'d'],z[key+'T'],z[key+'U']]
                        assert [a.shape for a in arrays]==[(459,1280),(459,32),(30,1),(30,4)]
                        for pos,width in enumerate((6,5)):
                            matrices[i,pos],sizes[i]=kernel_data(grid(ks[j]),peaks,*arrays,width)
            saved[f'gram{b}']=matrices
            saved[f'size{b}']=sizes
    assert source==inputs()
    with (ROOT/'s108-blind.npz').open('xb') as f:
        np.savez(f,**saved)
    put('s108-lock.json',encode(dict(files=source,grams=h('s108-blind.npz'))))
    cpu=time.process_time()-start
    assert cpu<2400
    print('PASS S108 anonymous Gram lock',h('s108-lock.json'),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
