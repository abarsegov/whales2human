"""Cross automatic physical peak times with unmodified frame grids and native samples."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_common import P,MS,BASE,CELL,WIDTH,BANKS,pin,original,read,sha,save,dump

FILTERS=[firwin(257,(u-500,u+500),pass_zero=False,fs=16000) for u in (3000,4000,5000,6000)]


def clock(i):
    k=3*i
    start=14+(441*k+384)//768
    return (24000-160*k)*88200+(2*np.arange(start,start+459,dtype=np.int64)+1)*768*16000


def weights(i,t):
    dt=(clock(i)[None,:]-t[:,None])/MS
    use=np.abs(dt)<=45
    def lobe(center):
        v=np.exp(-.005*(dt-center)**2)*use
        assert np.all(v.sum(1)>0)
        return v/v.sum(1,keepdims=True)
    a,b=lobe(-12),lobe(12)
    return b-a,b+a,use


def native(x,i,t):
    at=t[:,None]//88200-24000+480*i+np.arange(-640,641)
    assert at.min()-128>=4800+480*i and at.max()+128<108800+480*i
    cols=[]
    for h in FILTERS:
        power=np.convolve(x,h,mode='same')[at]**2
        assert np.all(power.sum(axis=1)>0)
        cols.append((power@np.arange(-640,641))/power.sum(axis=1))
    y=np.stack(cols,axis=-1)
    return y-y.mean(1,keepdims=True)


def extract(ids):
    cells={k:np.empty(CELL+(w,)) for k,w in WIDTH.items()}
    peaks=np.empty(BASE+(2,2),dtype='<i8')
    masks=np.empty(CELL+(58,),dtype='u1')
    worst=0.
    hashes={}
    for side,n in enumerate((131,135)):
        seal=read(f's{n}-seal.json')
        with np.load(P/BANKS[side],allow_pickle=False) as events:
            for d in range(12):
                path=f's{n}-chunk-{d+12:02d}.npz'
                assert sha(path)==seal['files'][path]
                hashes[path]=seal['files'][path]
                with np.load(P/path,allow_pickle=False) as frame:
                    for c,r in np.ndindex(2,2):
                        key=side,d,c,r
                        codes=ids[side][12+d,c,r]
                        for i,number in enumerate(codes):
                            for b,kind in enumerate(('wh','ac')):
                                name=f'{number}_{kind}'
                                t=frame[name]
                                assert t.shape==(30,) and np.array_equal(t,events[name])
                                peaks[key][:,b,i]=t
                        wh,ac=peaks[key][:,0],peaks[key][:,1]
                        mid=ac.sum(axis=1)//2
                        native_pair=[frame[f'{k}_x'] for k in codes]
                        assert native_pair[0][4800:108800].tobytes()==native_pair[1][5280:109280].tobytes()
                        for i,k in enumerate(codes):
                            prefix=f'{k}_'
                            x=native_pair[i]
                            frames={m:frame[prefix+m.lower()].astype(float) for m in 'HD'}
                            for j,t in enumerate((wh[:,0],wh[:,1],mid)):
                                a,b,mask=weights(i,t)
                                masks[key][:,i,j]=np.packbits(mask,axis=1)
                                for m in 'HD':
                                    raw=frames[m]
                                    assert raw.shape==(459,WIDTH[m]//2)
                                    cells[m][key][:,i,j]=np.column_stack([a@raw,b@raw])
                            vals=native(x,i,np.concatenate([wh[:,0],wh[:,1],ac[:,0],ac[:,1],mid]))
                            cells['W'][key][:,i]=np.stack([vals[:30],vals[30:60],vals[-30:]],axis=1)
                            cells['U'][key][:,i]=np.stack([vals[60:90],vals[90:120],vals[-30:]],axis=1)
                            for m in 'HDU':
                                diagonal=events[prefix+m]
                                if m!='U':
                                    diagonal=np.column_stack([diagonal,events[prefix+m+'S']])
                                worst=max(worst,float(np.max(abs(diagonal-cells[m][key][:,i,i]))))
    assert worst<=1.e-7 and len(hashes)==24 and all(np.isfinite(x).all() for x in cells.values())
    for m in 'UW':
        assert np.max(abs(cells[m][...,0,:,:]-cells[m][...,1,:,:]))<=1.e-7
    return dict(**cells,peaks=peaks,masks=masks),worst,hashes


def main():
    tic=time.process_time()
    files,ids=original()
    code=pin()
    cells,err,hashes=extract(ids)
    with (P/'s140-cells.npz').open('xb') as f:
        np.savez(f,**cells)
    lock=dict(code=code,inputs=files,chunks=hashes,diagonal_error=err,cells=sha('s140-cells.npz'))
    save('s140-cell-lock.json',dump(lock))
    print('PASS S140 crossed cells',sha('s140-cell-lock.json'),'diagonal',err,'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
