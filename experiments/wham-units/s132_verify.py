"""S132 independent checks by edge DP, Newton identities and priority replay."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from math import comb
from statistics import mean
import sys,time
import numpy as np
from scipy.optimize import brentq
from scipy.special import betainc
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as prev
from s132_independent import records,exact

N=16384


def read(name):
    return iter(prev.get('s132-'+name+'.csv'))


def threshold(n):
    return next((k for k in range(n+1) if 400*sum(comb(n,s) for s in range(k,n+1))<=2**n),n+1)


def eligible(rec,kind):
    groups,edges,v=rec
    if not edges:
        return False
    return kind not in ('C','CT','CP') or (len(groups[0])>2 and len(groups[1])>2)


def fixed(bank,selected,method,need,possible):
    means={}
    for d in range(24):
        rows=[]
        for r in range(2):
            if (d,r) not in selected:
                continue
            votes=bank[d,r][2][:,method]
            rows.append(tuple(F(int(sum(col)),len(col)) for col in votes.T))
        if rows:
            means[d]=tuple(map(mean,zip(*rows)))
    def passed(direction):
        table=[]
        for d,(a,b,c,w) in means.items():
            if direction<0:
                a,b,c,w=-a,-b,w,c
            table.append((d,a,b,c,w))
        count=sum(a>0 and b>0 and c>w for d,a,b,c,w in table)
        if count<need or not possible:
            return False
        for ids in (range(12),range(12,24)):
            a,b,c,w=map(mean,zip(*(row[1:] for row in table if row[0] in ids)))
            if a<=0 or b<=0 or c<=w:
                return False
        _,a,b,c,w=map(mean,zip(*table))
        return 5*a>=1 and 5*b>=1 and 2*c>=1
    return passed(1),passed(-1)


def pick(d,r,stream,n,k):
    rand=np.random.Generator(np.random.PCG64((261231132,d,r,stream)))
    x=rand.random(N*n).reshape(N,n)
    if n<=k:
        return np.tile(np.arange(n),(N,1))
    idx=np.argpartition(x,k-1,axis=1)[:,:k]
    cap=np.take_along_axis(x,idx,axis=1).max(axis=1)
    tie=(x<=cap[:,None]).sum(1)>k
    if tie.any():
        idx[tie]=np.argsort(x[tie],kind='stable')[:,:k]
    return idx


def simulate(bank,selected,design,need,possible,archive):
    sums=np.zeros((N,2,4,4),dtype=np.int64)
    totals=np.zeros((N,4,2),dtype=np.int64)
    for d in range(24):
        idx=[(d,r) for r in range(2) if (d,r) in selected]
        if not idx:
            continue
        scores=np.zeros((N,4,4),dtype=np.int64)
        for _,r in idx:
            groups,edges,values=bank[d,r]
            if design=='CT':
                lookup=np.full((30,30),-1,dtype=int)
                for key,pair in enumerate(edges):
                    lookup[pair]=key
                indices=[]
                for j in (0,1):
                    pool=np.array(groups[j])
                    triples=np.sort(pool[pick(d,r,j+1,len(pool),3)],axis=1)
                    for a,b in combinations(range(3),2):
                        indices.append(lookup[triples[:,a],triples[:,b]])
                columns=np.array(indices).T
            else:
                columns=pick(d,r,0,len(edges),6)
            assert columns.min()>=0 and np.all(np.diff(np.sort(columns,axis=1),axis=1)>0)
            for col in columns.T:
                scores+=values[col]*(120//(len(idx)*columns.shape[1]))
        sums[:,d//12]+=scores
        signs=np.dstack((scores[:,:,:2],scores[:,:,2]-scores[:,:,3]))
        totals[:,:,0]+=np.min(signs,axis=2)>0
        totals[:,:,1]+=np.max(signs,axis=2)<0
    assert np.array_equal(archive[design+'_halves'],sums)
    assert np.array_equal(archive[design+'_wins'],totals)
    outcome=np.zeros((N,4,2),dtype=bool)
    n=len({d for d,_ in selected})
    for m in range(4):
        for j in range(2):
            base=sums[:,:,m]
            a,b=(base[:,:,:2]*(1-2*j)).transpose(2,0,1)
            cc=base[:,:,2+j]
            ww=base[:,:,3-j]
            allowed=(a.min(axis=1)>0)&(b.min(axis=1)>0)&((cc-ww).min(axis=1)>0)
            allowed&=(a.sum(1)>=24*n)&(b.sum(1)>=24*n)&(cc.sum(1)>=60*n)
            outcome[:,m,j]=allowed&(totals[:,m,j]>=need)&possible
    veto=np.any(outcome[:,2:,:],axis=(1,2))
    passed=outcome[:,:2,0]&~veto[:,None]
    assert np.array_equal(veto,archive[design+'_veto'])
    assert np.array_equal(passed,archive[design+'_success'])
    return totals[:,:,0],veto,passed


def checks():
    src=prev.read('s132-ledger.json')
    assert src['prior']==prev.sha('s131-ledger.json') and len(src['code'])==6 and len(src['outputs'])==7
    for name,v in {**src['code'],**src['outputs']}.items():
        assert prev.sha(name)==v
    sup,summ,draw,counts,repeat=map(read,['support','exact','draws','counts','replay'])
    base={k:records(P,k) for k in ('I','B')}
    with np.load(P/'s132-panels.npz',allow_pickle=False) as panels:
        assert len(panels.files)==12
        for name in ('I','B','P','C','CP','CT'):
            bank=base['B' if name=='B' else 'I']
            selected={dr:len(rec[1]) for dr,rec in bank.items() if eligible(rec,name)}
            ids=set(d for d,r in selected)
            n=len(ids)
            cut=threshold(n)
            left=sum(i<12 for i in ids)
            ok=n>=16 and min(left,n-left)>=6
            fixed_rows=name in ('I','B','C')
            prev.verify(next(sup),design=name,draws=n,first=left,second=n-left,records=len(selected),
                        short=sum(c<6 for c in selected.values()),available=sum(selected.values()),
                        evaluated=sum((c if fixed_rows else min(c,6)) for c in selected.values()),
                        required=cut,eligible=int(ok))
            if fixed_rows:
                ref=[fixed(bank,selected,m,cut,ok) for m in range(4)]
                veto=any(any(u) for u in ref[2:])
            else:
                wins,blocked,passed=simulate(bank,selected,name,cut,ok,panels)
            for k,label in enumerate('HU'):
                dist,p,cc=exact(bank,name,k)
                assert ids==set(dist) and len(p)==n+1
                low=sum(p[i] for i in range(n+1) if 4*i<=3*n)
                if name=='P' and k==0:
                    assert n==24
                    gates=prev.read('s132-gates.json')
                    assert gates==dict(primary_numerator=str(low.numerator),primary_denominator=str(low.denominator),
                                       frequent=20*low>=1,new_observations=False,units=False)
                prev.verify(next(summ),design=name,method=label,draws=n,mean_wins=float(sum(dist.values())),
                            expected_cc=float(cc),low_cut=(3*n)//4,low=float(low),required=cut,
                            count_pass=float(sum(p[cut:])),fixed_pass=int(ref[k][0] and not veto) if fixed_rows else None)
                for i,prob in dist.items():
                    prev.verify(next(draw),design=name,method=label,draw=i,numerator=prob.numerator,
                                denominator=prob.denominator,probability=float(prob))
                for i,prob in enumerate(p):
                    prev.verify(next(counts),design=name,method=label,k=i,probability=float(prob))
                if not fixed_rows:
                    x=wins[:,k]
                    count=int(sum(passed[:,k]))
                    def sf(i,t):
                        return betainc(i,N-i+1,t)
                    lower=brentq(lambda t:sf(count,t)-1/1200,0,1) if count else 0.
                    upper=brentq(lambda t:sf(count+1,t)-(1-1/1200),0,1) if count<N else 1.
                    err=max(abs(float(sum(p[:i+1]))-np.mean(x<=i)) for i in range(n+1))
                    assert err<=.025
                    prev.verify(next(repeat),design=name,method=label,panels=N,low=int(sum(4*x<=3*n)),
                                count_pass=int(sum(x>=cut)),veto=int(sum(blocked)),full=count,
                                rate=count/N,lower=lower,upper=upper,cdf_error=err)
    assert all(next(it,None) is None for it in (sup,summ,draw,counts,repeat))
    assert prev.MAXERR<=1.e-9


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Enable assertions')
    start=time.process_time()
    with threadpool_limits(1):
        checks()
    print('PASS S132 independent exact counts and complete replay, max error',prev.MAXERR,
          'CPU',round(time.process_time()-start,3))
