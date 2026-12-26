"""S24 exact joint query-target-support search. No labels or source positions."""
import csv
import io
import json
import sys
import time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s22_fit import sha, code, AXES
from s21_contrast import checked

ARMS = ('H','HR','D','U','V','P')
CASES = {'Cal': ('query','null','blank'),
         'A': ('query','forward','third'),
         'B': ('query','forward_B','third_B'),
         'E': ('query','forward_early','third_early'),
         'Missing': ('query','forward','blank'),
         'Reverse': ('query','reverse','third'),
         'Null': ('query','null','blank'),
         'Noise': ('qnoise','tnoise','snoise')}
CACHE = ROOT/'s24_cache'
PICKS = ROOT/'s24-picks.csv'
LIMITS = ROOT/'s24-limits.json'
STAMP = ROOT/'s24-seal.json'
MAPHASH = '30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff'


def permutation(side):
    return np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([26122724,1000,side]))).permutation(24)


def features():
    stamp = json.loads((CACHE/'s24.json').read_text())
    assert stamp['code']==code(ROOT/'s24_collect.py') and stamp['source']==code(ROOT/'s24_source.py')
    with np.load(io.BytesIO(checked(AXES,MAPHASH)),allow_pickle=False) as f:
        axes = {a:f[a] for a in ('H','HR','D')}
    entries = json.loads(checked(CACHE/'complete.json',stamp['manifest']))
    assert len(entries)==len({e['input'] for e in entries})==384
    cases = {c for k,v in CASES.items() if k!='Cal' for c in v}
    assert {(e['draw'],e['case']) for e in entries}=={
        (i,c) for i in range(48) for c in (CASES['Cal'] if i<24 else cases)}
    data,ids,clocks = {},{},{}
    for e in entries:
        i,c = e['draw'],e['case']
        assert e['code']==stamp['code'] and ids.setdefault(i,e['matched'])==e['matched']
        assert max(e['energy'],e['spectrum']) < 1e-10
        if c in ('forward','third','forward_early','third_early'):
            assert clocks.setdefault((i,c.split('_')[0]),e['interior'])==e['interior']
        raw=checked(CACHE/f'{i:02d}-{c}.npz',e['sha'])
        with np.load(io.BytesIO(raw),allow_pickle=False) as f:
            z = {k:f[k].astype(np.float64) for k in ('H','D','P')}
        for k,d in zip(('H','D','P'),(1280,32,1)):
            assert z[k].shape==(40,d) and np.isfinite(z[k]).all()
            z[k] -= z[k].mean(0)
        record = dict(U=z['H'],V=z['D'],P=z['P'])
        for a,v in axes.items():
            record[a] = (z[a[0]]@v)[:,None]
        data[i,c] = record
    assert len(set(ids.values()))==48 and len(clocks)==48
    return data,{k:max(e[k] for e in entries) for k in ('energy','spectrum')}


def prefix(g):
    return np.pad(g.cumsum(-1).cumsum(-2),((0,0),)*(g.ndim-2)+((1,0),(1,0)))


def windows(p,n):
    return p[...,n:,n:]+p[...,:-n,:-n]-p[...,n:,:-n]-p[...,:-n,n:]


def lengths(a):
    gram = a @ a.transpose(0,2,1)
    p = prefix(gram)
    line = np.pad(gram.diagonal(axis1=-2,axis2=-1).cumsum(-1),((0,0),(1,0)))
    result = {}
    for n in range(12,29):
        sq = line[:,n:]-line[:,:-n]-windows(p,n).diagonal(axis1=-2,axis2=-1)/n
        assert np.min(sq)>-1e-7
        result[n] = np.sqrt(np.maximum(sq,0))
    return result


class Edge:
    def __init__(self,x,y):
        d=x.shape[-1]
        a=x.reshape(-1,d) @ y.reshape(-1,d).T
        self.g=a.reshape(len(x),40,len(y),40).transpose(0,2,1,3).copy()
        self.p=prefix(self.g)
        self.diag=np.zeros_like(self.g)
        self.done=0

    def values(self,n,nx,ny):
        # Successive lengths share the cumulative aligned diagonal.
        for k in range(self.done,n):
            self.diag[...,:40-k,:40-k] += self.g[...,k:,k:]
        self.done=n
        m=41-n
        num=self.diag[...,:m,:m]-windows(self.p,n)/n
        a,b=nx[:,None,:,None],ny[None,:,None,:]
        r=np.divide(num,a*b,out=np.zeros_like(num),where=(a>1e-12)&(b>1e-12))
        assert np.isfinite(r).all() and np.max(abs(r))<1+1e-7
        rounded=np.rint(1e6*np.sqrt(n-3)*np.arctanh(np.clip(r,-.999999,.999999)))
        return rounded.astype(np.int32).transpose(0,2,1,3).reshape(len(nx)*m,len(ny)*m)


def solve_one(a,b,c,n,pair,tri):
    # Rows of a and b are all starts of this query. Columns encode record/start.
    m = a.shape[0]
    u,h = map(int,np.unravel_index(a.argmax(),a.shape))
    j,t = divmod(h,m)
    pk = (int(a[u,h]),-n,-u,-j,-t)
    if pair is None or pk>pair[0]:
        pair = (pk,(n,u,j,t,'','',pk[0],'','',pk[0]))
    # A feasible triangle gives a lower bound. It is never the only shortlist.
    lower = min(int(a[u,h]),int(np.max(np.minimum(b[u],c[h]))))
    if tri is not None:
        lower=max(lower,tri[0][0])
    possible=np.minimum(a.max(axis=1),b.max(axis=1))
    for q in np.argsort(-possible,kind='stable'):
        if possible[q]<lower:
            break
        left=np.flatnonzero(a[q]>=lower)
        right=np.flatnonzero(b[q]>=lower)
        cross=c[np.ix_(left,right)]
        bound=np.minimum(np.minimum(a[q,left,None],b[q,None,right].reshape(1,-1)),cross)
        val=int(bound.max())
        if val<lower:
            continue
        li,ri=np.where(bound==val)
        sums=a[q,left[li]]+b[q,right[ri]]+cross[li,ri]
        z=int(np.argmax(sums))
        l,r=int(left[li[z]]),int(right[ri[z]])
        j,t=divmod(l,m)
        k,s=divmod(r,m)
        key=(val,int(sums[z]),-n,-int(q),-j,-t,-k,-s)
        if tri is None or key>tri[0]:
            tri=(key,(n,int(q),j,t,k,s,int(a[q,l]),int(b[q,r]),int(c[l,r]),val))
            lower=val
    assert tri is not None
    return pair,tri


def toy():
    rng=np.random.default_rng(124)
    for width in (1,7):
        x,y=rng.normal(size=(2,3,40,width))
        edge=Edge(x,y)
        for n in (12,19,28):
            z=edge.values(n,lengths(x)[n],lengths(y)[n])
            m=41-n
            for i,j in rng.integers(0,3*m,(24,2)):
                a=x[i//m,i%m:i%m+n]
                b=y[j//m,j%m:j%m+n]
                u,v=a-a.mean(0),b-b.mean(0)
                corr=np.sum(u*v)/(np.linalg.norm(u)*np.linalg.norm(v))
                assert z[i,j]==round(1e6*np.sqrt(n-3)*np.arctanh(np.clip(corr,-.999999,.999999)))
    for span in (0,2,8):
        for rep in range(8):
            pair=tri=None
            allp,allt=[],[]
            for n in (37,38):
                m=41-n
                a,b=rng.integers(-span,span+1,(2,m,3*m))
                c=rng.integers(-span,span+1,(3*m,3*m))
                pair,tri=solve_one(a,b,c,n,pair,tri)
                for q,l in np.ndindex(a.shape):
                    j,t=divmod(l,m)
                    allp.append((a[q,l],-n,-q,-j,-t))
                    for r in range(3*m):
                        k,s=divmod(r,m)
                        vals=(a[q,l],b[q,r],c[l,r])
                        allt.append((min(vals),sum(vals),-n,-q,-j,-t,-k,-s))
            assert pair[0]==max(allp) and tri[0]==max(allt)
    print('PASS direct correlations and brute force including ties',flush=True)


def winners(q,t,s):
    nq,nt,ns=map(lengths,(q,t,s))
    qt,qs,ts=Edge(q,t),Edge(q,s),Edge(t,s)
    result=[(None,None)]*len(q)
    for n in range(12,29):
        a=qt.values(n,nq[n],nt[n])
        b=qs.values(n,nq[n],ns[n])
        c=ts.values(n,nt[n],ns[n])
        m=41-n
        for i in range(len(q)):
            sl=slice(i*m,(i+1)*m)
            result[i]=solve_one(a[sl],b[sl],c,n,*result[i])
    return result


def main():
    start=time.process_time()
    assert not any(p.exists() for p in (PICKS,LIMITS,STAMP))
    toy()
    data,errors=features()
    rows=[]
    for condition,cases in CASES.items():
        base=0 if condition=='Cal' else 24
        ids=np.arange(base,base+24)
        for arm in ARMS:
            arrays=[np.stack([data[i,c][arm] for i in order])
                    for c,order in zip(cases,(ids,ids[permutation(0)],ids[permutation(1)]))]
            for offset,record in enumerate(winners(*arrays)):
                for method,(_,values) in zip(('pair','triple'),record):
                    rows.append((arm,condition,method,base+offset,*values))
            assert time.process_time()-start<1200
        if condition=='Cal':
            limits={a:{m:max(r[-1] for r in rows if r[0]==a and r[2]==m)
                       for m in ('pair','triple')} for a in ARMS}
            with LIMITS.open('x') as f:
                json.dump(limits,f,indent=2)
            sealed=sha(LIMITS)
        print('Completed',condition,'rows',len(rows),'CPU',round(time.process_time()-start,2),flush=True)
    assert len(rows)==2304 and sha(LIMITS)==sealed
    with PICKS.open('x',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('arm condition method draw n q j t k s qt qs ts score'.split())
        writer.writerows(rows)
    elapsed=time.process_time()-start
    with STAMP.open('x') as f:
        json.dump(dict(code=code(Path(__file__)),axes=sha(AXES),picks=sha(PICKS),limits=sealed,
                       cpu=elapsed,errors=errors,manifest=sha(CACHE/'complete.json')),f,indent=2)
    print('Sealed proposals',sha(PICKS),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1),np.errstate(invalid='raise',over='raise',divide='raise'):
        if sys.argv[1:]==['--toy']:
            toy()
        else:
            assert len(sys.argv)==1
            main()
