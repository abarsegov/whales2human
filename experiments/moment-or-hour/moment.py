"""Are whales that hunt at the same moment more alike than whales of the same hour? See plan.md.

    python3 moment.py supply | power | score"""
import csv, gzip, sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
APART,TOGETHER,LAGS=60.0,1/60,(1/6,2.0)      # degrees, h heard at once, h between the middles of two tracks of different recordings
def load():
    R=list(csv.DictReader(gzip.open(HERE/"whales.csv.gz","rt")))
    d={k:np.array([r[k] for r in R]) for k in ("recorder","recording")}
    d.update({k:np.array([float(r[k]) for r in R]) for k in ("start","end","bearing","pace","noise","loud")})
    d["mid"]=(d["start"]+d["end"])/2; d["day"]=np.array([f"{u} {int(t//24)}" for u,t in zip(d["recorder"],d["mid"])]); return d
def usual(d,y,days=1e9):
    z=np.empty(len(y))
    for u in np.unique(d["recorder"]):
        k=np.flatnonzero(d["recorder"]==u); z[k]=y[k]-y[k].mean()
    return z
def pairs(d,apart=APART,lags=LAGS):
    I=[];J=[];L=[];O=[]
    for u in np.unique(d["recorder"]):
        k=np.flatnonzero(d["recorder"]==u); k=k[np.argsort(d["mid"][k])]; m=d["mid"][k]
        for a in range(len(k)):
            b=np.arange(a+1,np.searchsorted(m,m[a]+lags[1],"right"))
            if not len(b): continue
            i,j=k[a],k[b]; g=abs((d["bearing"][j]-d["bearing"][i]+180)%360-180)
            same=d["recording"][j]==d["recording"][i]
            once=same&(np.minimum(d["end"][j],d["end"][i])-np.maximum(d["start"][j],d["start"][i])>=TOGETHER-1e-9)
            lag=m[b]-m[a]; ok=(g>=apart)&(once|(~same&(lag>=lags[0])))
            I+=[i]*ok.sum(); J+=list(j[ok]); L+=list(np.where(once,0,lag)[ok]); O+=list(once[ok])
    return np.array(I),np.array(J),np.array(L),np.array(O)
class Test:
    def __init__(s,d,apart=APART,lags=LAGS):
        s.i,s.j,s.lag,s.once=pairs(d,apart,lags); n=len(d["mid"]); s.w=np.empty(len(s.i))
        for m in (s.once,~s.once):                       # a pair weighs 1/sqrt(pairs of the one x pairs of the other), at once and later apart
            c=np.bincount(np.r_[s.i[m],s.j[m]],minlength=n); s.w[m]=1/np.sqrt(c[s.i[m]]*c[s.j[m]])
        s.names,s.day=np.unique(d["day"][s.i],return_inverse=True); s.X=np.c_[np.ones(len(s.i)),s.lag,s.once]
        G=(s.X[:,:,None]*s.X[:,None])*s.w[:,None,None]; s.G=np.stack([np.bincount(s.day,G[:,a,b],len(s.names)) for a in range(3) for b in range(3)],1).reshape(-1,3,3)
    def sums(s,z):
        p=z[s.i]*z[s.j]; q=(z[s.i]**2+z[s.j]**2)/2
        v=np.stack([np.bincount(s.day,s.w*p*s.X[:,a],len(s.names)) for a in range(3)],1); return v,np.bincount(s.day,s.w*q,len(s.names)),np.bincount(s.day,s.w,len(s.names))
    def fit(s,z,reps=0,seed=0):
        """likeness of the hour (at lag 0), its change per hour, and what the moment adds"""
        v,q,w=s.sums(z); f=lambda D:(np.linalg.solve(np.tensordot(D,s.G,1),(D@v)[...,None])[...,0])/((D@q)/(D@w))[...,None]
        b=f(np.ones((1,len(q))))[0]
        if not reps: return b
        r=np.random.default_rng(seed); n=len(q); D=np.array([np.bincount(r.integers(n,size=n),minlength=n) for _ in range(reps)],float); return b,f(D)
    def bins(s,z,edges=(1/6,.5,.83,1.17,1.5,2.01)):
        p=s.w*z[s.i]*z[s.j]; q=s.w*(z[s.i]**2+z[s.j]**2)/2; o=[("at once",s.once)]+[(f"{60*a:.0f}-{60*b:.0f} min",~s.once&(s.lag>=a)&(s.lag<b)) for a,b in zip(edges[:-1],edges[1:])]
        return [(n,p[m].sum()/q[m].sum(),m.sum(),len(set(s.day[m]))) for n,m in o]
if __name__=="__main__":
    d=load(); T=Test(d)
    if sys.argv[1]=="score":
        z=usual(d,d["pace"]); say=lambda n,t,y,reps=4000: (lambda r: print(f"{n:58s} {r[0][2]:+.3f} ({np.percentile(r[1][:,2],2.5):+.3f} to {np.percentile(r[1][:,2],97.5):+.3f})   hour {r[0][0]:+.2f}, change {r[0][1]:+.3f} an hour, {t.once.sum()} and {(~t.once).sum()} pairs"))(t.fit(y,reps))
        say("MAIN  what the moment adds",T,z)
        print("Likeness by time apart:"); [print(f"  {n:14s} {v:+.3f}  {k} pairs on {c} days") for n,v,k,c in T.bins(z)]
        print("Without a vote")
        for a in (15,30,90,120): say(f"  directions {a} degrees apart or more",Test(d,a),z)
        say("  other recordings within an hour only",Test(d,lags=(1/6,1.0)),z); say("  other recordings half an hour to two hours away",Test(d,lags=(.5,2.0)),z)
        y=d["pace"].copy()
        for u in np.unique(d["recorder"]):
            k=d["recorder"]==u
            if k.sum()>30: A=np.c_[np.ones(k.sum()),d["noise"][k],d["loud"][k]]; y[k]-=A@np.linalg.lstsq(A,y[k],rcond=None)[0]
        say("  noise and loudness taken out",T,usual(d,y))
        U=np.array([u[:4] for u in d["recorder"]]); O=lambda m: {k:v[m] for k,v in d.items()}
        for n,m in (("Off Virginia to Florida",~np.char.startswith(U,"aeon")&(U!="wilAMAR371")),("Blake Escarpment",np.char.startswith(U,"ble")),("Gulf of Maine and its entrance",np.char.startswith(U,"aeon"))): q=O(m); say("  "+n,Test(q),usual(q,q["pace"]))
        k=np.argsort(-np.bincount(T.day[T.once],T.w[T.once],len(T.names)))[:3]; m=~np.isin(d["day"],T.names[k]); q=O(m); say("  without the three heaviest days",Test(q),usual(q,q["pace"]))
    if sys.argv[1]=="supply":
        for ap in (15,30,60,90):
            t=Test(d,ap); k=t.once; print(ap,"degrees: at once",k.sum(),"pairs",len(set(t.day[k])),"days",len(set(t.i[k])|set(t.j[k])),"whales; other recordings",(~k).sum(),"pairs",len(set(t.day[~k])),"days; both kinds",len(set(t.day[k])&set(t.day[~k])),"days; heaviest day",round((np.bincount(t.day[k],t.w[k])/t.w[k].sum()).max(),3))
        print(np.histogram(T.lag[~T.once]*60,np.arange(0,130,10)))
    if sys.argv[1]=="power":
        # paces drawn anew for these whales: a share for the day, one that fades within hours, one of the moment, the rest their own
        _,rec=np.unique(d["recording"],return_inverse=True); _,day=np.unique(d["day"],return_inverse=True); rng=np.random.default_rng(7); n=len(rec)
        order=np.lexsort((d["mid"],d["recorder"])); u=np.r_[True,d["recorder"][order][1:]!=d["recorder"][order][:-1]]; dt=np.r_[1e9,np.diff(d["mid"][order])]; dt[u]=1e9
        def ou(tau):
            x=np.empty(n); e=rng.normal(size=n); a=np.exp(-np.maximum(dt,0)/tau)
            for q in range(n): x[order[q]]=e[q]*np.sqrt(1-a[q]**2)+(a[q]*x[order[q-1]] if q else 0)
            return x
        for dayshare,hour,tau in ((.2,.15,2.0),(.2,.15,.5),(.1,.3,1.0)):
            for m in (0,.03,.05,.08,.12):
                H=[]
                for _ in range(200):
                    z=np.sqrt(dayshare)*rng.normal(size=day.max()+1)[day]+np.sqrt(hour)*ou(tau)+np.sqrt(m)*rng.normal(size=rec.max()+1)[rec]+np.sqrt(1-dayshare-hour-m)*rng.normal(size=n)
                    b,B=T.fit(usual(d,z),200,0); lo,hi=np.percentile(B[:,2],[2.5,97.5]); H.append((b[2],lo,hi,b[0],b[1]))
                H=np.array(H); print(f"day {dayshare} hour {hour} fading in {tau} h, moment {m:.2f}: found {H[:,0].mean():+.3f} sd {H[:,0].std():.3f}, above 0 in {(H[:,1]>0).mean():.0%}, below 0 in {(H[:,2]<0).mean():.0%}, upper end in the middle {np.median(H[:,2]):+.3f}, holds the truth {((H[:,1]<=m)&(H[:,2]>=m)).mean():.0%}, hour {H[:,3].mean():+.2f} {H[:,4].mean():+.3f}/h",flush=True)
