"""Paired site decisions only after the all-position comparison lock."""
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import sys,time
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s137_common import ROOT,pins,output,encode,read,digest,tab
from s137_match import guard

N=36
Q=100000


def load():
    lock=read('s137-match.json')
    assert lock['lock']==digest('s137-lock.json') and lock['baseline']==digest('s136-lock.json')
    assert lock['detectors']==digest('s137-detectors.csv') and lock['scale']==Q
    assert lock['similarity']==digest('s137-similarity.npy') and lock['methods']==list('HCDURT')
    assert tab(guard())==(ROOT/'s137-detectors.csv').read_bytes()
    raw=np.load(ROOT/'s137-similarity.npy',allow_pickle=False)
    assert raw.shape==(6,36,2,2,2,30,2,2) and raw.dtype==np.dtype('<i4')
    return raw.astype(np.int64)


def upper(k):
    assert 0<=k<=N
    if 2*k<=N:
        return F(1)
    return F(N,2*k)**k*(F(N,2*(N-k))**(N-k) if k<N else 1)


def effects(x,t):
    # slot, placement, position, version, reference
    assert x.shape==(2,2,30,2,2) and 3<=t<=26
    m=x[...,1]-x[...,0]
    z=m[...,1]-m[...,0]
    a=z[:,:,t]
    b=z[:,:,t-1]+z[:,:,t+1]
    return np.stack([2*a,b,2*a-b,m[:,:,t,0],m[:,:,t,1]],axis=2).astype(np.int64)


def group(m,p,key,x):
    z=x.reshape(-1,5)
    a,b,l,old,new=z.T
    pos=int(((x[...,0].sum((1,2))>0)&(x[...,2].sum((1,2))>0)).sum())
    q=4*Q*len(z)
    return dict(method=m,panel=p,part=key,sites=len(x),views=len(z),hits=pos,
                delta=int(a.sum())/q,neighbors=int(b.sum())/q,local=int(l.sum())/q,
                home_before=int((old<0).sum()),home_after=int((new<0).sum()),
                donor_before=int((old>0).sum()),donor_after=int((new>0).sum()),
                reversals=int(((old<0)&(new>0)).sum()))


def gates(whole,parts):
    result={}
    for panel in 'BI':
        h,u,r,t=[next(v for v in whole if v['panel']==panel and v['method']==k) for k in 'HURT']
        ok=u['hits']>18 and u['delta']>0 and u['local']>0
        passed=upper(h['hits'])<=F(1,40)
        stable=all(v['delta']>0 and v['local']>0 for v in parts
                   if v['method']=='H' and v['panel']==panel)
        controls=h['hits']>max(r['hits'],t['hits'])
        result[panel]=dict(usable=ok,bound=passed,stable=stable,controls=controls,
                           success=ok and passed and stable and controls)
    result['joint']=all(v['success'] for v in result.values())
    return result


def score(raw):
    positions,whole,parts=[],[],[]
    for a,m in enumerate('HCDURT'):
        for c,p in enumerate('BI'):
            allx=[]
            for i in range(36):
                d,s=12+i//3,i%3
                t=3+8*s+int(np.random.default_rng([261231137,d,s]).integers(0,8))
                x=effects(raw[a,i,c],t)
                allx.append(x)
                v=group(m,p,'site',x[None])
                positions.append(dict(draw=d,stratum=s,site=t,**v))
            x=np.stack(allx)
            row=group(m,p,'all',x)
            whole.append(dict(**row,upper=float(upper(row['hits']))))
            for key,values in [('first',x[:18]),('last',x[18:]),('0ms',x[:,:,:1]),('30ms',x[:,:,1:])]:
                parts.append(group(m,p,key,values))
    return dict(positions=positions,summary=whole,views=parts),gates(whole,parts)


def main(check):
    start=time.process_time()
    rows,decisions=score(load())
    hashes={}
    for k,v in [*rows.items(),('gates',decisions)]:
        name='s137-'+k+('.json' if k=='gates' else '.csv')
        output(name,encode(v) if k=='gates' else tab(v),check)
        hashes[name]=digest(name)
    output('s137-ledger.json',encode(dict(match=digest('s137-match.json'),outputs=hashes)),check)
    print('PASS S137 score',digest('s137-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
