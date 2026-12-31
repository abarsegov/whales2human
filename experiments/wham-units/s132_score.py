"""S132 uniform subsets, exact count probabilities and full decision replay."""
from pathlib import Path
from itertools import combinations
import io,sys,time
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s132_core import (ROOT,read,source,support,law,baseline,keep,encode,tab,output,digest,
                       F,CODE,SOURCE,NAMES,R,SIM,EXACT)


def subset(rec,d,r,triangle):
    groups,edges,v=rec
    def select(stream,n,t):
        gen=np.random.default_rng([261231132,d,r,stream])
        return np.argsort(gen.random((R,n)),axis=1,kind='stable')[:,:t]
    if triangle:
        lookup=np.zeros((30,30,4,4),dtype=np.int64)
        for (i,j),m in zip(edges,v):
            lookup[i,j]=lookup[j,i]=m
        s=np.zeros((R,4,4),dtype=np.int64)
        for stream,group in enumerate(groups,1):
            a,b,c=np.asarray(group)[select(stream,len(group),3)].T
            s+=lookup[a,b]+lookup[b,c]+lookup[a,c]
        return s,6
    n=min(6,len(edges))
    return v[select(0,len(edges),n)].sum(axis=1),n


def samples(bank):
    # One unit is 1/120 of a draw, covering one or two records of one to six pairs.
    comp={}
    for name in SIM:
        draws,info=support(bank,name)
        comp[name]=(draws,info,np.zeros((R,2,4,4),np.int32),np.zeros((R,4,2),np.int16))
    for d in range(24):
        selected={}
        for r in range(2):
            rec=bank[d,r]
            if keep(rec,'P'):
                selected[r,False]=subset(rec,d,r,False)
            if keep(rec,'CT'):
                selected[r,True]=subset(rec,d,r,True)
        for name,(draws,info,half,wins) in comp.items():
            if d not in draws:
                continue
            x=np.zeros((R,4,4),dtype=np.int32)
            for r in draws[d]:
                row,n=selected[r,name=='CT']
                denom=n*len(draws[d])
                assert 120%denom==0
                x+=row.astype(np.int32)*(120//denom)
            half[:,int(d>=12)]+=x
            a,b,c,w=x.transpose(2,0,1)
            wins[:,:,0]+=(a>0)&(b>0)&(c>w)
            wins[:,:,1]+=(a<0)&(b<0)&(c<w)
    return comp


def grades(info,half,wins):
    a,b,c,w=half.transpose(3,0,1,2)
    checks=[]
    for j in [0,1]:
        v,u,cc,ww=(a,b,c,w) if not j else (-a,-b,w,c)
        good=(v>0)&(u>0)&(cc>ww)
        limit=120*info['draws']
        good=good.all(1)&(5*v.sum(1)>=limit)&(5*u.sum(1)>=limit)&(2*cc.sum(1)>=limit)
        checks.append(good&(wins[:,:,j]>=info['required'])&bool(info['eligible']))
    veto=(checks[0][:,2:]|checks[1][:,2:]).any(1)
    return veto,checks[0][:,:2]&~veto[:,None]


def interval(n):
    alpha=.01/12
    lo=float(beta.ppf(alpha,n,R-n+1)) if n else 0.
    hi=float(beta.isf(alpha,n+1,R-n)) if n<R else 1.
    return lo,hi


def main(check):
    start=time.process_time()
    archive=source()
    summaries=[]
    counts=[]
    probs=[]
    design=[]
    frequency={}
    for name in EXACT:
        bank=archive['B' if name=='B' else 'I']
        draws,info=support(bank,name)
        design.append(info)
        n=len(draws)
        if name not in SIM:
            ref,veto=baseline(bank,draws,info['eligible'])
        for k,method in enumerate('HU'):
            by,pmf,cc=law(bank,name,k,draws)
            low=sum(pmf[:3*n//4+1])
            high=sum(pmf[info['required']:])
            mean=sum(by.values())
            frequency[name,k]=(pmf,cc)
            state=None
            if name not in SIM:
                assert ref[k][0]==mean and abs(float(cc)-ref[k][1])<1e-12
                state=int(ref[k][2] and not veto)
                if k==0 and name in ('I','B'):
                    assert mean==dict(I=24,B=18)[name] and state==int(name=='I')
            summaries.append(dict(design=name,method=method,draws=n,mean_wins=float(mean),
                                expected_cc=float(cc),low_cut=3*n//4,low=float(low),required=info['required'],
                                count_pass=float(high),fixed_pass=state))
            for d,p in by.items():
                probs.append(dict(design=name,method=method,draw=d,numerator=p.numerator,
                                  denominator=p.denominator,probability=float(p)))
            for j,v in enumerate(pmf):
                counts.append(dict(design=name,method=method,k=j,probability=float(v)))
    assert frequency['I',0][1]==frequency['P',0][1]
    assert frequency['I',1][1]==frequency['P',1][1]
    assert frequency['C',0][1]==frequency['CP',0][1]
    assert frequency['C',1][1]==frequency['CP',1][1]
    sample_data=samples(archive['I'])
    rows=[]
    save={}
    for name,(by,info,halves,wins) in sample_data.items():
        veto,success=grades(info,halves,wins)
        save.update({name+'_halves':halves,name+'_wins':wins,name+'_veto':veto,name+'_success':success})
        for k,method in enumerate('HU'):
            w=wins[:,k,0]
            observed=np.bincount(w,minlength=info['draws']+1)
            predicted=np.array(list(map(float,frequency[name,k][0])))
            diff=float(np.max(abs(observed.cumsum()/R-predicted.cumsum())))
            assert diff<=.025
            take=int(success[:,k].sum())
            lo,hi=interval(take)
            rows.append(dict(design=name,method=method,panels=R,low=int((4*w<=3*info['draws']).sum()),
                    count_pass=int((w>=info['required']).sum()),veto=int(veto.sum()),full=take,
                    rate=take/R,lower=lo,upper=hi,cdf_error=diff))
    p=sum(frequency['P',0][0][:19])
    assert len(frequency['P',0][0])==25
    gates=dict(primary_numerator=str(p.numerator),primary_denominator=str(p.denominator),
               frequent=p>=F(1,20),new_observations=False,units=False)
    out={f's132-{n}.csv':tab(rows0) for n,rows0 in [('support',design),('exact',summaries),
           ('draws',probs),('counts',counts),('replay',rows)]}
    out['s132-gates.json']=encode(gates)
    blob=io.BytesIO()
    np.savez_compressed(blob,**save)
    out['s132-panels.npz']=blob.getvalue()
    for key,data in out.items():
        output(key,data,check)
    ledger=dict(prior=SOURCE,code={k:digest(k) for k in CODE},outputs={k:digest(k) for k in out})
    output('s132-ledger.json',encode(ledger),check)
    print('PASS S132 evaluation',digest('s132-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
