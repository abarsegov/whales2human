"""S123 independent checks using adaptive integrals and direct event partitions."""
from pathlib import Path
from math import comb,log,log10,sqrt
from decimal import Decimal
from fractions import Fraction
import sys,time
import numpy as np
from scipy.integrate import quad,quad_vec
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
from s119_verify import fun

PRIOR='b2b630c88ad38e8cb71c2e709c8ef1cb896415aa7b43a3ca8be328aaba18aa0d'


def kl(p,q):
    return p*np.log(p/q)+(1-p)*np.log((1-p)/(1-q))


def independent_information():
    # Incorporate sqrt(.8) in the unnormalized moments. Sum gap lengths
    # analytically before accumulating orders of the log series.
    def geometric(t):
        return (29-30*t+t**30)/(1-t)**2
    def edge(x,y):
        prob=.5+.4*fun(x)*fun(y)
        return kl(.9,prob)
    rows=iter(old.get('s123-information.csv'))
    n=np.arange(1,641)
    mult=np.where(n%2==0,1.,-.8)
    for us in [0,125,250,1000]:
        c=us/5000
        upper=quad_vec(lambda m:(sqrt(.8)*fun(m))**n,c,1.,epsabs=1e-12,epsrel=1e-12)[0]
        lower=quad_vec(lambda m:(.8*fun(m)**2)**n,0.,c,epsabs=1e-12,epsrel=1e-12)[0]
        term=upper**2/n
        norm=sum((30-k)*kl((1+.8**k)/2,.5)*c**(k-1)*(1-c)**2 for k in range(1,30))
        estimate=norm+np.dot(term*mult,geometric(np.where(n%2==0,lower,.8*lower)))
        direct=29*quad(lambda x:quad(lambda y:edge(x,y),c,1,epsabs=1e-12)[0],
                       c,1,epsabs=1e-12)[0]
        if not us:
            baseline=direct
        item=next(rows)
        remainder=float(item.pop('tail_bound'))
        assert 0<remainder<1e-12 and 29*.93**513/(513*(1-.93))<1e-12
        assert 0<estimate<=baseline+1e-10 and estimate>=direct-1e-10
        old.verify(item,cut_us=us,erased=c,adjacent=direct,bridged=estimate-direct,
                   nats=estimate,retained=estimate/baseline)
    assert next(rows,None) is None


def tail(n,r):
    num=sum(comb(n,j) for j in range(n+1) if abs(2*j-n)>=abs(2*r-n))
    den=2**n
    return format(Decimal(num)/den,'.12e'),log10(num)-n*log10(2),num*80<=den


def measurement(p):
    y,ids=old.verify_paths(p)
    h=np.load(P/'s122-ranks.npy',allow_pickle=False)
    oldr=np.load(P/'s121-ranks.npy',allow_pickle=False)
    signals={}
    for a,num in zip(['H1','H2','E2','L2','B2','D2'],h):
        signals[a]=num[ids]
    signals['U']=oldr[3,0][ids]
    signals['T']=oldr[4,0][ids]
    signals['Y']=y[:,:,None,:]
    signals['M']=abs(y[:,:,None,:])-2500
    signals['P']=signals['H2']
    signals['all']=np.concatenate([signals[a] for a in ('H2','E2','L2')],axis=2)
    prev=iter(old.get('s122-signs.csv'))
    answers={}
    for a,scores in signals.items():
        sign=np.sign(scores)
        first=sign[:,:,0]
        v=np.where((sign==first[:,:,None,:]).all(2),first,0.)
        val=v[:,3]*y[:,3]
        f=int(np.count_nonzero(val>0))
        r=int(np.count_nonzero(val<0))
        prior=next(prev)
        assert prior['arm']==a and int(prior['forward'])==f and int(prior['reverse'])==r
        assert int(prior['orientation'])==(1 if f>=r else -1)
        answers[a]=v*np.sign(y)*int(prior['orientation'])
    assert next(prev,None) is None
    return y,answers


def ranges(y,answers):
    m=abs(y[:,3]).ravel()
    rows=iter(old.get('s123-ranges.csv'))
    prefix={}
    for a,results in answers.items():
        flags=[]
        d=results[:,3].ravel()
        groups=np.digitize(m,[125,250,1000],right=True)
        bins=[('prefix',0,r,d[groups<=i]) for i,r in enumerate([125,250,1000])]
        bins.extend(('bin',l,r,d[groups==i]) for i,(l,r) in
                    enumerate([(0,125),(125,250),(250,1000),(1000,5000)]))
        bins.append(('all',0,5000,d))
        for j,(mode,l,r,data) in enumerate(bins):
            size=len(data)
            used=int(np.count_nonzero(data))
            correct=int(np.sum(data>0))
            prob,lp,ok=tail(used,correct)
            passed=bool(used/size>=.6 and correct>=.6*used and ok)
            old.verify(next(rows),arm=a,scope=mode,lo_us=l,hi_us=r,total=size,correct=correct,
                       wrong=used-correct,unanswered=size-used,coverage=used/size,
                       accuracy=correct/used if used else None,net=float(np.mean(data)),
                       p=prob,log10p=lp,passed=int(passed))
            if j<3:
                flags.append(passed)
        prefix[a]=flags
    assert next(rows,None) is None
    return prefix


def contrasts(y,answers):
    draws=iter(old.get('s123-draws.csv'))
    rows=iter(old.get('s123-contrast.csv'))
    for a in ['U','all']:
        diff=[]
        for d in range(24):
            q=slice(2*d,2*d+2)
            keep=abs(y[q,3])<=1000
            data=answers[a][q,3]
            n=int(keep.sum())
            close=Fraction(int(data[keep].sum()),n)
            far=Fraction(int(data[~keep].sum()),60-n)
            delta=far-close
            diff.append(delta)
            old.verify(next(draws),arm=a,draw=d,near_n=n,far_n=60-n,near=float(close),
                       far=float(far),diff=float(delta))
        wins=sum(v>0 for v in diff)
        losses=sum(v<0 for v in diff)
        median=float(sum(sorted(diff)[11:13])/2)
        # Ties count toward n but neither directional count. If both counts are
        # below n/2, the doubled upper tail must saturate at one.
        p,lg,valid=tail(24,max(wins,losses,12))
        decision=valid and wins>losses and median>=.20
        old.verify(next(rows),arm=a,better=wins,worse=losses,ties=24-wins-losses,median=median,
                   p=p,log10p=lg,passed=int(decision))
    assert next(rows,None) is None and next(draws,None) is None
    return decision


def check_edges(y,answers):
    rows=iter(old.get('s123-edges.csv'))
    for j,c in [(0,'G'),(2,'S'),(3,'I')]:
        mag=fun(abs(y[:,j])/5000)
        for a in ('all','H2','U'):
            table={1:[],0:[],-1:[]}
            for path,scores in zip(mag,answers[a][:,j]):
                for i in range(29):
                    prob=.5+.4*path[i]*path[i+1]
                    table[scores[i]*scores[i+1]].append(.9*log(.9/prob)+.1*log(.1/(1-prob)))
            total=sum(map(sum,table.values()))
            data={}
            for k,name in [(1,'correct'),(-1,'wrong'),(0,'missing')]:
                data[name]=len(table[k])
                data[name+'_share']=sum(table[k])/total
            old.verify(next(rows),arm=a,law=c,total=1392,weight=total,**data)
    assert next(rows,None) is None


def main():
    tic=time.process_time()
    old.check_files()
    view=old.read('s123-ledger.json')
    assert view['prior']==old.sha('s122-ledger.json')==PRIOR
    prior=old.read('s122-ledger.json')
    assert prior['lock']==old.sha('s122-lock.json')
    spec=old.read('s122-lock.json')
    assert spec['previous']==old.sha('s121-ledger.json')
    assert old.read('s121-ledger.json')['lock']==old.sha('s121-lock.json')
    assert old.read('s121-lock.json')['ranks']==old.sha('s121-ranks.npy')
    assert len(view['outputs'])==6 and set(view['code'])=={
           's123-plan.md','s123_score.py','s123_info.py','s123_examples.py'}
    for n,h in {**view['code'],**view['outputs'],**spec['files'],**prior['outputs']}.items():
        assert old.sha(n)==h,n
    independent_information()
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        y,answers=measurement(p)
    prefix=ranges(y,answers)
    gain=contrasts(y,answers)
    check_edges(y,answers)
    controls=all(prefix['Y']) and all(prefix['U']) and not any(prefix['T']) and not any(prefix['M'])
    assert old.read('s123-gates.json')==dict(controls=controls,prefixes=prefix,
           near=[controls and t for t in prefix['all']],outer_gain=controls and gain,
           temporal_claim=False,unit_claim=False)
    assert old.MAXERR<=1e-8
    print('PASS S123 adaptive and direct integrals, all ranges, contrasts, edges and gates. Worst',
          old.MAXERR,'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
