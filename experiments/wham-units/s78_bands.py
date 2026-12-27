"""S78. Native measurements and the after-lock clean manipulation check."""
from pathlib import Path
import sys
import numpy as np
from scipy.signal import firwin,fftconvolve
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s78_source import parameters,rng,TAPS,RATE,render,DEN,ring,curves
from s61_features import BANDS
SUB=[firwin(257,[c-500,c+500],pass_zero=False,fs=16000,window='hamming',scale=True)
     for c in range(3000,7000,1000)]


def native4(x,times,origin):
    positions=np.array(times,dtype=np.int64)//DEN-origin
    k=np.arange(-640,641)
    assert np.all(positions>=640) and np.all(positions+640<len(x))
    values=[]
    for kernel in SUB:
        w=np.convolve(x,kernel,'same')[positions[:,None]+k]**2
        den=w.sum(axis=1)
        values.append(np.divide(w@k,den,out=np.zeros(len(positions)),where=den>0))
    offsets=np.column_stack(values)
    return offsets-offsets.mean(axis=1,keepdims=True)


def clean_check(d,wave):
    minima=[]
    residual=[]
    error=[]
    for v in range(2):
        t,z,norm,sigma,_,order=parameters(d,v)
        positions=t[:,None]+np.arange(-512,512)
        noise=np.convolve(rng(d,100*v+8).normal(0,sigma*(1+.1*v),11*RATE),TAPS,'same')
        isolated=(wave[[0,1,2,3,4,6,7,8],v]-noise)[:,positions]
        values=[]
        for h in BANDS+SUB:
            energy=fftconvolve(isolated,h[None,None,:],axes=2)**2
            values.append((energy@np.arange(-640,640))/energy.sum(axis=2))
        delta=values[1]-values[0]
        minima.append((delta[0]*z[0]).min())
        residual.append(abs(delta[1:]).max())
        target=np.tile([-1,1,1,-1],(5,1))
        target[0]=[-1,-1,1,1]
        aim=np.concatenate((80*z[:,:,None]*target[:,None,:],ring(d,order)[None],
                            80*curves(z[2])[:,:,None]*target[1][None,None,:]))
        error.append(np.max(abs(np.stack(values[2:],axis=-1)-aim)))
    return np.array([min(minima),max(residual),max(error)])


if __name__=='__main__':
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1):
        print('Engineering draw 24 in samples',clean_check(24,render(24)[0]))
