"""Independent FL231 cross-check. Share only roster.py and the three inputs.

The initial verifier is retained to make its protocol errors reproducible.
Only the corrected fit follows the plan. See README.md.
"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster

archive = roster.archive(sys.argv[1])


def calc(cases, initial):
    days=Counter(x.day for x in cases); blocks=sorted(set(x.block for x in cases)); n=len(cases)
    weights=np.array([1/days[x.day] for x in cases]); weights*=n/weights.sum()
    A=np.array([x.a for x in cases]); B=np.array([x.b for x in cases]); C=np.array([x.c for x in cases]); H=np.zeros((n,100))
    for i,x in enumerate(cases):
        for j,v in x.h.items(): H[i,j]=v
    S=H>0; S[np.arange(n),B]=False
    def best(losses):
        m=min(losses); return next(i/10 for i,x in enumerate(losses) if x <= m+1e-12)
    result=[]; params=[]
    for block in blocks:
        tr=np.array([x.block!=block for x in cases]); te=~tr; ix=np.arange(n)
        weights=np.array([1/days[x.day] for x in cases]); weights*=(n/weights.sum() if initial else tr.sum()/weights[tr].sum())
        counts=np.bincount(C[tr],weights=weights[tr],minlength=100)+1; p=counts/counts.sum()
        base=H+4*p; base=base/base.sum(axis=1)[:,None]
        def with_r(r):
            q=base.copy(); q[ix,B]*=np.exp(r); return q/q.sum(axis=1)[:,None]
        r=best([np.average(-np.log(with_r(k/10)[ix[tr],C[tr]]),weights=weights[tr]) for k in range(-10,51)])-1
        q=with_r(r)
        if initial:
            observed=np.bincount(C[tr],weights=weights[tr]*(C[tr]!=B[tr]),minlength=100)
            expected=(q[tr]*weights[tr,None]*(np.arange(100)[None,:]!=B[tr,None])).sum(axis=0)
            factor=np.clip((observed+5)/(expected+5),.25,4)
            P=q*np.where(np.arange(100)[None,:]!=B[:,None],factor,1); P/=P.sum(axis=1)[:,None]
        else:
            observed=np.zeros((100,100)); expected=np.zeros((100,100))
            for i in np.flatnonzero(tr):
                observed[B[i],C[i]]+=weights[i]
                expected[B[i]]+=weights[i]*q[i]
            factor=np.clip((observed+5)/(expected+5),.25,4)
            np.fill_diagonal(factor,1)
            P=q*factor[B]; P/=P.sum(axis=1)[:,None]
        ps=(P*S).sum(axis=1); pa=P[ix,A]; pc=P[ix,C]; inside=S[ix,C]; hc=(H*S).sum(axis=1)
        def pred(s,blind=False):
            mult=np.exp(s)-1
            if not blind: return np.where(inside,pc*(1+mult*(C==A))/(1+mult*pa/ps),pc)
            den=1+mult*P/ps[:,None]
            mixture=(H*S/hc[:,None]/den).sum(axis=1)
            return np.where(inside,pc*(mixture+mult*(H[ix,C]/hc)/den[ix,C]),pc)
        sp=best([np.average(-np.log(pred(k/10)[tr]),weights=weights[tr]) for k in range(21)])
        sb=best([np.average(-np.log(pred(k/10,True)[tr]),weights=weights[tr]) for k in range(21)])
        fp=pred(sp); fb=pred(sb,True)
        for i in np.flatnonzero(te): result.append((cases[i].day,np.log(fp[i]/pc[i]),np.log(fp[i]/fb[i]),-np.log(pc[i])))
        params.append((block,round(r,3),sp,sb))
    def equal(j):
        return np.mean([np.mean([v[j] for v in result if v[0]==d]) for d in sorted(days)])
    print('cases',n,'dates',len(days),'blocks',len(blocks),'returns',sum(x.a==x.c for x in cases))
    print('gain vs P %.8f vs blind %.8f, P loss %.8f'%(equal(1),equal(2),equal(3)))
    print('fold parameters (block, r, position, blind)',params)


for initial in (True, False):
    print("initial verifier (invalid)" if initial else "corrected verifier")
    for disjoint in (False, True):
        print("disjoint", disjoint)
        calc(roster.select(archive, disjoint=disjoint), initial)
