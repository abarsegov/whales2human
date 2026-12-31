"""S127 second implementation from path indices, adaptive moments and two-atom integration."""
from pathlib import Path
from collections import Counter
from itertools import product
import sys,time,math
import numpy as np
from scipy.integrate import quad
from scipy.stats import binomtest
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
from s125_verify import retrieve,load
from s119_verify import fun
from s127_lock import fit as perturb

PRIOR='9e6d92a50bdaaad89e5213235fd43bf7ca44bf7b5a8fb6c53f1abcc05e5aab34'
NAMES='JPLUTRQE'
BOUND=[0.,.025,.05,.2,.6,1.]
MAX=0.


def close(a,b):
    global MAX
    assert a.shape==b.shape and np.isfinite(b).all() and np.isfinite(a).all()
    err=float(abs(a-b).max())
    MAX=max(MAX,err)
    assert err<=1.e-8,err


def get(tag):
    return iter(old.get('s127-'+tag+'.csv'))


def sources():
    v=old.read('s127-ledger.json')
    lock=old.read('s127-lock.json')
    assert old.sha('s127-lock.json')==v['lock']
    assert lock['prior']==PRIOR==old.sha('s126-ledger.json')
    prev=old.read('s126-ledger.json')
    assert prev['lock']==old.sha('s126-lock.json')
    pin=old.read('s126-lock.json')
    assert pin['prior']==old.sha('s125-ledger.json')
    assert pin['alignment']==dict(native=480,central=240,noise_pairs=48,aligned_samples=104000,
            shift_samples=480,rate=16000,archived_layouts=240,converted=480,changed=1,maximum=2.**-51)
    assert len(v['outputs'])==4 and len(lock['files'])==5 and len(lock['code'])==4
    for items in [v['outputs'],lock['files'],lock['code'],prev['outputs'],pin['sources'],pin['code'],pin['files']]:
        for k,h in items.items():
            assert old.sha(k)==h,k
    z,truth,prior=retrieve()
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        raw,ids=old.verify_paths(p)
    x=raw.reshape(24,2,4,30).swapaxes(1,2)/5000
    assert np.array_equal(np.sign(x),truth)
    rank=load('s121-ranks.npy')[3,0]
    us=rank[ids].sum(2).reshape(24,2,4,30).swapaxes(1,2)
    def quant(v):
        return np.digitize(v,[-23041,0,23041])
    v=z['vote']+1
    l=quant(z['L'])
    mag=np.digitize(abs(us),[11520.5,23041,34561.5])
    obs=np.array([3*l+v,v,l,3*mag+z['four']+1,quant(z['T'])])
    idx=np.arange(30)
    np.random.Generator(np.random.PCG64([261231127,0])).shuffle(idx)
    data=np.concatenate([obs,np.take(obs[:1],idx,axis=-1)])
    assert np.array_equal(data,load('s127-codes.npy'))
    assert np.array_equal(load('s125-call.npy'),z['vote']*np.array(
        [prior['splits'][int(d<12)]['h'] for d in range(24)])[:,None,None,None])
    return data,x


def physical_table():
    basis=[]
    widths=[]
    for sign in [-1,1]:
        for lo,hi in zip(BOUND,BOUND[1:]):
            w=hi-lo
            widths.append(w/2)
            avg=[quad(lambda z:fun(sign*z)**k,lo,hi,epsabs=1e-14)[0]/w for k in [1,2]]
            basis.append([sign,1.,*avg])
    return np.array(widths),np.array(basis)


def calibrated(x,codes):
    prior,vec=physical_table()
    ix=np.digitize(abs(x),BOUND[1:-1],right=True)+np.where(x<0,0,5)
    expected=np.empty((*codes.shape,4))
    rows=get('emissions')
    occupancy=get('occupancy')
    sealed=load('s127-moments.npy')
    for split in [0,1]:
        train=np.arange(12)+12*split
        te=np.arange(12)+12*(1-split)
        y=ix[train,3].ravel()
        for j,k in enumerate([12,3,4,12,4]):
            n=Counter(zip(y,codes[j,train,3].ravel()))
            b=np.array([[n[i,g] for g in range(k)] for i in range(10)])
            a=np.array([[(2*r+1)/(2*sum(row)+k) for r in row] for row in b])
            old.verify(next(occupancy),split=split,method=NAMES[j],cells=10*k,empty=int((b==0).sum()),
                       empty_bins=int((b.sum(1)==0).sum()),empty_codes=int((b.sum(0)==0).sum()))
            marginal=prior@a
            for i,g in product(range(10),range(k)):
                old.verify(next(rows),split=split,method=NAMES[j],physical=i,code=g,number=int(b[i,g]),
                           emission=a[i,g],marginal=marginal[g])
            moments=np.array([np.average(vec,axis=0,weights=prior*col) for col in a.T])
            expected[j,te]=moments[codes[j,te]]
            if j==0:
                expected[-1,te]=moments[codes[-1,te]]
        fake=x.copy()
        fake[te]=-.77
        fake[train,:3]=.21
        # Exercise the production fit with all held calibration labels destroyed.
        observed=perturb(codes.astype(np.int8),fake,split)
        close(observed[0],sealed[:,te])
        close(observed[1],load('s127-paths.npy')[:,te])
    assert next(occupancy,None) is None and next(rows,None) is None
    close(expected,sealed)
    exact=np.stack([np.sign(x),np.ones_like(x),fun(x),fun(x)**2],axis=-1)
    return np.concatenate([expected,vec[ix][None],exact[None]])


def masses(moments):
    # Represent every moment pair by mass on +/-sqrt(q). Integrating the
    # product of bilinear transition factors needs no moments above order two.
    r=np.sqrt(moments[...,1::2])
    prob=(1+moments[...,::2]/r)/2
    assert prob.max()<=1+1e-12 and prob.min()>=-1e-12
    a,b=prob[...,0,:],1-prob[...,0,:]
    for j in range(1,30):
        c=.8*r[...,j-1,:]*r[...,j,:]
        p=prob[...,j,:]
        a,b=p*((1-c)*a+(1+c)*b),(1-p)*((1+c)*a+(1-c)*b)
    result=np.log(a+b)
    close(result[:6],load('s127-paths.npy'))
    return result


def locality(obs,x):
    checks=get('local')
    clean=True
    for arm,u in [('J',obs[1]),('U',obs[3]%3)]:
        for s,h in product([0,1],[-1,1]):
            signs=[]
            for j in range(s,30,2):
                if j+h in range(30):
                    signs.extend(((u[:,3,:,j]-1)*x[:,3,:,j+h]).ravel())
            n=sum(1 for a in signs if a!=0)
            k=sum(1 for a in signs if a>0)
            p=binomtest(k,n).pvalue if n else 1.
            old.verify(next(checks),channel=arm,anchor=s,step=h,total=len(signs),used=n,same=k,opposite=n-k,
                       p=p,reject=int(p<=.00125))
            clean=clean and p>.00125
    assert next(checks,None) is None
    return bool(clean)


def count(values):
    # Direct enumeration of all sign assignments, in blocks of up to 64 x 4096.
    observed=sum(values)
    half=np.array(list(product((-1,1),repeat=12)),dtype=np.int64)
    first=half@values[:12]
    if len(values)==12:
        return int((first>=observed).sum())
    last=half@values[12:]
    return sum(int((block[:,None]+last[None,:]>=observed).sum()) for block in np.split(first,64))


def grade(scores,clean):
    pairs=get('draws')
    tests=get('tests')
    success={}
    def fixed(x):
        return int(math.copysign(math.floor(abs(x)*10**8+.5),x))
    for name,data in zip(NAMES,scores):
        gs=[]
        gi=[]
        for d,z in enumerate(data):
            gs.append(sum((p[0]-p[1])-(q[0]-q[1]) for p,q in zip(z[0],z[2])))
            gi.append(sum(p[0]-q[0] for p,q in zip(z[0],z[3])))
            old.verify(next(pairs),method=name,draw=d,split=int(d<12),gs=gs[-1],gi=gi[-1],
                       gs_integer=fixed(gs[-1]),gi_integer=fixed(gi[-1]))
        success[name]=[]
        for tag,vals in [('GS',gs),('GI0',gi[12:]),('GI1',gi[:12])]:
            n=len(vals)
            raw=list(map(fixed,vals))
            k=count(raw)
            a=sum(gs[12:]) if tag=='GS' else None
            b=sum(gs[:12]) if tag=='GS' else None
            passed=sum(raw)>0 and k/(2**n)<=.025 and (tag!='GS' or min(a,b)>0)
            success[name].append(bool(passed))
            old.verify(next(tests),method=name,test=tag,gs0=a,gs1=b,n=n,total=sum(vals),
                       wins=int(sum(x>0 for x in vals)),losses=int(sum(x<0 for x in vals)),
                       rounded_sum=sum(raw),tail=k,p=k/(2**n),loss=sum(math.log1p(math.exp(-v)) for v in vals)/n,
                       passed=int(passed))
    assert next(pairs,None) is next(tests,None) is None
    good=all(success['E']+success['U'][1:])
    negatives=all(not success[j][0] and not all(success[j][1:]) for j in 'RT')
    assert old.read('s127-gates.json')==dict(methods=success,local=clean,positives=good,negatives=negatives,
             primary=good and negatives and clean and all(success['J']),unit_claim=False)


def main():
    tic=time.process_time()
    obs,x=sources()
    scores=masses(calibrated(x,obs))
    grade(scores,locality(obs,x))
    assert old.MAXERR<=1e-8
    print('PASS S127 independent integration, labels, clocks, locality and exhaustive swaps. Worst',
          max(MAX,old.MAXERR),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
