"""Predeclared S113 magnitude transfer and conditional ordering. No fitting."""
import sys,time,math
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,sources,encode,tab,output,digest,read
from s112_score import data

ARMS='HBDUTMLK'
SIDES=('++','+-','-+','--')
LOCK='1e5344ff0edbebf98228d1acca691b117099a914007e9f251d5899d967c2addf'
LEDGER='ab097dd6a588f502b3debb6541d16e447d70cd683ddabc4e9fa7de5db78f1714'
CODE=('s113-plan.md','s113_score.py','s113_examples.py')
N=4095


def inputs():
    assert digest('s112-lock.json')==LOCK and digest('s112-ledger.json')==LEDGER
    lock=read('s112-lock.json')
    assert sources(False)==(lock['files'],lock['bulk'])
    assert digest('s112-blind.npz')==lock['projections']
    for n,h in read('s112-ledger.json')['outputs'].items():
        assert digest(n)==h
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as f:
        y,s,noise=data(f)
    assert len(noise)==288 and not any(r['eligible'] for r in noise)
    y=y[:,:,3].reshape(48,30)
    v=np.stack([s[a][:,:,3].reshape(48,30,2) for a in ARMS[:5]],axis=1)
    assert np.isfinite(y).all() and np.isfinite(v).all()
    return y,v


def comparisons(y,values):
    m=abs(y)
    assert np.all(m>0) and len(np.unique(m))==len(y) and m.max()<=5000
    k=np.minimum(2,np.floor(3*m/5000)).astype(int)
    i,j=np.triu_indices(len(y),1)
    # Fix the pair orientation once, before any permutation.
    h,l=np.where(m[i]>m[j],i,j),np.where(m[i]>m[j],j,i)
    g=m[h]-m[l]
    sides=(y[h]<0)*2+(y[l]<0).astype(int)
    d=values[:,h]-values[:,l]
    tie=(np.abs(d)<=1.e-9).any(-1)
    z=(d>1.e-9).all(-1).astype(int)-(d< -1.e-9).all(-1).astype(int)
    assert not np.any(tie & (z!=0))
    return h,l,g,k,sides,z,tie


def strata(g,sides,z,tie):
    narm=len(z)
    counts=np.empty((2,4,narm,5),int)
    for b,mask in enumerate((g>1000,g<=250)):
        for s in range(4):
            take=mask & (sides==s)
            n=take.sum()
            c=(z[:,take]==1).sum(-1)
            r=(z[:,take]==-1).sum(-1)
            t=tie[:,take].sum(-1)
            counts[b,s]=np.column_stack((np.full(narm,n),c,r,t,n-c-r-t))
    assert counts.min()>=0 and (counts[0,:,:,0]>0).all()
    broad=counts[0]
    bound=(broad[:,:,1:3]/broad[:,:,:1]).min(0)
    return counts,bound


def conditional(h,l,k,sides,z,test,path):
    same=(sides==0)|(sides==3)
    mask=same if test==0 else same & (k[h]==k[l])
    pos=mask & (sides==0)
    neg=mask & (sides==3)
    n1,n2=int(pos.sum()),int(neg.sum())
    assert min(n1,n2)>0
    # Each sign gets one half of this path's weight.
    weights=np.where(pos[mask],.5/n1,.5/n2)
    w=(z[:,mask]*weights).T
    observed=w.sum(axis=0)
    keys=np.random.PCG64((261231113,test,path)).random_raw((N,30))
    ordered=np.sort(keys,axis=1)
    assert (ordered[:,1:]>ordered[:,:-1]).all()
    # Within groups, comparisons of random ranks equal the comparisons
    # of the magnitudes reassigned in that order.
    sign=np.where(keys[:,h[mask]]>keys[:,l[mask]],1.,-1.)
    return observed,sign@w,(n1,n2)


def contact(a,b):
    return (a*b).sum(-1)


def endpoints(bound,effects,null):
    by=bound.reshape(24,2,len(ARMS),2)
    q=contact(by[:,0],by[:,1])
    i,j=np.triu_indices(48,1)
    keep=i//2!=j//2
    assert keep.sum()==1104
    cross=contact(bound[i[keep]],bound[j[keep]]).mean(0)
    obs=effects.reshape(24,2,2,len(ARMS)).mean(1)
    means=obs.mean(0)
    leave=(obs.sum(0)-obs)/23
    exc=(abs(null/48)>=abs(means[:,None,:])-1.e-12).sum(1)
    return q,cross,obs,means,leave,exc


def decide(rows):
    s={r['arm']:r for r in rows}
    assert all(abs(s[a][t]-expected)<1.e-10 for a,t,expected in
               [('M','A',1),('M','F',1),('K','F',0),('L','A',0),('L','F',0)])
    controls=s['M']['broad']==1 and all(s[a]['broad']==0 for a in 'LTU')
    assert controls
    flag={t:bool(s['H'][t+'_p']<=.0125 and s['T'][t+'_p']>.0125) for t in 'AF'}
    return dict(controls=controls,broad=bool(s['H']['broad']),directional=flag['A'],
                within_intervals=flag['F'],prior_stops_retained=True)


def main(check):
    start=time.process_time()
    y,v=inputs()
    n=len(ARMS)
    eff=np.zeros((48,2,n))
    bound=np.zeros((48,n,2))
    counts=np.zeros((48,2,4,n,5),int)
    null=np.zeros((2,N,n))
    paths=[]
    details=[]
    for p in range(48):
        m=abs(y[p])
        fixture=np.stack((m,y[p],np.minimum(2,np.floor(3*m/5000))))
        values=np.concatenate((v[p],np.repeat(fixture[:,:,None],2,axis=2)))
        h,l,g,k,sides,z,tie=comparisons(y[p],values)
        counts[p],bound[p]=strata(g,sides,z,tie)
        den=[]
        for t in range(2):
            eff[p,t],a,sizes=conditional(h,l,k,sides,z,t,p)
            null[t]+=a
            den.extend(sizes)
        for i,arm in enumerate(ARMS):
            line=dict(draw=p//2,render=p%2,arm=arm,C=bound[p,i,0],R=bound[p,i,1],
                      A=eff[p,0,i],F=eff[p,1,i])
            line.update(zip(('Apos','Aneg','Fpos','Fneg'),den))
            paths.append(line)
            for b,band in enumerate(('broad','near')):
                for u,side in enumerate(SIDES):
                    row=dict(draw=p//2,render=p%2,arm=arm,band=band,signs=side)
                    row.update(zip(('n','C','R','ties','changes'),counts[p,b,u,i]))
                    details.append(row)
    q,x,obs,means,leave,exc=endpoints(bound,eff,null)
    rows=[]
    draws=[]
    for i,arm in enumerate(ARMS):
        hits=int((q[:,i]>=.64).sum())
        row=dict(arm=arm,Qmedian=np.median(q[:,i]),successes=hits,X=x[i])
        for t,label in enumerate('AF'):
            row[label]=means[t,i]
            row[label+'_low']=leave[:,t,i].min()
            row[label+'_high']=leave[:,t,i].max()
            row[label+'_exceed']=int(exc[t,i])
            row[label+'_p']=(1+int(exc[t,i]))/(N+1)
        row['broad']=int(hits>=18 and x[i]>=.64 and row['A_p']<=.0125)
        for b,prefix in enumerate(('wide','near')):
            a=counts[:,b,:,i,:]
            for suffix,val in zip(('n','C','R','ties','changes'),a.sum((0,1))):
                row[prefix+'_'+suffix]=int(val)
            row[prefix+'_min']=int(a[:,:,0].min())
            row[prefix+'_empty']=int((a[:,:,0]==0).sum())
        rows.append(row)
        for d in range(24):
            draws.append(dict(arm=arm,draw=d,Q=q[d,i],A=obs[d,0,i],F=obs[d,1,i]))
    files={'s113-gates.json':encode(decide(rows))}
    for name,items in [('summary',rows),('draws',draws),('paths',paths),('strata',details)]:
        assert all(isinstance(x,str) or math.isfinite(x) for r in items for x in r.values())
        files['s113-'+name+'.csv']=tab(items)
    for name,buf in files.items():
        output(name,buf,check)
    rec=dict(lock=LOCK,prior=LEDGER,code={n:digest(n) for n in CODE},outputs={n:digest(n) for n in files})
    output('s113-ledger.json',encode(rec),check)
    elapsed=time.process_time()-start
    assert elapsed<600
    print('PASS S113 stratified magnitude',digest('s113-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
