"""FL37. Minimum adverse retrieval count at the two locked score thresholds."""
from itertools import product
from math import fsum
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hidden_inputs import Panel,locked,weights

MODES=("all","represented","limited","single")


def margin(d,t,z):
    return (1-t)*(d.h-z)**2-(d.p-z)**2


def optimum(d,t,mode):
    yes=np.isfinite(d.y)
    values=margin(d,t,d.y)
    lo,hi=np.zeros(len(yes)),np.full(len(yes),1500.)
    if mode=="limited":
        lo=np.maximum(lo,d.h-178.)
        hi=np.minimum(hi,d.h+178.)
    targets=np.where(margin(d,t,lo)<=margin(d,t,hi),lo,hi)
    costs=margin(d,t,targets)
    base,steps=[],[]
    for j in sorted(set(d.file)):
        here=(d.file==j)
        obs=here & yes
        a,n=fsum(values[obs]),int(obs.sum())
        previous=a/n if n else 0.
        base.append(previous)
        if not n and mode=="represented":
            continue
        missing=np.flatnonzero(here & ~yes & (hi>=lo))
        ranked=missing[np.argsort(costs[missing],kind="stable")]
        if mode=="single":
            ranked=ranked[:1]
        gain=-np.inf
        for k,i in enumerate(ranked,start=1):
            a+=costs[i]
            new=a/(n+k)
            delta=new-previous
            if delta>=0:
                break
            assert delta>=gain-1e-8
            steps.append((delta,j,k,i))
            previous,gain=new,delta
    initial=fsum(base)
    trajectory=[initial]
    chosen=[]
    for delta,j,k,i in sorted(steps):
        if trajectory[-1]<=0:
            break
        trajectory.append(trajectory[-1]+delta)
        chosen.append(i)
    if trajectory[-1]>0:
        return None,None,None,None
    return len(chosen),trajectory[-2] if chosen else None,trajectory[-1],(chosen,targets)


def subset(d,mask):
    return Panel(*(a[mask] for a in d[:6]),d.names)


def direct(d,t,chosen,targets):
    y=d.y.copy()
    y[chosen]=targets[chosen]
    use=np.isfinite(y)
    w=weights(d.file[use])
    mse=[w @ (pred[use]-y[use])**2 for pred in (d.h,d.p)]
    return 1-mse[1]/mse[0],len(set(d.file[use]))*((1-t)*mse[0]-mse[1])


def score(d,t,mode,show=True):
    k,before,after,wit=optimum(d,t,mode)
    if k is None:
        if show:
            print(t,mode,"impossible")
        return None
    chosen,targets=wit
    s,g=direct(d,t,chosen,targets)
    assert abs(g-after)<1e-5 and s<=t+1e-11
    if k:
        prev,pg=direct(d,t,chosen[:-1],targets)
        assert abs(pg-before)<1e-5 and prev>t
    if show:
        files=set(d.file[chosen])
        new=files-set(d.file[np.isfinite(d.y)])
        z=targets[chosen]
        print(t,mode,k,len(files),len(new),int(sum(d.cold[chosen])),
              int(sum(z==0)),int(sum(z==1500)),int(sum((z>0)&(z<1500))),
              f"{before:.5f}" if k else "-",f"{after:.5f}",
              f"{prev:+.9f}" if k else "-",f"{s:+.9f}")
    return k

def synthetic():
    d=Panel(np.array([840.,600.,550.,350.,900.,650.,800.]),
            np.array([500.,650.,540.,450.,600.,680.,780.]),
            np.array([500.,np.nan,np.nan,420.,np.nan,np.nan,np.nan]),
            np.array([0,0,0,1,2,2,3]),np.zeros(7,bool),np.zeros(7,int),[])
    which=np.flatnonzero(np.isnan(d.y))
    measured=set(d.file[np.isfinite(d.y)])
    for mode,t in product(MODES,(0.,0.05)):
        best=np.inf
        for picks in product((None,0.,1500.),repeat=len(which)):
            y=d.y.copy()
            used=[]
            for i,target in zip(which,picks,strict=True):
                if target is None:
                    continue
                used.append(d.file[i])
                if mode=="limited":
                    target=np.clip(target,d.h[i]-178,d.h[i]+178)
                y[i]=target
            if mode=="represented" and set(used)-measured:
                continue
            if mode=="single" and len(used)>len(set(used)):
                continue
            mask=np.isfinite(y)
            w=weights(d.file[mask])
            if w @ margin(d,t,y)[mask]<=0:
                best=min(best,len(used))
        got=score(d,t,mode,False)
        assert got==(None if np.isinf(best) else best)
    print("synthetic 3^5 endpoint-or-omit choices, all modes and thresholds verified")


def main():
    synthetic()
    d=locked()
    print("t mode count files newFiles noBhistory zero 1500 interior priorMargin margin priorS S")
    for t in (0.,.05):
        for mode in MODES:
            score(d,t,mode)
    print("omit countToTie countToFive")
    for block in sorted(set(d.block)):
        a=subset(d,d.block!=block)
        print(block,*(score(a,t,"all",False) for t in (0.,.05)))


if __name__=="__main__":
    main()
