"""S114 alternate score-only detector, scalar root finding, independent arithmetic."""
from pathlib import Path
import sys,math,time
from collections import defaultdict
import numpy as np
from scipy.optimize import brentq
from scipy.special import erfc
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old


def audit(a,draws=None,name=None):
    assert a.shape==(48,30,2)
    pooled=a[:24].flatten()
    pos=[239,240,719,720,1199,1200]
    c=np.partition(pooled,pos)[pos].reshape(3,2).mean(1)
    s=a[24:]
    labels=np.digitize(s,[.5*(x+y) for x,y in zip(c,c[1:])])
    hits=(labels[:,:,0]==labels[:,:,1]).sum(-1).tolist()
    minima=[min(np.bincount(u,minlength=3).min() for u in pair.T) for pair in labels]
    success=0
    for t in range(0,24,2):
        ok=int(min(hits[t:t+2])>=24 and min(minima[t:t+2])>=3)
        success+=ok
        if draws is not None:
            old.verify(next(draws),arm=name,draw=12+t//2,agree0=hits[t],agree1=hits[t+1],
                       min0=minima[t],min1=minima[t+1],passed=ok)
    rec=dict(a0=c[0],a1=c[1],a2=c[2],agreements=sum(hits),draws=success,recurrence=int(success>=9))
    votes=[]
    for g,(x,y) in enumerate(zip(c,c[1:])):
        lo,hi=np.linspace(x,y,9)[[0,1,3,5,7,8]].reshape(3,2).T
        for j in range(2):
            values=np.sort(s[:,:,j].ravel())
            counts=values.searchsorted(hi,'right')-values.searchsorted(lo,'left')
            for m,n in zip('LVR',counts):
                rec[m+str(j)+str(g)]=int(n)
            left,v,right=counts
            votes.append(min(left,right)>9 and left+right>=v*2)
    rec.update(valleys=int(all(votes)),fire=int(all(votes) and success>=9))
    return rec,labels


def quantile(u):
    # Stable symmetric tail CDF and an independent scalar solver.
    den=.144*math.sqrt(2.)
    def tail(x):
        return sum(math.erfc((mu-x)/den) for mu in (-1.,0.,1.))/6
    def solve(y):
        p=min(y,1-y)
        root=brentq(lambda x:tail(x)-p,-4.,.5,xtol=1.e-14)
        return root if y<.5 else -root
    q=np.array([solve(float(v)) for v in u.ravel()]).reshape(u.shape)
    assert np.max(abs(sum(erfc((mu-q)/den) for mu in (-1,0,1))/6-u))<=1.e-12
    return q


def verify_panel(i,table,store):
    def draw(n):
        return np.random.Generator(np.random.PCG64((261231114,i,n)))
    u=draw(0).uniform(size=1440).reshape(48,30)
    a,b,c,d,g,e,f,h=[draw(n).standard_normal(1440).reshape(48,30) for n in range(1,9)]
    k=np.digitize(u,[1/3,2/3])
    bases={'P':k-1.,'Q':quantile(u),'J':(np.tanh(36*u-12)+np.tanh(36*u-24))*.5,
           'L':(2*u-1)*math.sqrt(2),'G':g*math.sqrt(2/3),'N':None}
    def cost(delta):
        return np.dot(delta[24:].ravel(),delta[24:].ravel())/1440
    for name,signal in bases.items():
        coef=0 if name=='Q' else .144
        if signal is None:
            obs=np.stack((c,d),axis=2)
        else:
            z=signal+coef*a+.108*b
            obs=np.dstack((z+c/10,z+d/10))
        scaled=(obs-obs.mean(axis=1,keepdims=True))/obs.std(axis=1,keepdims=True)
        row,labels=audit(scaled)
        same=fresh=above=correct=None
        if name=='P':
            correct=sum(int((labels[:,:,j]==k[24:]).sum()) for j in (0,1))
        if name in 'PQJL':
            same=cost((c-d)*.1)
            fresh=cost(coef*(a-e)+.108*(b-f)+.1*(c-h))
            above=int(fresh>.032032)
        row.update(panel=i,arm=name,shift=same,fresh=fresh,above=above,correct=correct)
        old.verify(next(table),**row)
        store[name].append(row)


def summarize(store):
    table=iter(old.get('s114-summary.csv'))
    z=1.959963984540054
    stats={}
    def average(name):
        return math.fsum(r[name] for r in rows)/256
    for key,rows in store.items():
        assert len(rows)==256
        row=dict(arm=key,panels=256,agreement=average('agreements')/720)
        for field in ['recurrence','valleys','fire']:
            count=sum(v[field] for v in rows)
            # Roots of (n*p - count)^2 = z^2*n*p*(1-p).
            x,y,w=256*(256+z*z),-256*(2*count+z*z),count*count
            delta=math.sqrt(max(0.,y*y-4*x*w))
            row[field]=count
            row[field+'_rate']=count/256
            row[field+'_lo']=(-y-delta)/(2*x)
            row[field+'_hi']=(-y+delta)/(2*x)
        for m in ('above','shift','fresh','correct'):
            row[m]=None if rows[0][m] is None else average(m)/(1440 if m=='correct' else 1)
        old.verify(next(table),**row)
        stats[key]=row
    assert next(table,None) is None
    pos=stats['P']['fire']>=205
    neg=max(stats[k]['fire'] for k in 'QJLGN')<=12
    fresh=stats['Q']['above']<=.05 and min(stats[k]['above'] for k in 'PJL')>=.95
    assert dict(empirical_screen=pos and neg,fresh_check=fresh,identical_score_laws=True,
                allow_unit_claim=False,previous_stops=True)==old.read('s114-gates.json')


def main():
    start=time.process_time()
    old.check_files()
    ledger=old.read('s114-ledger.json')
    assert old.sha('s112-lock.json')==ledger['lock']
    assert len(ledger['code'])==4 and len(ledger['outputs'])==5
    for n,h in {**ledger['code'],**ledger['outputs']}.items():
        assert old.sha(n)==h
    rows=iter(old.get('s114-observed.csv'))
    draws=iter(old.get('s114-draws.csv'))
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        _,paths=old.verify_paths(p)
        for arm in 'HBDUT':
            scores=p[arm][paths[:,3]].swapaxes(1,2)
            row,_=audit(scores,draws,arm)
            old.verify(next(rows),arm=arm,**row)
    assert next(rows,None) is None and next(draws,None) is None
    panels=iter(old.get('s114-panels.csv'))
    store=defaultdict(list)
    for i in range(256):
        verify_panel(i,panels,store)
    assert next(panels,None) is None
    summarize(store)
    elapsed=time.process_time()-start
    assert old.MAXERR<=1.e-8 and elapsed<800
    print('PASS S114 scalar inversion, 1536 panels, 60 observed draws, intervals and decisions.',
          'Worst',old.MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
