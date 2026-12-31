"""Independent NumPy verification of FL233 sharing only the roster functions."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster

archive = roster.archive(sys.argv[1])


def calc(cases):
    buckets_by_day=archive[0]
    short=[]
    for case in cases:
        buckets=buckets_by_day[case.day]; bad=roster.conflicts(buckets)
        single={t: marks[0] for t,marks in buckets.items() if len(marks)==1 and marks[0]}
        byrow={mark[0]:t for t,mark in single.items()}
        y=byrow[case.rows[1]]
        j=Counter(single[t][1] for t in range(y-10,y) if t in single and bad.get(single[t][0],86401)>y)
        assert j[case.a] and all(v<=case.h[k] for k,v in j.items())
        short.append(j)
    days=Counter(x.day for x in cases); blocks=sorted(set(x.block for x in cases)); n=len(cases)
    weights=np.array([1/days[x.day] for x in cases]); weights*=n/weights.sum()
    A=np.array([x.a for x in cases]); B=np.array([x.b for x in cases]); C=np.array([x.c for x in cases]); H=np.zeros((n,100))
    for i,x in enumerate(cases):
        for j,v in x.h.items(): H[i,j]=v
    S=H>0; S[np.arange(n),B]=False
    J=np.zeros((n,100))
    for i,h in enumerate(short):
        for k,v in h.items(): J[i,k]=v
    J[np.arange(n),B]=0
    print('singleton',int((np.count_nonzero(J,axis=1)==1).sum()),'ambiguous',int((np.count_nonzero(J,axis=1)>1).sum()),'target in S',int(S[np.arange(n),C].sum()))
    def best(losses):
        m=min(losses); return next(i/10 for i,x in enumerate(losses) if x <= m+1e-12)
    result=[]; params=[]
    for block in blocks:
        tr=np.array([x.block!=block for x in cases]); te=~tr; ix=np.arange(n)
        weights=np.array([1/days[x.day] for x in cases]); weights*=tr.sum()/weights[tr].sum()
        counts=np.bincount(C[tr],weights=weights[tr],minlength=100)+1; p=counts/counts.sum()
        base=H+4*p; base=base/base.sum(axis=1)[:,None]
        def with_r(r):
            q=base.copy(); q[ix,B]*=np.exp(r); return q/q.sum(axis=1)[:,None]
        r=best([np.average(-np.log(with_r(k/10)[ix[tr],C[tr]]),weights=weights[tr]) for k in range(-10,51)])-1
        q=with_r(r)
        observed=np.zeros((100,100)); expected=np.zeros((100,100))
        for i in np.flatnonzero(tr):
            observed[B[i],C[i]]+=weights[i]
            expected[B[i]]+=weights[i]*q[i]
        factor=np.clip((observed+5)/(expected+5),.25,4)
        np.fill_diagonal(factor,1)
        P=q*factor[B]; P/=P.sum(axis=1)[:,None]
        ps=(P*S).sum(axis=1); pa=P[ix,A]; pc=P[ix,C]; inside=S[ix,C]; hc=(H*S).sum(axis=1)
        def pred(s,blind=False,short_mix=False):
            mult=np.exp(s)-1
            if not blind: return np.where(inside,pc*(1+mult*(C==A))/(1+mult*pa/ps),pc)
            den=1+mult*P/ps[:,None]
            tally=J if short_mix else H*S
            total=tally.sum(axis=1)
            mixture=(tally/total[:,None]/den).sum(axis=1)
            return np.where(inside,pc*(mixture+mult*(tally[ix,C]/total)/den[ix,C]),pc)
        sp=best([np.average(-np.log(pred(k/10)[tr]),weights=weights[tr]) for k in range(21)])
        sb=best([np.average(-np.log(pred(k/10,True)[tr]),weights=weights[tr]) for k in range(21)])
        fp=pred(sp); fb=pred(sb,True)
        sj=best([np.average(-np.log(pred(k/10,True,True)[tr]),weights=weights[tr]) for k in range(21)])
        fj=pred(sp,True,True); ft=pred(sj,True,True)
        def whole(s, mixture=False):
            m=np.exp(s)-1
            if not mixture: return pc*(1+m*(C==A))/(1+m*pa)
            den=1+m*P
            return pc*((J/J.sum(axis=1)[:,None]/den).sum(axis=1)+m*(J[ix,C]/J.sum(axis=1))/den[ix,C])
        sw=best([np.average(-np.log(whole(k/10)[tr]),weights=weights[tr]) for k in range(21)])
        wp=whole(sw); wj=whole(sw,True)
        for i in np.flatnonzero(te): result.append((cases[i].day,np.log(fp[i]/fj[i]),np.log(fp[i]/ft[i]),np.log(wp[i]/wj[i])))
        params.append((block,round(r,3),sp,sb))
    def equal(j):
        return np.mean([np.mean([v[j] for v in result if v[0]==d]) for d in sorted(days)])
    print('cases',n,'dates',len(days),'blocks',len(blocks),'returns',sum(x.a==x.c for x in cases))
    print('position vs short same %.8f, tuned %.8f, parent vs short %.8f'%(equal(1),equal(2),equal(3)))
    print('fold parameters (block, r, position, blind)',params)
for disjoint in (False,True):
    print('disjoint',disjoint); calc(roster.select(archive,disjoint=disjoint))
