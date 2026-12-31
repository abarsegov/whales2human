"""Compare neighborhoods using the whole draw as the re-pairing unit."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s142_graph import P,sha,read,save,table,dump,array,METHODS,N,K,locked
SCALE=100000000
DEN=132*4*SCALE
CLOCKS=['A0F0','A0F30','A30F0','A30F30','A0A30','F0F30']


def adjust(e):
    col=e.sum(axis=-2)-K
    fit=K/(N-1)+(col[...,None]+(N-1)*col[...,None,:])/(N*(N-2))
    x=e-fit
    x[...,np.arange(N),np.arange(N)]=0
    for axis in (-1,-2):
        assert np.max(abs(x.sum(axis=axis)))<1.e-9
    return x


def scores(e):
    raw=e.reshape(6,2,2,12,2,2,900)
    resid=adjust(e).reshape(raw.shape)
    out=np.empty((6,2,2,6,2,12,12),dtype=np.int64)
    views=[(0,1,i,j) for i,j in np.ndindex(2,2)]+[(0,0,0,1),(1,1,0,1)]
    for m,p,q in np.ndindex(6,2,2):
        for h,(a,b,u,v) in enumerate(views):
            for k,x in enumerate((raw,resid)):
                left=x[m,a,p,:,:,u].reshape(12,-1)
                right=x[m,b,q,:,:,v].reshape(12,-1)
                y=(left@right.T)/(2*N*K)
                out[m,p,q,h,k]=np.rint(y*SCALE).astype(np.int64)
    return out


def reference():
    gen=np.random.default_rng([261231142,1])
    return np.stack([np.arange(12)]+[gen.permutation(12) for _ in range(65535)])


def signed(m):
    return int(12*np.trace(m)-m.sum())


def describe(m,n=1):
    diag=int(m.trace())
    return (diag/(12*n*SCALE),(int(m.sum())-diag)/(132*n*SCALE),signed(m)/(132*n*SCALE))


def null(m,perms):
    assigned=m[np.arange(12),perms].sum(-1)
    assert assigned[0]==m.trace()
    return int(np.count_nonzero(assigned>=assigned[0]))


def choose(h,hu,tail,clocks,best,u,utail):
    control=u*100>=5*DEN and utail*40<=65536
    ok=(min(h,hu)*100>=2*DEN and tail*40<=65536 and min(clocks)>0 and
        (h-best)*100>=DEN)
    return 'inconclusive' if not control else 'pass' if ok else 'fail'


def decisions(v,counts):
    panels={}
    for i,panel in enumerate('BI'):
        entry=lambda m,p,q,k=1:signed(v[m,p,q,:4,k].sum(0))
        others=[0,entry(3,i,i),entry(4,i,i),entry(0,0,1),entry(0,1,0)]
        clocks=[signed(a) for a in v[0,i,i,:4,1]]
        panels[panel]=choose(entry(0,i,i),entry(0,i,i,0),counts[0,i,i],clocks,
                             max(others),entry(2,i,i),counts[2,i,i])
    return dict(**panels,joint=all(x=='pass' for x in panels.values()))


def boundaries(d):
    a=d.copy()
    a[...,np.arange(N),np.arange(N)]=np.iinfo(np.int64).max
    ordered=np.sort(a,axis=-1)
    gap=ordered[...,3]-ordered[...,2]
    rows=[]
    for m,s,p,j in np.ndindex(6,2,2,2):
        x=gap[m,s,p,:,:,j]
        rows.append(dict(method=METHODS[m],source='AF'[s],panel='BI'[p],ms=30*j,
                         rows=x.size,tied=int((x==0).sum()),within_one=int((x<=1).sum())))
    return rows


def summarize(v,d):
    perms=reference()
    counts=np.empty((6,2,2),np.int64)
    summary,clocks,draws=[],[],[]
    for m,p,q in np.ndindex(6,2,2):
        item=dict(method=METHODS[m],left='BI'[p],right='BI'[q])
        u=v[m,p,q]
        for h,name in enumerate(CLOCKS):
            a,b,c=describe(u[h,0])
            x,y,z=describe(u[h,1])
            clocks.append(dict(**item,view=name,raw=a,raw_null=b,raw_delta=c,
                               adjusted=x,adjusted_null=y,delta=z))
        raw,adj=u[:4].sum(axis=0)
        a,b,c=describe(raw,4)
        x,y,z=describe(adj,4)
        exceed=null(adj,perms)
        counts[m,p,q]=exceed
        summary.append(dict(**item,raw=a,raw_null=b,raw_delta=c,adjusted=x,adjusted_null=y,delta=z,
                            exceed=exceed,p=exceed/65536))
        if m==5:
            assert z==c==0 and exceed==65536
        if p==q:
            for i in range(12):
                def one(t):
                    return int(12*t[i,i]-t[i].sum())/(44*SCALE)
                draws.append(dict(method=METHODS[m],panel='BI'[p],draw=i+12,raw_delta=one(raw),delta=one(adj)))
    return dict(summary=summary,clocks=clocks,draws=draws,ties=boundaries(d),gates=decisions(v,counts))


def main(check):
    start=time.process_time()
    d,e=locked()
    mat=scores(e)
    save('s142-matrices.npy',array(mat),check)
    result=summarize(mat,d)
    out={'s142-matrices.npy':sha('s142-matrices.npy')}
    for name,data in result.items():
        key='s142-'+name+('.json' if name=='gates' else '.csv')
        save(key,dump(data) if name=='gates' else table(data),check)
        out[key]=sha(key)
    save('s142-ledger.json',dump(dict(lock=sha('s142-lock.json'),outputs=out)),check)
    print('PASS S142 score',sha('s142-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
