"""S127 deterministic observations, I-only supervised channel and frozen path scores."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.special import roots_legendre
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,output,encode,digest,tab,index
from s119_core import f,A
from s125_lock import features,halves,grouped,array
from s126_lock import pins as previous

PRIOR='9e6d92a50bdaaad89e5213235fd43bf7ca44bf7b5a8fb6c53f1abcc05e5aab34'
METHODS='JPLUTR'
SIZES=dict(J=12,P=3,L=4,U=12,T=4)
LIMIT=np.array([0.,125.,250.,1000.,3000.,5000.])/5000.
CODE=['s127-plan.md','s127_lock.py','s127_score.py','s127_examples.py']
FILES=['s127-codes.npy','s127-moments.npy','s127-paths.npy','s127-emissions.csv','s127-occupancy.csv']


def pins():
    assert digest('s126-ledger.json')==PRIOR
    known=read('s126-ledger.json')
    assert known['lock']==digest('s126-lock.json')
    lock=read('s126-lock.json')
    assert previous()=={k:lock[k] for k in ['prior','sources','code']}
    for n,h in {**lock['files'],**known['outputs']}.items():
        assert digest(n)==h,n
    assert lock['alignment']['central']==240 and lock['alignment']['converted']==480
    assert not any(m['primary'] for m in read('s126-gates.json')['readouts'].values())
    return dict(prior=PRIOR,code={k:digest(k) for k in CODE})


def physical():
    t=read('s99-truth.json')['settings']
    x=np.array([[r['delays'] for r in d] for d in t]).transpose(0,2,1,3)/5
    assert x.shape==(24,4,2,30) and abs(x).max()<1 and abs(x).min()>0
    return x


def classes(x):
    return np.searchsorted(LIMIT[1:],abs(x),side='left')+5*(x>0).astype(int)


def basis():
    a,b=LIMIT[:-1],LIMIT[1:]
    nodes,w=roots_legendre(128)
    z=a[:,None]+(b-a)[:,None]*((nodes+1)/2)
    v=f(z)
    prior=np.tile((b-a)*.5,2)
    m=v@(w/2)
    q=(v*v)@(w/2)
    assert .8*A*A<1 and (v>0).all() and (v<A).all() and np.allclose(f(-z),-v,atol=1e-14,rtol=0)
    assert abs((b-a)@m-1)<1e-12 and abs((b-a)@((v*z)@(w/2))-.5)<1e-12
    out=np.stack([np.repeat([-1.,1.],5),np.ones(10),np.r_[-m,m],np.tile(q,2)],axis=1)
    assert max(abs(prior@out[:,[0,2]]))<1e-12 and abs(prior.sum()-1)<1e-12
    return prior,out


def encode_view(v,l,t,acoustic,bands):
    b=lambda x:4*(x+46082)//92164
    u=4*abs(bands)//46082
    a=np.stack([3*b(l)+v+1,v+1,b(l),3*u+acoustic+1,b(t)])
    assert all(z.min()>=0 and z.max()<limit for z,limit in zip(a,SIZES.values()))
    perm=np.random.default_rng([261231127,0]).permutation(30)
    return np.concatenate([a,a[:1,...,perm]]).astype(np.int8)


def inputs():
    z=features()
    cal=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)
    band=grouped(cal[3,0],index(99)).sum(0)
    old=read('s125-lock.json')['splits']
    saved=np.load(ROOT/'s125-call.npy',allow_pickle=False)
    for j,r in enumerate(old):
        k=halves(j)[1]
        assert np.array_equal(saved[k],z['vote'][k]*r['h'])
    return encode_view(z['vote'],z['L'],z['T'],z['four'],band)


def table(y,z,k,prior,bench):
    count=np.zeros((10,k),int)
    np.add.at(count,(y.ravel(),z.ravel()),1)
    emission=(count+.5)/(count.sum(1,keepdims=True)+.5*k)
    joint=emission*prior[:,None]
    prob=joint.sum(0)
    means=(joint.T@bench)/prob[:,None]
    assert abs(prob.sum()-1)<1e-12 and np.max(abs(prob@means-prior@bench))<1.e-12
    return count,emission,prob,means


def forward(observed):
    assert observed.shape[-1]==4
    m,q=observed[...,::2],observed[...,1::2]
    assert (q>=m*m-1e-12).all() and (.8*q<1).all()
    h=np.zeros(m.shape[:-2]+(2,))
    logp=np.zeros_like(h)
    for j in range(m.shape[-2]):
        a=m[...,j,:]
        v=-.8*h*a
        assert (v>-1).all()
        logp+=np.log1p(v)
        h=(a-.8*h*q[...,j,:])/(1+v)
    return logp


def fit(codes,x,split):
    train,test=halves(split)
    prior,bench=basis()
    y=classes(x[train,3])
    rows=[]
    sizes=[]
    values=[]
    for j,(name,k) in enumerate(SIZES.items()):
        count,emission,prob,means=table(y,codes[j,train,3],k,prior,bench)
        assert count.sum()==720
        sizes.append(dict(split=split,method=name,cells=10*k,empty=int((count==0).sum()),
                          empty_bins=int((count.sum(1)==0).sum()),empty_codes=int((count.sum(0)==0).sum())))
        for i in range(10):
            for c in range(k):
                rows.append(dict(split=split,method=name,physical=i,code=c,number=int(count[i,c]),
                                 emission=emission[i,c],marginal=prob[c]))
        if name=='J':
            scrambled=means[codes[-1,test]]
        values.append(means[codes[j,test]])
    moments=np.stack(values+[scrambled])
    return moments,forward(moments),rows,sizes


def main(check):
    tic=time.process_time()
    log=pins()
    codes=inputs()
    assert codes.shape==(6,24,4,2,30)
    x=physical()
    a,b=(fit(codes,x,i) for i in range(2))
    output(FILES[0],array(codes),check)
    for j in (0,1):
        output(FILES[j+1],array(np.concatenate([b[j],a[j]],axis=1)),check)
    for j in (2,3):
        output(FILES[j+1],tab(a[j]+b[j]),check)
    log['files']={k:digest(k) for k in FILES}
    output('s127-lock.json',encode(log),check)
    print('PASS S127 I-only lock',digest('s127-lock.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
