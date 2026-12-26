"""Family-specific calibration and planned group omissions."""
import json
from pathlib import Path
import numpy as np

D=Path(__file__).resolve().parent


def wilson(k,n):
    p = k/n
    z = 1.959963984540054
    u = 1+z*z/n
    c = (p+z*z/(2*n))/u
    w = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/u
    return c-w,c+w


def load(stage,family):
    rows=[json.loads(x) for x in (D/(stage+'.jsonl')).read_text().splitlines()]
    expected = {'cal':199,'null':120}.get(stage,180)
    assert len(rows)==expected*2
    g=[r for r in rows if r['family']==family]
    assert len(g)==expected and len(set((r['level'],r['i']) for r in g))==expected
    return g


def score(rows,key):
    x=np.array([r['results'][key] for r in rows])
    return np.concatenate([x.mean(axis=1,keepdims=True),(x.sum(axis=1,keepdims=True)-x)/9],axis=1)


def rate(label,hit):
    count=hit.sum(0)
    n=len(hit)
    lo,hi=wilson(count[0],n)
    print(label,f"{count[0]}/{n} [{lo:.3f},{hi:.3f}] drop {min(count[1:])}..{max(count[1:])}")


def summary(stage):
    for f in 'AB':
        k=score(load('cal',f),'K')
        t=np.sort(k,axis=0)[-3]
        if stage=='cal':
            print(f,'cutoffs',t[0].round(7),'distinct',*[len(np.unique(r)) for r in k[:,0].T])
            continue
        pool=load(stage,f)
        if stage=='null':
            h=score(pool,'N')>t
            print(f,'D C L',h[:,0].sum(0),'mean retained',np.mean([r['n'] for r in pool]))
            rate(f+' any',h.any(axis=2))
            continue
        for j in (1,2,3):
            name=f+stage+str(j)
            rows=[r for r in pool if r['level']==j]
            h=score(rows,stage)>t
            print(name,'D C L',h[:,0].sum(0))
            if stage in 'DC':
                i=int(stage=='C')
                yes=h[:,:,i] & ~h[:,:,1-i]
                rate(name+' alone',yes)
                rate(name+' wrong',h[:,:,1-i])
            if stage=='D':
                z=np.array([r['results']['local'] for r in rows])
                mask=(z[:,:,2]>0).astype(int)
                x=z[:,:,:2]*mask[:,:,None]
                n=mask.sum(1)[:,None,None]
                assert n.min()>=2
                a=np.concatenate([x.sum(1,keepdims=True)/n,
                       (x.sum(1,keepdims=True)-x)/(n-mask[:,:,None])],axis=1)
                d=a[:,:,0]-a[:,:,1]
                print(name,'AUC p05,50,95',np.percentile(a[:,0,0],[5,50,95]).round(5),
                      'gap',round(np.median(a[:,0,1]),5),'difference',round(np.median(d[:,0]),5),
                      'eligibility',int(n.min()),round(np.median(z[:,:,2].sum(1)),2))
                loc=(a[:,:,0]>=.60)&(d>=.05)
                rate(name+' local',loc)
                rate(name+' joint',yes & loc)
            if stage=='L':
                hit=h[:,:,2]
                sham=score(rows,'S')>t
                rate(name+' hit',hit)
                rate(name+' sham',sham[:,:,2])
                print(name,'mean injected',round(np.mean([r['share'] for r in rows]),5),
                      'paired hit only/sham only',int((hit[:,0]&~sham[:,0,2]).sum()),
                      int((~hit[:,0]&sham[:,0,2]).sum()))
                if j==3:
                    rate(name+' reverse',(score(rows,'R')>t)[:,:,2])
