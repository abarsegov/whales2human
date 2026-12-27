"""S61. Blind event features and raw inner products."""
from pathlib import Path
import sys
import numpy as np
from scipy.signal import firwin
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s59_broadband import controls,DEN
from s58_predict import detect
from s61_audit import native,contrast
from s56_detector import retained_peaks
from s58_verify import matches_fine
BANDS=[firwin(257,b,pass_zero=False,window='hamming',scale=True,fs=16000)
       for b in ((2500,4500),(4500,6500))]


def acoustic(x,ticks,origin):
    _,times=controls(x,ticks,origin)
    centers=np.asarray(times,dtype=np.int64)//DEN-origin
    assert all(640<=p<len(x)-640 for p in centers)
    offset=np.arange(-640,641)
    dif=np.zeros(len(times))
    for kernel,sign in zip(BANDS,(-1,1)):
        env=np.convolve(x,kernel,'same')**2
        w=env[centers[:,None]+offset]
        s=w.sum(axis=1)
        dif+=sign*np.divide(w@offset,s,out=np.zeros(len(times)),where=s>0)
    return times,dif


def weights(ticks,times):
    tau=(ticks[None,:]-np.asarray(times,dtype=np.int64)[:,None])/(16*DEN)
    def side(mu):
        w=np.exp(-.5*((tau-mu)/10)**2)*(abs(tau)<=45)
        assert np.all(w.sum(axis=1)>0)
        return w/w.sum(axis=1,keepdims=True)
    return side(12)-side(-12)


def hidden(track,ticks):
    p=detect(track,ticks)
    peaks=retained_peaks(track,ticks)
    assert p['peaks']==peaks
    times=list(map(int,p['fine']))
    for i,t in zip(peaks,times):
        assert matches_fine(track,ticks,i,t)[0]
    return times


def features(x,H,D,projection,ticks,origin):
    assert H.shape==(459,1280) and D.shape==(459,32)
    track=H@projection
    diff=float(np.max(abs(track-np.einsum('ij,j->i',H,projection,optimize=False))))
    assert diff<1e-8
    times=hidden(track,ticks)
    w=weights(ticks,times)
    matrices=[]
    worst=0.
    for features in (H,D):
        cont=w@features
        alt=contrast(features,ticks,times)
        assert cont.shape==alt.shape
        worst=max(worst,float(np.max(abs(cont-alt),initial=0)))
        assert worst<1e-8
        matrices.append(cont@cont.T)
    bt,b=acoustic(x,ticks,origin)
    nt,n=native(x,ticks,origin)
    assert list(bt)==list(nt) and b.shape==n.shape
    gap=float(np.max(abs(b-n),initial=0))
    assert gap<1e-7
    return track,times,matrices,bt,b,(diff,worst,gap)
