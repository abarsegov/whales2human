"""S132 exact conditional probabilities given the frozen S131 archive."""
from pathlib import Path
from itertools import combinations
from collections import Counter
from fractions import Fraction as F
from math import comb
import sys,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,tab,output,encode
from s131_score import unpack
from s130_score import tail,stats,avg

SOURCE='5fbd56fc30decd9528f92a6227bf1b70505c84e160993766e736de91b36cbddb'
CODE=['s132-plan.md','s132_core.py','s132_score.py','s132_independent.py','s132_verify.py','s132_examples.py']
NAMES='HUTR'
EXACT=('I','B','P','C','CP','CT')
SIM=('P','CP','CT')
R=16384


def source():
    import s131_verify
    assert digest('s131-ledger.json')==SOURCE
    s131_verify.main(True)
    gates=read('s131-gates.json')
    assert gates['eligible'] and gates['outer_replication']
    assert gates['panels']['B'][-1]['primary']=='failed'
    ids,truth,_,ok=unpack()
    assert ok
    stored={}
    with (ROOT/'s131-records.csv').open() as f:
        for row in csv.DictReader(f):
            if row['upper_us']=='5000' and row['method'] in NAMES:
                key=row['panel'],int(row['draw']),int(row['record']),row['method']
                assert key not in stored
                stored[key]=[int(row[a+b]) for a in 'wtc' for b in 'wtc']
    ranks=np.load(ROOT/'s131-ranks.npy',allow_pickle=False)
    result={'I':{},'B':{}}
    for c,panel in enumerate('BI'):
        for d,r in np.ndindex(24,2):
            x=np.array(truth[d][r]['delays'][c])*1000
            m=abs(x)
            groups=tuple(np.flatnonzero((m>3000)&(m<=5000)&(np.sign(x)==sign)).tolist()
                         for sign in [-1,1])
            if panel=='B':
                assert list(map(len,groups))==[3,3]
            edges=sorted(pair for a in groups for pair in combinations(a,2))
            i,j=np.array(edges,dtype=int).reshape(-1,2).T
            assert (m[i]!=m[j]).all() and (np.sign(x[i])==np.sign(x[j])).all()
            assert np.all((m[i]>3000)&(m[j]>3000))
            h,_,u,_,t=ranks[:,ids[d,c,:,r],:30].astype(np.int64)
            values=np.array([-h,abs(u),t,-np.roll(h,15,axis=1)])
            votes=np.sign(values[:,:,i]-values[:,:,j])*np.sign(m[i]-m[j])
            a,b=votes.transpose(1,2,0).astype(np.int64)
            v=np.stack([a,b,(a==1)&(b==1),(a==-1)&(b==-1)],axis=-1)
            if edges:
                for k,name in enumerate(NAMES):
                    hist=np.bincount(3*a[:,k]+b[:,k]+4,minlength=9)
                    assert hist.tolist()==stored.pop((panel,d,r,name))
                assert np.all(np.sign((m[i]-m[j])**2)==1)
                assert np.all((x[i]>0).astype(int)==(x[j]>0).astype(int))
            result[panel][d,r]=(groups,edges,v)
    assert not stored
    return result


def keep(rec,design):
    groups,pairs,_=rec
    return bool(pairs) and (not design.startswith('C') or min(map(len,groups))>=3)


def requirement(n):
    return next((j for j in range(n+1) if tail(n,j)<=F(1,200)),n+1)


def support(bank,design):
    draws={}
    counts=[]
    for (d,r),rec in bank.items():
        if keep(rec,design):
            draws.setdefault(d,[]).append(r)
            counts.append(len(rec[1]))
    n=len(draws)
    first=sum(int(d<12) for d in draws)
    assert n>0
    info=dict(design=design,draws=n,first=first,second=n-first,records=len(counts),
              short=sum(k<6 for k in counts),available=sum(counts),
              evaluated=sum(min(k,6) for k in counts) if design in SIM else sum(counts),
              required=requirement(n),eligible=int(n>=16 and min(first,n-first)>=6))
    return draws,info


def categories(v):
    # State is (first, second, both correct, both wrong), all integer sums.
    sizes=Counter(tuple(map(int,row)) for row in v)
    target=min(len(v),6)
    ans=Counter()
    groups=list(sizes.items())
    def choose(at,left,tot,weight):
        if not left:
            ans[tot]+=weight
            return
        if at==len(groups):
            return
        point,amount=groups[at]
        for j in range(min(left,amount)+1):
            plus=tuple(a+j*b for a,b in zip(tot,point))
            choose(at+1,left-j,plus,weight*comb(amount,j))
    choose(0,target,(0,0,0,0),1)
    assert sum(ans.values())==comb(len(v),target)
    return ans,target


def triangles(groups,edges,v):
    values={edge:row for edge,row in zip(edges,v)}
    def states(members):
        dist=Counter()
        for i,j,k in combinations(members,3):
            dist[tuple(map(int,values[i,j]+values[j,k]+values[i,k]))]+=1
        return dist
    left,right=map(states,groups)
    dist=Counter()
    for a,num in left.items():
        for b,num2 in right.items():
            dist[tuple(j+k for j,k in zip(a,b))]+=num*num2
    assert sum(dist.values())==comb(len(groups[0]),3)*comb(len(groups[1]),3)
    return dist,6


def distribution(rec,design,k):
    groups,edges,v=rec
    block=v[:,k]
    if design=='CT':
        return triangles(groups,edges,block)
    if design in ('P','CP'):
        return categories(block)
    return Counter({tuple(map(int,block.sum(0))):1}),len(edges)


def win(tables):
    if len(tables)==1:
        tables=tables+[(Counter({(0,0,0,0):1}),1)]
    (a,n),(b,m)=tables
    count=0
    for (x,y,z,w),i in a.items():
        for (s,t,u,v),j in b.items():
            if min(x*m+s*n,y*m+t*n,(z-w)*m+(u-v)*n)>0:
                count+=i*j
    return F(count,sum(a.values())*sum(b.values()))


def law(bank,design,k,draws):
    pmf=[F(1)]
    by_draw={}
    cc=F(0)
    for d,records in draws.items():
        tables=[distribution(bank[d,r],design,k) for r in records]
        theta=win(tables)
        by_draw[d]=theta
        for dist,n in tables:
            cc+=F(sum(v[2]*num for v,num in dist.items()),sum(dist.values())*n*len(records))
        pmf=[a*(1-theta)+b*theta for a,b in zip(pmf+[0],[0]+pmf)]
    assert sum(pmf)==1 and sum(j*p for j,p in enumerate(pmf))==sum(by_draw.values())
    return by_draw,pmf,cc/len(draws)


def baseline(bank,draws,eligible):
    result=[]
    for k in range(4):
        acc={}
        for d,records in draws.items():
            rows=[]
            for r in records:
                v=bank[d,r][2][:,k]
                rows.append(tuple(F(int(s),len(v)) for s in v.sum(0)))
            acc[d]=avg(rows)
        vote,p,rule,fields=stats(acc,1)
        _,q,back,_=stats(acc,-1)
        result.append((vote,fields['all_cc'],bool(eligible and rule and p<=F(1,200)),
                       bool(eligible and back and q<=F(1,200))))
    veto=any(a or b for _,_,a,b in result[2:])
    return result,veto
