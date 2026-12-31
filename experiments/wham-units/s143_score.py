"""Full-rank pairing using exact raw and additive-adjusted permutation numerators."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s143_source import P,sha,dump,save,table,INDEX,L,S,METHODS,PANELS,CLOCKS,sealed

VIEWS=[(0,1,i,j) for i,j in np.ndindex(2,2)]+[(0,0,0,1),(1,1,0,1)]
BASE=2*L*S
DEN=132*4*2*BASE


def product(m1,m2):
    # The two recording slots are stacked without crossing them.
    return m1.reshape(12,-1)@m2.reshape(12,-1).T


def matrices(x,a,t):
    vals=np.empty((6,5,6,2,12,12),dtype=np.int64)
    ctrl=np.empty((6,5,6,12,12))
    for m in range(6):
        for j,(s,f,k,l) in enumerate(VIEWS):
            def side(v,p,group,clock):
                return v[m,group,p,:,:,clock]
            def pair(v,p,q):
                left=side(v,p,s,k) if p!=2 else side(v,0,s,k)-side(v,1,s,k)
                right=side(v,q,f,l) if q!=2 else side(v,0,f,l)-side(v,1,f,l)
                return left,right
            for g,(p,q) in enumerate(((0,0),(0,1),(1,0),(1,1),(2,2))):
                u,v=pair(x,p,q)
                au,av=pair(a,p,q)
                pu,pv=pair(t,p,q)
                vals[m,g,j,0]=S*product(u,v)
                vals[m,g,j,1]=product(au,v)
                assert np.array_equal(vals[m,g,j,1],product(u,av))
                ctrl[m,g,j]=product(pu,pv)/(2*L*(2 if g==4 else 1))
    def combo(v):
        return v[:,0]-v[:,1]-v[:,2]+v[:,3]
    assert np.array_equal(combo(vals),vals[:,4])
    assert np.max(abs(combo(ctrl)/2-ctrl[:,4]))<=1.e-8
    assert not np.any(vals[5,4]) and np.max(abs(ctrl[3:]))<=1.e-8
    return vals,ctrl


def summarize(a,div):
    s=a.trace().item()
    total=a.sum().item()
    return s/(12*div),(total-s)/(132*div),(12*s-total)/(132*div)


def signed(a):
    return int(12*np.trace(a)-a.sum())


def reference():
    rng=np.random.default_rng([261231143,1])
    return np.stack([np.arange(12)]+[rng.permutation(12) for _ in range(65535)])


def null(a,assign):
    sums=a[np.arange(12),assign].sum(axis=-1)
    assert sums[0]==a.trace()
    return int((sums>=sums[0]).sum())


def verdict(primary,tail,raw,clock,same,controls,partial,u,utail):
    criteria=dict(acoustic=100*u>=5*DEN and utail*40<=65536,
        adjusted=100*primary>=2*DEN,reference=tail*40<=65536,raw=raw>0,
        clocks=min(clock)>0,same=min(same)>0,margin=100*(primary-max([0,*controls]))>=DEN,
        time=partial>=.01)
    return dict(criteria=criteria,result='inconclusive' if not criteria['acoustic'] else
                'pass' if all(criteria.values()) else 'fail')


def gate(v,c,counts):
    y=lambda m,k=1:signed(v[m,4,:4,k].sum(axis=0))
    return verdict(y(0),int(counts[0,4,1]),y(0,0),[signed(h) for h in v[0,4,:4,1]],
        [signed(v[0,p,:4,1].sum(0)) for p in (0,3)],[y(3),y(4)],
        summarize(c[0,4,:4].mean(0),1)[2],y(2),int(counts[2,4,1]))


def energy(x,a,t,r):
    rows=[]
    for m,s,p,j in np.ndindex(6,2,2,2):
        key=(m,s,p,slice(None),slice(None),j)
        u=x[key]
        flat=u[...,INDEX[0],INDEX[1]].reshape(-1,29)
        ties=(np.diff(np.sort(flat,axis=-1),axis=-1)==0).any(-1)
        dim=r[s,p,:,:,j]
        power=lambda v:float(np.sum(v*v)/(24*L))
        rows.append(dict(method=METHODS[m],source='AF'[s],panel='BI'[p],ms=j*30,rows=len(flat),
                         ties=int(ties.sum()),raw=power(u),adjusted=power(a[key]/S),
                         time=power(t[key]),min_dim=int(dim.min()),max_dim=int(dim.max())))
    return rows


def tables(v,c):
    summary,clocks,draws=[],[],[]
    assign=reference()
    counts=np.empty((6,5,2),np.int64)
    for m,p in np.ndindex(6,5):
        unit=BASE*(2 if p==4 else 1)
        ident=dict(method=METHODS[m],pair=PANELS[p])
        for j in range(7):
            if j==6:
                raw,adj=v[m,p,:4].sum(0)
                trim=c[m,p,:4].mean(0)
                div=4*unit
            else:
                raw,adj=v[m,p,j]
                trim=c[m,p,j]
                div=unit
            line=dict(**ident)
            for name,val,d in [('raw',raw,div),('adjusted',adj,div),('time',trim,1)]:
                line[name],line[name+'_null'],line[name+'_delta']=summarize(val,d)
                if m==5:
                    assert abs(line[name+'_delta'])<=1.e-8
            if j!=6:
                clocks.append(dict(**line,view=CLOCKS[j]))
                continue
            counts[m,p]=null(raw,assign),null(adj,assign)
            nr,na=map(int,counts[m,p])
            summary.append(dict(**line,raw_count=nr,raw_p=nr/65536,adjusted_count=na,adjusted_p=na/65536))
            if p==4:
                for i in range(12):
                    def rowdiff(a,d):
                        return float((12*a[i,i]-a[i].sum())/(11*d))
                    draws.append(dict(method=METHODS[m],draw=i+12,raw=rowdiff(raw,div),
                                      adjusted=rowdiff(adj,div),time=rowdiff(trim,1)))
    return dict(summary=summary,clocks=clocks,draws=draws,gates=gate(v,c,counts))


def main(check):
    start=time.process_time()
    _,x,a,t,r=sealed()
    v,c=matrices(x,a,t)
    name='s143-matrices.npz'
    if check:
        with np.load(P/name,allow_pickle=False) as z:
            assert np.array_equal(z['integer'],v) and np.max(abs(z['time']-c))<=1.e-8
    else:
        with (P/name).open('xb') as f:
            np.savez_compressed(f,integer=v,time=c)
    outputs={name:sha(name)}
    result=tables(v,c)
    result['energy']=energy(x,a,t,r)
    for k,rows in result.items():
        n='s143-'+k+('.json' if k=='gates' else '.csv')
        save(n,dump(rows) if k=='gates' else table(rows),check)
        outputs[n]=sha(n)
    save('s143-ledger.json',dump(dict(lock=sha('s143-lock.json'),outputs=outputs)),check)
    print('PASS S143 score',sha('s143-ledger.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
