"""S110 deterministic design certificates for a calibrated scalar response."""
import csv,hashlib,io,itertools,json,math,sys,time
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtri,ndtr

ROOT=Path(__file__).resolve().parent
WIDTH=(125.,12.5)
ERROR=(0.,3.125,31.25)
SIGMA=(.25,1.)
GRID=(30,60,120,240,480,960,1440,1920,3840)
SOURCES=['s110-plan.md','s110_score.py','s110_examples.py','s110_verify.py']
LEDGER='7fc259aac1da11b535020e2c2cf0711196fd0e66686bb6b98eb64b3b2556d727'
Z=float(ndtri(.95))

def digest(n):
    g=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        while b:=f.read(2**20):
            g.update(b)
    return g.hexdigest()


def read(n):
    return json.loads((ROOT/n).read_bytes())


def encode(x):
    return (json.dumps(x,indent=1,allow_nan=False)+'\n').encode()


def tab(rows):
    o=io.StringIO()
    w=csv.DictWriter(o,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return o.getvalue().encode()


def output(name,buf,check):
    if check:
        assert (ROOT/name).read_bytes()==buf,name
    else:
        with (ROOT/name).open('xb') as fp:
            fp.write(buf)



def pins():
    old=read('s109-ledger.json')
    ref=read('s109-lock.json')
    kv={'s109-ledger.json':LEDGER,'s109-lock.json':old['lock']}
    for b in (102,99):
        name=f's{b}-truth.json'
        kv[name]=ref[name]
    assert all(digest(n)==s for n,s in kv.items())
    return {**kv,**{n:digest(n) for n in SOURCES}}


def layouts():
    for b in (102,99):
        source=read(f's{b}-truth.json')['settings']
        pool=[]
        for d,r in np.ndindex(24,2):
            x=np.array(source[d][r]['delays'][3])*1000
            seed=int('261231'+str(b))
            ref=np.random.default_rng([seed,d,100*r+7]).uniform(-1,1,30)*5000
            assert x.shape==(30,) and np.max(abs(x-ref))<1.e-9
            pool.append(x)
            yield f'S{b}',2*d+r,np.sort(x)
        yield f'S{b}',-1,np.sort(np.concatenate(pool))
    for n in GRID:
        yield 'grid',-1,(5000*(2*np.arange(n)+1-n))/n


def project(x,k,w,delta):
    """Solve one projection in the narrow neighborhood where deficits can be positive."""
    a=w-delta
    if k==0 or k==len(x):
        return 0.,None
    left,right=x[k-1],x[k]
    gap=float(right-left)
    if gap>=2*a:
        return 0.,gap
    ll=x[np.searchsorted(x,right-2*a):k]
    rr=x[k:np.searchsorted(x,left+2*a,side='right')]
    # Use local coordinates at the left endpoint for numerical accuracy.
    p=ll-left+a
    q=rr-left-a
    def balance(t):
        return np.maximum(0,p-t).sum()-np.maximum(0,t-q).sum()
    t=brentq(balance,gap-a,a,xtol=1e-13,rtol=1.e-14)
    u=np.maximum(0,p-t)/w
    v=np.maximum(0,t-q)/w
    assert abs(u.sum()-v.sum())<1.e-9 and u[-1]>0 and v[0]>0
    assert max(u[-1],v[0])<=2+1.e-12
    # Every active pair is tight. Check the two factors separately.
    assert np.max(abs((w*u-p+t)[u>0]))<1.e-9
    assert np.max(abs((w*v+q-t)[v>0]))<1.e-9
    rampL=np.clip((ll-left-delta-t)/w,-1,1)
    rampR=np.clip((rr-left+delta-t)/w,-1,1)
    assert max(abs(rampL+1-u).max(),abs(rampR-1+v).max())<1.e-10
    return math.sqrt(u@u+v@v),gap


def power(d,sigma,K):
    if d==0:
        return .05,0.,None,None
    b=float(-ndtri(.05/K))
    def need(z):
        m=max(1,math.ceil(((z+ndtri(.8))*sigma/d)**2))
        assert ndtr(math.sqrt(m)*d/sigma-z)>=.8-1.e-12
        assert m==1 or ndtr(math.sqrt(m-1)*d/sigma-z)<.8+1.e-12
        return m
    return float(ndtr(d/sigma-Z)),float(ndtr(d/sigma-b)),need(Z),need(b)


def fixed(family,num,x,w,err):
    assert np.isfinite(x).all() and abs(x).max()<=5000 and (np.diff(x)>0).all()
    lo,zero,hi=map(int,np.searchsorted(x,[-2500.,0.,2500.]))
    spec=dict(family=family,path=num,N=len(x),width=w,delta=err)
    splits=[]
    for k in range(lo,hi+1):
        dist,g=project(x,k,w,err)
        splits.append(dict(**spec,k=k,gap=g,distance=dist))
    ds=[v['distance'] for v in splits]
    gaps=[v['gap'] for v in splits if v['gap'] is not None]
    common=dict(**spec,K=len(ds),coincident=ds.count(0.),worst=min(ds),max_gap=max(gaps,default=None),
                zero=ds[zero-lo])
    costs=[]
    for sigma in SIGMA:
        p,lb,r0,r1=power(min(ds),sigma,len(ds))
        costs.append(dict(**common,sigma=sigma,oracle_upper=p,scan_lower=lb,oracle_r=r0,scan_r=r1,
                          observations=None if r1 is None else r1*len(x)))
    return splits,costs


def advance(lo,hi,delta,positive):
    q=(lo+hi)*.5
    return (lo,min(hi,q+delta)) if positive else (max(lo,q-delta),hi)


def active(w,delta,sigma):
    candidates=[]
    for j in range(1,19):
        width=2*delta+(5000-2*delta)*.5**j
        b=min(2.,(width+4*delta+.25)/w)
        if b>=2:
            continue
        for r in range(1,65):
            safe=float(ndtr(math.sqrt(r)/sigma))**j
            if safe<=.8:
                continue
            margin=Z+float(ndtri(.8/safe))
            n=max(1,math.ceil(2*(sigma*margin/(2-b))**2))
            if n>4096:
                continue
            bound=safe*float(ndtr((2-b)*math.sqrt(n/2)/sigma-Z))
            assert bound>=.8-1.e-12
            candidates.append((j*r+2*n,j,r,n,width,b,safe,bound))
    best=min(candidates,default=(None,)*8)
    return dict(zip(('active_cost','rounds','scout_r','test_n','bracket','null_bound',
                     'locate_lower','active_lower'),best))

def reports(costs):
    summary=[]
    banks=[]
    for w,e,s in itertools.product(WIDTH,ERROR,SIGMA):
        subset=[a for a in costs if (a['width'],a['delta'],a['sigma'])==(w,e,s)]
        assert len(subset)==107
        key=dict(width=w,delta=e,sigma=s)
        g=[(a['observations'],a['N'],a['scan_r']) for a in subset
           if a['family']=='grid' and a['observations'] is not None]
        price,n,r=min(g,default=(None,None,None))
        opt=active(w,e,s)
        if e>=w:
            assert not g and opt['active_cost'] is None and all(a['worst']==0. for a in subset)
        summary.append(dict(**key,grid_n=n,grid_r=r,grid_cost=price,**opt,equivalent=int(e>=w)))
        for b in ['S102','S99']:
            draws=[a for a in subset if a['family']==b and a['path']!=-1]
            pool,=[a for a in subset if a['family']==b and a['path']==-1]
            assert len(draws)==48
            banks.append(dict(**key,archive=b,zero_hits=sum(i['zero']==0. for i in draws),
                         any_hits=sum(i['worst']==0. for i in draws),pool_cuts=pool['K'],
                         pool_hits=pool['coincident'],pool_gap=pool['max_gap'],pool_worst=pool['worst'],
                         pool_zero=pool['zero'],pool_scan=pool['scan_lower'],
                         pool_repeats=pool['scan_r'],pool_cost=pool['observations']))
    return summary,banks


def main(check):
    start=time.process_time()
    ref=pins()
    output('s110-lock.json',encode(ref),check)
    splits,costs=[],[]
    for family,n,x in layouts():
        for w,e in itertools.product(WIDTH,ERROR):
            f,c=fixed(family,n,x,w,e)
            splits+=f
            costs+=c
    summary,banks=reports(costs)
    assert len(costs)==1284 and len(summary)==12 and len(banks)==24
    public=[a for a in costs if a['family']=='grid']
    data=dict(splits=splits,costs=costs,grid=public,summary=summary,archives=banks)
    outputs={}
    for key,items in data.items():
        name='s110-'+key+'.csv'
        buf=tab(items)
        assert b'nan' not in buf and b',inf' not in buf
        output(name,buf,check)
        outputs[name]=digest(name)
    assert ref==pins()
    ledger=dict(lock=digest('s110-lock.json'),outputs=outputs,rows={k:len(v) for k,v in data.items()})
    output('s110-ledger.json',encode(ledger),check)
    cpu=time.process_time()-start
    assert cpu<600
    print('PASS S110 fixed and active design',digest('s110-ledger.json'),'splits',len(splits),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    main('--check' in sys.argv)
