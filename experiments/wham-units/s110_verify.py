"""Independent S110 audit. Pooled adjacent violators, Gaussian tails and integer searches."""
import csv,hashlib,math,itertools,json,time,sys,bisect
from pathlib import Path
from decimal import Decimal
from statistics import NormalDist
import numpy as np
from scipy.optimize import isotonic_regression

P=Path(__file__).resolve().parent
Z=NormalDist()
MAXERR=0.
VISITS=0
SIZES=(30,60,120,240,480,960,1440,1920,3840)
PAIRS=[(125.,0.),(125.,3.125),(125.,31.25),(12.5,0.),(12.5,3.125),(12.5,31.25)]


def verify(row,**fields):
    global MAXERR
    assert set(fields)==set(row)
    for k,v in fields.items():
        text=row[k]
        if v is None:
            assert text=='',(k,text)
        elif isinstance(v,str):
            assert v==text,(k,text,v)
        elif isinstance(v,(int,np.integer)):
            assert Decimal(text)==int(v),(k,text,v)
        else:
            err=abs(float(text)-v)
            if k in ('distance','worst','zero','pool_zero','pool_worst'):
                assert err<=1.e-8,(k,text,v)
            assert err<=1.e-7*max(1.,abs(v)),(k,text,v)
            MAXERR=max(MAXERR,err)


def sha(n):
    return hashlib.sha256((P/n).read_bytes()).hexdigest()


def read(n):
    return json.loads((P/n).read_bytes())


def read_tables():
    l=read('s110-ledger.json')
    h=read('s110-lock.json')
    assert l['lock']==sha('s110-lock.json') and len(h)==8
    for n,hx in {**h,**l['outputs']}.items():
        assert sha(n)==hx
    assert h['s109-ledger.json']=='7fc259aac1da11b535020e2c2cf0711196fd0e66686bb6b98eb64b3b2556d727'
    assert h['s109-lock.json']==read('s109-ledger.json')['lock']
    for b in [102,99]:
        n=f's{b}-truth.json'
        assert h[n]==read('s109-lock.json')[n]
    out={}
    assert len(l['outputs'])==len(l['rows'])==5
    for n,c in l['rows'].items():
        fn='s110-'+n+'.csv'
        assert fn in l['outputs']
        rows=list(csv.DictReader((P/fn).read_text().splitlines()))
        assert len(rows)==c
        out[n]=iter(rows)
    return out


def designs():
    for b,seed in [(102,261231102),(99,26123199)]:
        allx=[]
        old=read(f's{b}-truth.json')['settings']
        for number in range(48):
            d,r=divmod(number,2)
            raw=np.random.PCG64([seed,d,7+100*r]).random_raw(30)
            vals=[((int(u)>>11)*2.**-52-1)*5000 for u in raw]
            expected=old[d][r]['delays'][3]
            assert len(expected)==30 and max(abs(q-v*1000) for q,v in zip(vals,expected))<1.e-9
            allx.extend(vals)
            yield 'S'+str(b),number,sorted(vals)
        yield 'S'+str(b),-1,sorted(allx)
    for n in SIZES:
        yield 'grid',-1,[-5000+(i+.5)*10000/n for i in range(n)]


def distance(x,k,w,e):
    # Transform to a sorted sequence with at most one downward join.
    y=x.copy()
    y[:k]+=w-e
    y[k:]-=w-e
    ordered=isotonic_regression(y).x
    return float(np.linalg.norm(ordered-y))/w


def first(predicate):
    high=1
    while not predicate(high):
        high*=2
        assert high<=2**60
    lo=0
    while high-lo>1:
        mid=(lo+high)//2
        if predicate(mid):
            high=mid
        else:
            lo=mid
    return high


def static(tables,name,i,positions,w,e):
    global VISITS
    n=len(positions)
    assert len(set(positions))==n
    x=np.array(positions)
    cuts=range(bisect.bisect_left(positions,-2500),bisect.bisect_left(positions,2500)+1)
    key=dict(family=name,path=i,N=n,width=w,delta=e)
    dists=[]
    gaps=[]
    for k in cuts:
        q=distance(x,k,w,e)
        g=None if k in [0,n] else positions[k]-positions[k-1]
        if g is not None:
            gaps.append(g)
        assert (q==0)==(g is None or g+2*e>=2*w)
        verify(next(tables['splits']),**key,k=k,gap=g,distance=q)
        VISITS+=1
        dists.append(q)
    d=min(dists)
    k0=sum(v<0 for v in positions)
    info=dict(**key,K=len(cuts),coincident=sum(z==0 for z in dists),worst=d,
              max_gap=max(gaps,default=None),zero=dists[k0-cuts.start])
    z=Z.inv_cdf(.95)
    scan=Z.inv_cdf(1-.05/len(cuts))
    for sigma in [.25,1.]:
        if d>0:
            def prob(t,r):
                return 1-Z.cdf(t-d*math.sqrt(r)/sigma)
            u,v=prob(z,1),prob(scan,1)
            r0=first(lambda r:prob(z,r)>=.8)
            r1=first(lambda r:prob(scan,r)>=.8)
        else:
            u,v,r0,r1=.05,0.,None,None
        row=dict(**info,sigma=sigma,oracle_upper=u,scan_lower=v,oracle_r=r0,scan_r=r1,
                 observations=None if r1 is None else n*r1)
        verify(next(tables['costs']),**row)
        if name=='grid':
            verify(next(tables['grid']),**row)
        yield row



def adaptive(w,e,sigma):
    span=5000.
    options=[]
    cutoff=Z.inv_cdf(.95)
    for j in range(1,19):
        span=span/2+e
        guard=span+2*(e+.125)
        b=min(2.,(guard+2*e)/w)
        for r in range(1,65):
            p=Z.cdf(math.sqrt(r)/sigma)**j
            def lower(n):
                return p*(1-Z.cdf(cutoff-(2-b)/(sigma*math.sqrt(2/n))))
            if lower(4096)<.8:
                continue
            n=first(lambda m:lower(m)>=.8)
            options.append((r*j+2*n,j,r,n,span,b,p,lower(n)))
    out=min(options,default=[None]*8)
    return dict(zip('active_cost rounds scout_r test_n bracket null_bound locate_lower active_lower'.split(),out))


def audit():
    t=time.process_time()
    source=read_tables()
    store=[]
    for label,idx,x in designs():
        for w,e in PAIRS:
            store.extend(static(source,label,idx,x,w,e))
    assert len(store)==1284
    for (w,e),s in itertools.product(PAIRS,(.25,1.)):
        found=[z for z in store if z['width']==w and z['delta']==e and z['sigma']==s]
        opts=[z for z in found if z['family']=='grid' and z['scan_r']]
        g=min(opts,key=lambda z:(z['observations'],z['N'])) if opts else {}
        key=dict(width=w,delta=e,sigma=s)
        eq=int(e>=w)
        verify(next(source['summary']),**key,grid_n=g.get('N'),grid_r=g.get('scan_r'),
               grid_cost=g.get('observations'),**adaptive(w,e,s),equivalent=eq)
        for label in ['S102','S99']:
            parts=[z for z in found if z['family']==label]
            paths=parts[:-1]
            pool=parts[-1]
            assert len(paths)==48 and pool['path']==-1
            verify(next(source['archives']),**key,archive=label,
                   zero_hits=sum(a['zero']==0 for a in paths),
                   any_hits=sum(a['coincident']>0 for a in paths),
                   pool_cuts=pool['K'],pool_hits=pool['coincident'],pool_gap=pool['max_gap'],
                   pool_worst=pool['worst'],pool_zero=pool['zero'],pool_scan=pool['scan_lower'],
                   pool_repeats=pool['scan_r'],pool_cost=pool['observations'])
    assert all(next(z,None) is None for z in source.values())
    elapsed=time.process_time()-t
    assert elapsed<600
    print('PASS S110 isotonic projection',VISITS,'splits, 1284 costs, 12 active searches, worst absolute',MAXERR,'CPU',round(elapsed,1))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)>1:
        raise ValueError('Assertions required')
    audit()
