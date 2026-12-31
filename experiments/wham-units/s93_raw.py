"""S93. Alternate read of sealed S89 frame chunks. No targets or labels."""
import json
import hashlib
from pathlib import Path
import sys
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def edges(t,k):
    # Arithmetic rounding at a frame edge, no nearest-neighbor search
    first=min(96,14+int(k*441/768+.5))
    origin=(1500-10*k)*1411200
    q,r=divmod(t-origin,24576000)
    mid=q+(r>12288000)
    base=mid-3-first
    assert base.min()>=0 and base.max()+5<459
    return base[:,None]+np.arange(6)


def wave(x,t,k):
    h=[firwin(257,band,fs=16000,pass_zero=False) for band in
       ((2500,3500),(3500,4500),(4500,5500),(5500,6500))]
    out=[]
    for tick in t:
        pos=int(tick)//88200+160*k-24000
        cut=x[pos-768:pos+769]
        times=np.linspace(-640,640,1281)
        bb=cut[128:-128]**2
        mean=np.average(times,weights=bb)
        var=np.average(times**2,weights=bb)-mean**2
        narrow=[np.average(times,weights=np.convolve(cut,f,mode='valid')**2) for f in h]
        out.append(narrow+[mean,var])
    return np.array(out)


def main(base):
    lock=json.loads((ROOT/'s93-lock.json').read_bytes())
    assert digest(ROOT/'s93-moments.npz')==lock['moments']
    for n,h in lock['sources'].items():
        assert digest(ROOT/n)==h
    seal=json.loads((ROOT/'s89-seal.json').read_bytes())
    pre=json.loads((ROOT/'s89-preflight.json').read_bytes())
    with np.load(ROOT/'s93-moments.npz',allow_pickle=False) as bank:
        p,n,t,counts=[bank[k] for k in ('powers','native','peaks','counts')]
    order=np.random.Generator(np.random.PCG64([26123089,24,91])).permutation(768)
    num=0
    err=np.zeros(2)
    for d in range(24):
        path=base/('s89-chunk-%02d.npz'%d)
        assert digest(path)==seal['files'][path.name]
        with np.load(path,allow_pickle=False) as z:
            for v in range(8):
                k=(0,3,256,259)[v//2]
                for c in range(4):
                    prefix=str(order[32*d+8*c+v])+'_'
                    for m,key in enumerate(('wh','ac')):
                        ts=z[prefix+key]
                        assert counts[d,m,c,v]==len(ts)
                        if c<3:
                            assert np.array_equal(ts,t[d,m,c,v])
                    if c==3:
                        continue
                    x=z[prefix+'x']
                    assert hashlib.sha256(x.tobytes()).hexdigest()==pre['pairs'][int(prefix[:-1])][0]
                    new=wave(x,ts,k)
                    diff=abs(new-n[d,c,v]).max()
                    assert diff<1e-7
                    err[0]=max(err[0],diff)
                    for a,key in enumerate(('h','d')):
                        f=z[prefix+key].astype(np.float64)
                        for m in (0,1):
                            loc=edges(t[d,m,c,v],k)
                            dx=f[loc[:,1:]]-f[loc[:,:-1]]
                            power=np.einsum('ijk,ijk->ij',dx,dx)
                            orig=p[d,2*m+a,c,v]
                            rel=np.max(abs(power-orig)/np.maximum(1,orig))
                            assert rel<1e-11
                            err[1]=max(err[1],rel)
                    num+=1
    assert num==576
    print('PASS S93 raw',num,'signals, 192 noise streams, maxima native absolute and power relative',*err)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)>2:
        raise ValueError('Use assertions and optional S89 chunk directory')
    with threadpool_limits(1):
        main(Path(sys.argv[1]) if len(sys.argv)==2 else ROOT)
