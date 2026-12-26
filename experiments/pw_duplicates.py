import sys, hashlib
from pathlib import Path
from itertools import combinations
from collections import Counter
HERE = Path(__file__).resolve().parent
EXP = HERE if (HERE / 'pt_read.py').exists() else HERE / 'experiments'
sys.path.insert(0, str(EXP))
import numpy as np
import soundfile as sf
import pt_read

N=500

def rms(x):
    x=x[:len(x)//600*600].reshape(-1,600).astype(np.float64)
    return np.sqrt(np.mean(x*x,axis=1))

def maxcorr(a,b):
    if len(a)<N or len(b)<N: return float('nan')
    nfft=1 << (len(b)+N-2).bit_length()
    bf=np.fft.rfft(b,nfft)
    cs=np.r_[0.,np.cumsum(b)]
    cq=np.r_[0.,np.cumsum(b*b)]
    sums=cs[N:]-cs[:-N]
    var=np.maximum(0,cq[N:]-cq[:-N]-sums*sums/N)
    best=-1.
    for start in range(0,len(a)-N+1,N//2):
        w=a[start:start+N]; z=w-w.mean(); norm=np.linalg.norm(z)
        if norm < 1e-12: continue
        conv=np.fft.irfft(bf*np.fft.rfft(z[::-1],nfft),nfft)[N-1:len(b)]
        valid=var>1e-24
        scores=np.zeros_like(var)
        scores[valid]=conv[valid]/(norm*np.sqrt(var[valid]))
        best=max(best,float(np.max(scores)))
    return best

def main():
    root=Path(sys.argv[1]); streams=[s for s in pt_read.inventory(root) if s.panel=='core']
    print('soundfile',sf.__version__, 'per day',dict(Counter(s.day for s in streams)),flush=True)
    data=[]
    first_pcm=None
    for s in streams:
        x,rate=sf.read(str(root/(s.name+'.flac')),dtype='int32'); assert rate==60000 and x.ndim==1
        if first_pcm is None: first_pcm=x[:N*600].astype(np.float64)
        digest=hashlib.sha256(x.tobytes()).hexdigest()
        data.append((s,rms(x),digest))
    test_pcm=np.r_[np.zeros(137*600),first_pcm*0.37,np.zeros(12*600)]
    check=maxcorr(rms(first_pcm),rms(test_pcm)); print('synthetic shifted scaled',round(check,8),flush=True); assert check>0.98
    out={'cross':[], 'within':[]}; exact={'cross':0,'within':0}
    for (s,a,h),(t,b,k) in combinations(data,2):
        category='cross' if s.day!=t.day else 'within'
        exact[category]+=int(h==k)
        score=max(maxcorr(a,b),maxcorr(b,a))
        if np.isfinite(score): out[category].append(score)
    for k,v in out.items():
        print(k,'pairs',len(v),'exact_pcm',exact[k],'max',round(max(v),8) if v else None,'flags_0.98',sum(x>=0.98 for x in v),flush=True)
if __name__=='__main__': main()
