import sys
from pathlib import Path
from itertools import combinations
from collections import Counter
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pw_duplicates as p

def best(a,b):
    N=p.N
    if len(a)<N or len(b)<N:return (-1,None,None)
    nf=1 << (len(b)+N-2).bit_length(); bf=np.fft.rfft(b,nf)
    cs=np.r_[0.,np.cumsum(b)]; cq=np.r_[0.,np.cumsum(b*b)]
    su=cs[N:]-cs[:-N]; var=np.maximum(0,cq[N:]-cq[:-N]-su*su/N)
    result=(-1,None,None)
    for i in range(0,len(a)-N+1,N//2):
        w=a[i:i+N]; z=w-w.mean(); norm=np.linalg.norm(z)
        if norm<1e-12: continue
        conv=np.fft.irfft(bf*np.fft.rfft(z[::-1],nf),nf)[N-1:len(b)]
        scores=np.divide(conv,norm*np.sqrt(var),out=np.zeros_like(var),where=var>1e-24)
        j=int(np.argmax(scores)); v=float(scores[j])
        if v>result[0]:result=(v,i,j)
    return result

def corr_vector(x,y,offset,search=True):
    n=60000; offsets=np.arange(-600,601) if search else np.array([offset]);
    offsets=offsets[(offsets+offset>=0)&(offsets+offset+n<=len(y))] if search else offsets
    if not len(offsets): return None,None
    starts=offset+offsets if search else offsets
    starts=starts[(starts>=0)&(starts+n<=len(y))]
    if not len(starts):return None,None
    x=x[:n].astype(float); x-=x.mean(); norm=np.linalg.norm(x)
    lo=int(starts[0]); hi=int(starts[-1]); segment=y[lo:hi+n].astype(float)
    nf=1 << (len(segment)+n-2).bit_length()
    conv=np.fft.irfft(np.fft.rfft(segment,nf)*np.fft.rfft(x[::-1],nf),nf)[n-1:len(segment)]
    cs=np.r_[0.,np.cumsum(segment)]; cq=np.r_[0.,np.cumsum(segment*segment)]
    sums=cs[n:]-cs[:-n]; var=np.maximum(0,cq[n:]-cq[:-n]-sums*sums/n)
    vals=np.divide(np.abs(conv),norm*np.sqrt(var),out=np.zeros_like(var),where=(var>1e-15)&(norm>1e-15))
    j=int(np.argmax(vals)); return float(vals[j]),lo+j

def adjudicate(x,y,i,j):
    x=x[i:i+5*60000]; a,k=corr_vector(x[:60000],y,j)
    if k is None or len(x)<5*60000:return (0.,0.)
    b,_=corr_vector(x[4*60000:],y,k+4*60000,False)
    return a, b or 0.

def main():
    root=Path(sys.argv[1]); streams=[s for s in p.pt_read.inventory(root) if s.panel=='core']
    ds=[]
    for s in streams:
        x,_=p.sf.read(str(root/(s.name+'.flac')),dtype='int32'); ds.append((s,p.rms(x)))
    x,_=p.sf.read(str(root/(streams[0].name+'.flac')),dtype='int32'); x=x[:300000].astype(float)
    y=np.r_[np.zeros(2000), x*.37, np.zeros(2000)]; pos=adjudicate(x,y,0,1800)
    rng=np.random.default_rng(701); neg=adjudicate(x,rng.normal(0,np.std(x),len(y)),0,1800)
    print('controls positive',tuple(round(v,6) for v in pos),'negative',tuple(round(v,6) for v in neg),flush=True)
    assert min(pos)>=.99 and min(neg)<.99
    n=Counter(); positives=Counter(); maxima={'cross':[0.,0.],'within':[0.,0.]}
    for (s,a),(t,b) in combinations(ds,2):
        one=best(a,b); two=best(b,a)
        if two[0]>one[0]: s,t=t,s; one=two
        if one[0]<.98:continue
        cat='cross' if s.day!=t.day else 'within'; n[cat]+=1
        xx,_=p.sf.read(str(root/(s.name+'.flac')),dtype='int32'); yy,_=p.sf.read(str(root/(t.name+'.flac')),dtype='int32')
        v=adjudicate(xx,yy,one[1]*600,one[2]*600)
        positives[cat]+=int(min(v)>=.99)
        if min(v)>min(maxima[cat]): maxima[cat]=list(v)
    for c in ['cross','within']:print(c,'flagged tested',n[c],'waveform confirmed',positives[c],'best two region',tuple(round(v,6) for v in maxima[c]),flush=True)
if __name__=='__main__':main()
