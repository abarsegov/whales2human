"""Independent S98 checker using stored witnesses. No optimization required."""
import numpy as np
from scipy.linalg import svd
from threadpoolctl import threadpool_limits
from pathlib import Path
import time,sys,csv,json,hashlib,statistics,itertools
ROOT=Path(__file__).resolve().parent
ARMS=('H','H4','D','D4','U','T')
PANELS='GRFY'


def sha(n):
    h=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def doc(n):
    return json.loads((ROOT/n).read_bytes())


def csvfile(v):
    with (ROOT/('s98-'+v+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def hashes():
    a=doc('s98-ledger.json')
    for k,v in {**a['inputs'],**a['outputs']}.items():
        assert sha(k)==v,k
    assert a['inputs']['s96-ledger.json']=='64017948be56da538bc4662ab3fe390d9d0ffaf13aff4dda62c934cb12f1cd06'
    assert a['inputs']['s97-ledger.json']=='d8ced7aac94ec0af578613b9959e9e182405469f60dd343026a1427f430bb4a8'
    meta=[]
    for q in (96,97):
        p=f's{q}-'
        assert doc(p+'ledger.json')['model' if q==97 else 'lock']==sha(p+'lock.json')
        lock=doc(p+'lock.json')
        assert lock['events']==a['inputs'][p+'events.npz']
        assert lock['seal']==sha(p+'seal.json')
        assert doc(p+'seal.json')['truth']==sha(p+'truth.json')
        data=doc(p+'truth.json')
        ids=np.random.Generator(np.random.PCG64([26123100+q,24,91])).permutation(384)
        assert np.array_equal(ids,np.ravel(data['index']))
        meta.append((ids,data['settings']))
    return meta


def rows(bank,meta,d,c,r):
    index,cfg=meta
    j=16*d+4*c+r
    pair=[int(index[j]),int(index[j+2])]
    t=cfg[d][r]['samples']
    actual=np.array([bank[str(i)+'_'+a] for a in ('ac','wh') for i in pair])
    assert actual.shape==(4,30)
    for v,expected in zip(actual.T,t):
        assert max(v)-min(v)<=98784000
        assert max(abs(v-88200*expected))<=49392000
    assert np.all(actual[:,1:]>actual[:,:-1])
    values={a:[bank[str(i)+'_'+a] for i in pair] for a in 'HDUT'}
    s=cfg[d][r]['delays'][c]
    assert len(s)==30 and all(v!=0 for v in s)
    values['sign']=np.array([1. if v>0 else -1. for v in s])
    return values


def coordinates(x,a):
    # The final common scale cancels in the interpolation map.
    parts=[]
    for j in (0,1):
        src=x[0][a[0]][j]
        mean=src.sum(axis=0)/30
        size=np.sqrt(np.sum((src-mean)**2))
        parts.append((np.vstack([v[a[0]][j] for v in x])-mean)/size)
    z=parts[0]+parts[1]
    z-=z[:30].sum(0)/30
    _,s,V=svd(z[:30].T,full_matrices=False,lapack_driver='gesvd')
    rank=sum(v>1e-9*s[0] for v in s)
    assert min(abs(np.log10(np.maximum(s/s[0],1e-99))+9))>np.log10(2)
    if len(a)>1:
        assert rank>=4 and s[4]<(1-1e-8)*s[3]
        rank=4
    assert 1<=rank<=29
    V=V[:rank].T
    W=np.column_stack([V,np.ones(30)/np.sqrt(30)])
    cross=np.dot(z[30:],z[:30].T)
    later=np.column_stack([np.dot(cross,V)/(s[:rank]**2),np.ones(60)/np.sqrt(30)])
    return W,np.vstack([W,later])


def certificate(x,y,r,a,audit):
    W,E=coordinates(x,a)
    assert int(r['rank'])==W.shape[1]-1
    source=audit[:30]
    cut=audit[30]
    m=audit[31:121]
    u=audit[121:]
    assert np.isfinite(audit).all()
    b=W.T@source
    values=E@b
    scale=max(1.,2*max(abs(values[:30])))
    err=max(abs(values[:30]-source))
    slopes=np.r_[np.full(30,2.),np.full(60,4.)]
    lower=max(0.,min(slopes*y*(values-cut))/scale)
    assert min(m)>=0 and sum(m)>0
    balance=sum(m*y)
    weight=sum(m/slopes)
    # Force balanced positive and negative weights in a separate calculation.
    fixed=m.copy()
    fixed[y>0]*=m[y<0].sum()/m[y>0].sum()
    fixed/=sum(fixed/slopes)
    eq=E.T@(fixed*y)-W.T@u
    residual=max(abs(balance),abs(1-weight),err,max(abs(eq)),max(abs(source))-.5)
    assert residual<1e-7 and float(r['residual'])<1e-7
    # Since W has orthonormal columns, the equality error costs
    # at most sqrt(30)/2 times the Euclidean norm of its residual.
    upper=.5*(np.linalg.norm(u,ord=1)+np.sqrt(30)*np.linalg.norm(eq))
    gap=upper-lower
    assert -1e-8<=gap<=1e-6
    assert abs(lower-float(r['low']))<1e-7 and abs(upper-float(r['high']))<1e-7
    clean=int(lower>=.4) if lower>=.4 or upper<.4 else -1
    positive=int(lower>1e-6) if lower>1e-6 or upper<=1e-6 else -1
    assert (clean,positive)==(int(r['clean']),int(r['separable']))
    return gap,residual


def tables(rows):
    raw=csvfile('draws')
    sums=csvfile('summary')
    assert len(raw)==576 and len(sums)==24
    draws={(r['arm'],r['panel'],int(r['draw'])):r for r in raw}
    assert len(draws)==576
    for (a,p,d),val in draws.items():
        sub=[r for r in rows if r['panel']==p and int(r['draw'])==d and r['arm']==a]
        assert len(sub)==2 and {v['source'] for v in sub}=={'0','1'}
        for k in ('clean','separable'):
            flags=[int(v[k]) for v in sub]
            assert int(val[k])==(0 if 0 in flags else min(flags))
        for k in ('low','high'):
            assert float(val[k])==min(float(r[k]) for r in sub)
    lookup={}
    for r in sums:
        a,p=r['arm'],r['panel']
        ranks=[int(v['rank']) for v in rows if v['arm']==a and v['panel']==p]
        assert (int(r['minrank']),int(r['maxrank']),int(r['interpolating']))==(min(ranks),max(ranks),ranks.count(29))
        t=[draws[a,p,d] for d in range(24)]
        for k in ('low','high'):
            assert abs(float(r['median_'+k])-statistics.median(float(v[k]) for v in t))<1e-12
        for name,key,number in [('clean','clean',1),('separable','separable',1),('uncertain','clean',-1),('near_zero','separable',-1)]:
            assert int(r[name])==sum(int(v[key])==number for v in t)
        assert sum(v['clean']==draws[a,'G',d]['clean']=='1' for d,v in enumerate(t))==int(r['also_G'])
        lookup[a,p]=int(r['clean'])
    assert len(lookup)==24
    counts={a:lookup[a,'G'] for a in ARMS}
    ambiguous=sum('-1' in (r['clean'],r['separable']) for r in rows)
    cross={v:0 for v in ('00','01','10','11')}
    for d in range(24):
        k=draws['H','G',d]['clean']+draws['D','G',d]['clean']
        if k in cross:
            cross[k]+=1
    ok=not ambiguous and counts['U']>=20 and counts['H']>=20 and counts['T']<=1 and lookup['H','Y']<=1
    assert doc('s98-gates.json')==dict(complete=not ambiguous,ambiguous=ambiguous,counts=counts,
                                       cross=cross,shuffled=lookup['H','Y'],feasible=ok)


def main():
    start=time.process_time()
    m1,m2=hashes()
    audits=csvfile('bounds')
    with np.load(ROOT/'s98-certs.npz',allow_pickle=False) as archive:
        cert=archive['witness']
    assert cert.shape==(1152,151) and len(audits)==1152
    i=0
    errors=[]
    with np.load(ROOT/'s96-events.npz',allow_pickle=False) as old,np.load(ROOT/'s97-events.npz',allow_pickle=False) as new:
        for d in range(24):
            test=[[rows(new,m2,d,c,r) for r in range(2)] for c in range(3)]
            for j in (0,1):
                first=rows(old,m1,d,0,j)
                assert len(set(first['sign']))==2
                for p in PANELS:
                    x=[first]+test[dict(G=0,R=1,F=2,Y=0)[p]]
                    y=[]
                    for k,data in enumerate(x):
                        s=data['sign']
                        if p=='Y':
                            g=np.random.Generator(np.random.PCG64([26123198,d,j*10+k]))
                            s=s[g.permutation(30)]
                        y.extend(s)
                    for a in ARMS:
                        row=audits[i]
                        assert (int(row['draw']),int(row['source']),row['panel'],row['arm'])==(d,j,p,a)
                        errors.append(certificate(x,np.asarray(y),row,a,cert[i]))
                        i+=1
    tables(audits)
    assert i==1152
    print('PASS S98 independent 1152 bounds, 576 draws, 24 summaries, gates, max interval and residual',
          np.max(errors,axis=0),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if sys.argv[1:] or not __debug__:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
