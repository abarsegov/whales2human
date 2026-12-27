"""development only, exploratory: lags between clean starts and ends of clicking of two whales followed at once, against whales shifted in time"""
import pickle,numpy as np,itertools
from near import box
from follow import turn
from datetime import datetime,timezone
W=pickle.load(open('whales.pkl','rb')); out=pickle.load(open('bouts.pkl','rb'))
span={n:(np.concatenate(w)[:,0].min()-300,np.concatenate(w)[:,0].max()+300) for n,w in enumerate(W)}
E={}
for n,k,t,first,base,still,cov,ln in out:
    if still<=3 and cov>.95 and first>=box.SNR+4: E.setdefault((n,k),[]).append(t)
E={k:np.array(v) for k,v in E.items()}; N=sorted({n for n,_ in E})
def run(t): return int(t//86400)
def score(ka,kb,win,rng,reps=2000):
    P=[]
    for a in N:
        for b in N:
            if a==b or (ka==kb and a>b): continue
            lo,hi=max(span[a][0],span[b][0]),min(span[a][1],span[b][1])
            if hi-lo<2400: continue
            x=E.get((a,ka),np.zeros(0)); y=E.get((b,kb),np.zeros(0)); x=x[(x>=lo)&(x<=hi)]; y=y[(y>=lo)&(y<=hi)]
            if len(x) and len(y): P.append((lo,hi,x,y))
    f=lambda sh:sum((abs(x[:,None]-(lo+(y-lo+s*(hi-lo))%(hi-lo)))<win).any(1).sum() for (lo,hi,x,y),s in zip(P,sh))
    real=f(np.zeros(len(P))); nul=np.array([f(rng.uniform(0,1,len(P))) for _ in range(reps)])
    return real,nul.mean(),nul.std(),(np.sum(nul>=real)+1)/(reps+1),len(P),sum(len(p[2]) for p in P),len({run(p[0]) for p in P})
rng=np.random.default_rng(1)
for ka,kb in (('start','start'),('end','end'),('start','end')):
    for win in (60,180,300): r=score(ka,kb,win,rng); print(f'{ka:5s} {kb:5s} within {win:3d} s: {r[0]:3d} against {r[1]:5.1f} +- {r[2]:.1f}, p {r[3]:.3f}; {r[4]} pairs of whales, {r[5]} events, {r[6]} dates')
