"""Independent S113 audit. Reassign actual magnitudes inside fixed groups."""
from pathlib import Path
import math,sys,time,statistics as stats
from itertools import combinations
from fractions import Fraction
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old

LABELS='HBDUTMLK'
SIDES=('++','+-','-+','--')
COLUMNS=('n','C','R','ties','changes')
REPS=4095


def assign(y,groups,path,j):
    # Ranking 53-bit uniforms gives the same order as the raw PCG64 words
    # provided there are no tied high bits. Test this before assignment.
    rng=np.random.default_rng([261231113,j,path])
    u=rng.uniform(size=(REPS,len(y)))
    assert (np.diff(np.sort(u,axis=1),axis=1)>0).all()
    shuffled=np.empty((REPS+1,len(y)))
    shuffled[0]=abs(y)
    for group in set(groups):
        idx=np.array([t for t,z in enumerate(groups) if z==group])
        order=u[:,idx].argsort(axis=1)
        shuffled[1:,idx]=np.sort(abs(y[idx]))[order.argsort(axis=1)]
    return shuffled


def conditional(y,score,path,j):
    groups=[(np.sign(v),min(2,int(abs(v)/(5000/3))) if j else 0) for v in y]
    shuffled=assign(y,groups,path,j)
    result=np.zeros((REPS+1,len(LABELS)))
    den=[]
    for sign in (1,-1):
        pairs=[(i,k) for i,k in combinations(range(len(y)),2)
               if groups[i][0]==sign and groups[i]==groups[k]]
        assert pairs
        den.append(len(pairs))
        u,v=map(np.array,zip(*pairs))
        changes=np.sign(shuffled[:,u]-shuffled[:,v])
        assert (changes!=0).all()
        diff=score[u]-score[v]
        vote=np.where(diff.min(2)>1.e-9,1.,np.where(diff.max(2)<-1.e-9,-1.,0.))
        result+=np.einsum('ij,jk->ik',changes,vote)/(2*len(pairs))
    return result,den


def orders(y,scores):
    # Enumerate sorted magnitude pairs. Classify only after assigning a stratum.
    out=np.zeros((len(LABELS),2,4,5),int)
    for i,k in combinations(sorted(range(30),key=lambda t:abs(y[t])),2):
        gap=abs(y[k])-abs(y[i])
        assert gap>0
        if 250<gap<=1000:
            continue
        signs=''.join('+' if y[t]>0 else '-' for t in (k,i))
        cell=out[:,int(gap<=250),SIDES.index(signs)]
        for a,(left,right) in enumerate(scores[k]-scores[i]):
            if min(abs(left),abs(right))<=1.e-9:
                outcome=3
            elif left*right<0:
                outcome=4
            else:
                outcome=1 if left>0 else 2
            cell[a,0]+=1
            cell[a,outcome]+=1
    return out


def pathcheck(p):
    gold,loc=old.verify_paths(p)
    intervals=iter(old.get('s113-strata.csv'))
    records=iter(old.get('s113-paths.csv'))
    bounds=[[] for _ in LABELS]
    full=[]
    tests=[]
    for path in range(48):
        y=gold[path,3]
        idx=loc[path,3]
        m=abs(y)
        candidates=[p[a][idx].T for a in LABELS[:5]]
        for z in [m,y,np.minimum(2,m//(5000/3))]:
            candidates.append(np.column_stack((z,z)))
        scores=np.stack(candidates,axis=1)
        counts=orders(y,scores)
        full.append(counts)
        tests.append([])
        sizes=[]
        for j in range(2):
            results,ns=conditional(y,scores,path,j)
            tests[-1].append(results)
            sizes.extend(ns)
        for a,label in enumerate(LABELS):
            key=dict(draw=path//2,render=path%2,arm=label)
            for b,band in enumerate(('broad','near')):
                for s,side in enumerate(SIDES):
                    entry=dict(zip(COLUMNS,counts[a,b,s]))
                    old.verify(next(intervals),**key,band=band,signs=side,**entry)
            c,r=[min(Fraction(int(row[k]),int(row[0])) for row in counts[a,0]) for k in (1,2)]
            bounds[a].append((c,r))
            old.verify(next(records),**key,C=float(c),R=float(r),A=tests[-1][0][0,a],F=tests[-1][1][0,a],
                       Apos=sizes[0],Aneg=sizes[1],Fpos=sizes[2],Fneg=sizes[3])
    assert next(intervals,None) is None and next(records,None) is None
    return bounds,np.array(full),np.array(tests)


def summarize(bounds,counts,tests):
    agg=iter(old.get('s113-summary.csv'))
    draws=iter(old.get('s113-draws.csv'))
    statsmap={}
    for a,label in enumerate(LABELS):
        b=bounds[a]
        def joint(i,j):
            return b[i][0]*b[j][0]+b[i][1]*b[j][1]
        q=[joint(2*d,2*d+1) for d in range(24)]
        products=[joint(2*d+i,2*e+j) for d,e in combinations(range(24),2) for i in (0,1) for j in (0,1)]
        assert len(products)==1104
        x=sum(products)/len(products)
        freq=sum(v>=Fraction(16,25) for v in q)
        statsmap[label]=line=dict(arm=label,X=float(x),Qmedian=float(stats.median(q)),successes=freq)
        data=tests[:,:,:,a]
        bydraw=(data[1::2]+data[::2])*.5
        for d in range(24):
            old.verify(next(draws),arm=label,draw=d,Q=float(q[d]),A=bydraw[d,0,0],F=bydraw[d,1,0])
        for t,letter in enumerate('AF'):
            allmeans=bydraw[:,t].mean(0)
            value=allmeans[0]
            leave=[math.fsum(np.delete(bydraw[:,t,0],d))/23 for d in range(24)]
            hits=sum(int(abs(z)+1.e-12>=abs(value)) for z in allmeans[1:])
            line[letter]=value
            line[letter+'_exceed']=hits
            line[letter+'_p']=(hits+1)/4096
            line[letter+'_low']=min(leave)
            line[letter+'_high']=max(leave)
        line['broad']=int(freq>=18 and x>=Fraction(16,25) and line['A_p']<=.0125)
        for j,part in enumerate(('wide','near')):
            rows=counts[:,a,j].reshape(192,5)
            for col,vals in zip(COLUMNS,rows.T):
                line[part+'_'+col]=sum(map(int,vals))
            line[part+'_min']=min(rows[:,0])
            line[part+'_empty']=list(rows[:,0]).count(0)
        old.verify(next(agg),**line)
    assert next(agg,None) is None and next(draws,None) is None
    v=statsmap
    assert v['M']['broad']==1 and not any(v[a]['broad'] for a in 'ULT')
    assert abs(v['K']['F'])<1.e-10
    assert all(abs(v['M'][s]-1)<1.e-10 and abs(v['L'][s])<1.e-10 for s in 'AF')
    decision=dict(controls=True,broad=v['H']['broad']==1,prior_stops_retained=True)
    for col,test in [('directional','A_p'),('within_intervals','F_p')]:
        decision[col]=v['H'][test]<=1/80<v['T'][test]
    assert decision==old.read('s113-gates.json')


def main():
    start=time.process_time()
    old.check_files()
    log=old.read('s113-ledger.json')
    assert log['prior']==old.sha('s112-ledger.json') and log['lock']==old.sha('s112-lock.json')
    assert len(log['code'])==3 and len(log['outputs'])==5
    for n,v in {**log['code'],**log['outputs']}.items():
        assert old.sha(n)==v
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        summarize(*pathcheck(p))
    dt=time.process_time()-start
    assert old.MAXERR<=1.e-8 and dt<600
    print('PASS S113 3072 strata, 384 paths, 192 draws, 16 permutation checks and decisions.',
          'Worst',old.MAXERR,'CPU',round(dt,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
