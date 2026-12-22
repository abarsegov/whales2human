import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import numpy as np
import beat_pace as bp
import beat_trains as bt

all_rows=[]
for date,trains in bt.read().items():
    mem=bp.memory(trains); count=changes=0; rows=[]; copies=0
    for A,B in bp.pairs(trains,0):
        if bp.copy(A,B):
            copies+=1; continue
        upstream=bp.beat_terms(A,B,mem,0)
        own=[]
        for w,k,e,u in B.windows:
            if bp.gap(A,B,w*bp.WINDOW,bp.WINDOW,0)<bp.APART: continue
            p=A.phase(B.t[k]); good=np.isfinite(p)
            for step in (-1,0,1): good &= A.nearest(B.t[k+step])>bp.COINCIDE
            if good.sum()<bp.ENOUGH: continue
            X=np.column_stack((np.cos(p[good]),np.sin(p[good]))); X-=X.mean(axis=0)
            P=X@X.T; lag=np.abs(k[good,None]-k[good][None,:])
            score=e[good]@P@e[good]/u**2
            expected=(P*np.where(lag<=bp.LAGS,mem[np.minimum(lag,bp.LAGS)],0)).sum()/u**2
            info=(P*P).sum()/u**4
            own.append((score,expected,info,good.sum(),bp.gap(A,B,w*bp.WINDOW,bp.WINDOW,0),B.name,w))
            j=np.searchsorted(B.t,(w*bp.WINDOW*bp.BIN)+30)
            left=good & (k<j-3); right=good & (k>=j+3)
            if left.sum()<6 or right.sum()<6: continue
            vectors=[]; grams=[]
            for mask in (left,right):
                x=np.column_stack((np.cos(p[mask]),np.sin(p[mask]))); x-=x.mean(axis=0)
                vectors.append(x.T@e[mask]); grams.append(x.T@x)
            n=2*vectors[0]@vectors[1]/u**2; d=np.trace(grams[0]@grams[1])/u**4
            rows.append((n,d,score,expected,info))
        assert len(own)==len(upstream)
        if own: assert np.allclose(own,upstream,rtol=1e-11,atol=1e-11)
        count+=len(own); changes+=sum(r[3] for r in own)
    a=np.array(rows); all_rows.extend(rows)
    print(date,'source',count,'changes',changes,'copies',copies,'retained',len(rows),'ratio',a[:,0].sum()/a[:,1].sum(),flush=True)
a=np.array(all_rows)
print('pooled source retained',len(a),'ratio',a[:,0].sum()/a[:,1].sum(),'positive share',np.mean(a[:,0]>0),'effective weight',a[:,1].sum()**2/(a[:,1]@a[:,1]),'largest weight share',a[:,1].max()/a[:,1].sum(),'whole minute',2*(a[:,2]-a[:,3]).sum()/a[:,4].sum(),flush=True)
