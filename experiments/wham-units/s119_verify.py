"""S119 audit by independent path reconstruction, eigensystem quadrature and direct tails."""
from pathlib import Path
from math import comb,log,cosh
import sys,time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq
from scipy.special import betainc,bdtr
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
TOTAL=16384
ERR=0.
q=1-log(cosh(40))/40
u=quad(lambda x:x*(1-np.tanh(40*x)),0,1,epsabs=1.e-14)[0]


def fun(x):
    return (np.tanh(40*x)+(-6*q+12*u)*x)/(1-4*q+6*u)


def check(a,b):
    global ERR
    assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
    err=np.max(abs(a-b))
    ERR=max(ERR,err)
    assert err<=1.e-7,err


def rule(k):
    # Jacobi matrix on [-1,1], exponents 1 and 28.
    j=np.arange(k,dtype=float)
    v=2*j+29
    d=783/(v*(v+2))
    j,v=j[1:],v[1:]
    e=2/v*np.sqrt(j*(j+1)*(j+28)*(j+29)/(v*v-1))
    r,V=eigh_tridiagonal(d,e)
    t,w=np.polynomial.legendre.leggauss(2*k)
    return (r+1)/2,V[0]**2,t,w/2


def logk(x):
    return np.log1p(-.8*x[...,:-1]*x[...,1:]).sum(-1)


def alternative(x,k):
    # Transform via the minimum and full range, integrate on two half-lines.
    z=2*(x-x.min(1)[:,None])/np.ptp(x,axis=1)[:,None]-1
    total=np.zeros(len(z))
    for y in (z,-z):
        stop=np.sort(np.maximum(0.,y),axis=1)
        left=np.column_stack((np.zeros(len(z)),stop))
        surv=(1+left)**-29
        mass=(surv-np.column_stack([surv[:,1:],np.zeros(len(z))]))/2
        sign=np.where(y[:,None,:]>left[:,:,None],1.,-1.)
        total+=(np.exp(logk(sign))*mass).sum(1)
    g=np.log(total)
    r,a,t,b=rule(k)
    smooth=np.zeros(len(z))
    for rad,w in zip(r,a):
        for j in range(0,len(z),256):
            value=rad*z[j:j+256,None,:]+(1-rad)*t[None,:,None]
            smooth[j:j+256]+=w*(np.exp(logk(fun(value)))@b)
    return np.array([g-np.log(smooth),g]).T


def fresh(b):
    def stream(i):
        g=np.random.PCG64((261231119,b,i))
        return ((g.random_raw(3840)>>11)*2.**-53).reshape(128,30)
    m=stream(0)
    x=np.empty((128,5,30))
    for k in range(5):
        coins=stream(k+1)
        sig=np.where(coins[:,0]<.5,-1,1)
        x[:,k,0]=m[:,0]*sig
        for i in range(1,30):
            rate=.5
            if k==0:
                rate=.9
            if k in (1,3):
                rate=.5+.4*fun(m[:,i-1])*fun(m[:,i])
            sig=np.where(coins[:,i]<rate,-sig,sig)
            x[:,k,i]=sig*m[:,i]
    return x


def verify_paths(base,hi):
    x=np.vstack([fresh(0),fresh(1)])
    v=x.reshape(-1,30)
    g=logk(np.sign(v))
    e=np.array([g-logk(fun(v)),g]).T
    check(e.reshape(256,5,2),base[:256,0])
    for k,reference in [(16,base[:256,1]),(32,hi)]:
        rebuilt=alternative(v,k).reshape(256,5,2)
        check(rebuilt,reference)
        for j in range(2):
            for l,h in [(0,j+1),(j+1,j+3)]:
                assert np.array_equal(diff(rebuilt[:,l,j],rebuilt[:,h,j]),
                                      diff(reference[:,l,j],reference[:,h,j]))
    for j in range(2):
        z=e.reshape(256,5,2)
        assert np.array_equal(diff(z[:,0,j],z[:,j+1,j]),diff(base[:256,0,0,j],base[:256,0,j+1,j]))
    r=np.argsort(np.argsort(v,axis=1),axis=1)-14.5
    neg=-(30*(r[:,1:]*r[:,:-1]).sum(1)/(r*r).sum(1)+1)/29
    check(neg.reshape(256,5),base[:256,2,:,0])
    check(alternative(abs(x[:,0]),16),base[:256,3,0])
    assert (base[:,3]==base[:,3,:1]).all() and (base[:,2,:,0]==base[:,2,:,1]).all()


def pilot_inputs(sealed,actual):
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        y,ids=old.verify_paths(p)
        mask=p['keep99']
        assert mask.sum()==384 and (sealed[:,~mask]==0).all()
        independent=np.zeros_like(actual)
        for i,a in enumerate('HBDUT'):
            for j,k in enumerate((16,32)):
                alt=np.zeros((480,2))
                alt[mask]=alternative(p[a][mask],k)
                check(alt,sealed[i,:,j])
                independent[i,:,:,:,j]=alt[ids]
            assert np.array_equal(sealed[i,ids],actual[i])
        for i,a in enumerate((y,abs(y)),5):
            for j,k in enumerate((16,32)):
                z=alternative(a.reshape(-1,30),k).reshape(48,4,2)
                for col in (0,1):
                    check(z,actual[i,:,:,col,j])
                    independent[i,:,:,col,j]=z
        for j,c in enumerate([2,3]):
            assert np.array_equal(diff(independent[:,:,0,:,:,j],independent[:,:,c,:,:,j]),
                                  diff(actual[:,:,0,:,:,j],actual[:,:,c,:,:,j]))


def threshold(n):
    tot=0
    for k in range(n,-1,-1):
        tot+=comb(n,k)
        if tot*40>2**n:
            return k+1


def interval(k):
    def solve(a,b,target):
        return brentq(lambda x:betainc(a,b,x)-target,0,1,xtol=1.e-15)
    return (solve(k,TOTAL-k+1,.0005) if k else 0.,k/TOTAL,
            solve(k+1,TOTAL-k,.9995) if k<TOTAL else 1.)


def diff(a,b):
    z=a-b
    return np.select([z < -1e-9,z > 1e-9],[-1,1],default=0)


def simulation(base,hi):
    rows=iter(old.get('s119-pairs.csv'))
    out=iter(old.get('s119-power.csv'))
    stable=null=placebo=True
    probs={}
    for method,i in zip('EALMX',[0,1,2,3,1]):
        for j in range(2):
            l,h=((1,3),(2,4))[j] if method=='X' else (0,j+1)
            tag=('SS','II')[j] if method=='X' else ('GS','GI')[j]
            v=base[:,i]
            d=diff(v[:,l,j],v[:,h,j])
            w=int((d>0).sum())
            losses=int((d<0).sum())
            lo,rate,up=interval(w)
            p=change=None
            if method=='M':
                placebo=placebo and w==losses==0
            if method=='X':
                p=min(1.,2*bdtr(min(w,losses),w+losses,.5)) if w+losses else 1.
                null=null and p>.005
            if method in 'AX':
                change=int(np.count_nonzero(d[:256]!=diff(hi[:,l,j],hi[:,h,j])))
                stable=stable and change<=2
            old.verify(next(rows),method=method,pair=tag,wins=w,losses=losses,ties=TOTAL-w-losses,
                       low=lo,rate=rate,high=up,null_p=p,changed=change)
            if method=='X':
                continue
            for n in (48,192,768):
                k=threshold(n)
                v=betainc(k,n+1-k,[lo,rate,up])
                old.verify(next(out),method=method,pair=tag,n=n,critical=k,low=v[0],power=v[1],high=v[2])
                if method=='A':
                    probs[j,n]=v
    assert next(rows,None) is None and next(out,None) is None
    joint=[]
    for n in (48,192,768):
        a,b=probs[0,n],probs[1,n]
        joint.append((n,max(0.,a[0]+b[0]-1),min(a[2],b[2])))
    return dict(null=bool(null),placebo=placebo,stable=stable,adequate=bool(joint[0][1]>=.8)),joint


def evaluate(data):
    rows=iter(old.get('s119-pilot.csv'))
    stable=True
    hits={}
    for name,q in zip('HBDUTYM',data):
        hits[name]=[]
        for j,c in enumerate((2,3)):
            d=diff(q[:,0,:,:,j],q[:,c,:,:,j])
            both=np.min(d,axis=1)>0
            counts=both.sum(0)
            win=int(counts[0])
            loss=int((np.max(d[:,:,0],axis=1)<0).sum())
            p=sum(comb(48,t) for t in range(win,49))/2.**48
            hits[name].append(p<=.025)
            change=int((both[:,0]^both[:,1]).sum())
            stable=stable and change<=1 and (counts[0]>=threshold(48))==(counts[1]>=threshold(48))
            old.verify(next(rows),arm=name,pair=('GS','GI')[j],wins0=int((d[:,0,0]>0).sum()),
                       wins30=int((d[:,1,0]>0).sum()),wins=win,losses=loss,other=48-win-loss,
                       p=p,dense=int(counts[1]),changed=change)
    assert next(rows,None) is None
    return dict(controls=hits['Y']==[True,True] and hits['M']==hits['T']==[False,False],
                stable=bool(stable),hits=hits)


def main():
    start=time.process_time()
    old.check_files()
    entry=old.read('s119-lock.json')
    ledger=old.read('s119-ledger.json')
    assert ledger['lock']==old.sha('s119-lock.json') and entry['scores']==old.sha('s119-blind.npy')
    assert entry['prior']==old.sha('s118-ledger.json') and entry['projections']==old.sha('s112-blind.npz')
    assert entry['eligible']==384 and len(ledger['outputs'])==7
    prev=old.read('s118-lock.json')
    assert old.read('s118-ledger.json')['lock']==old.sha('s118-lock.json')
    assert prev['inputs']==old.sha('s112-lock.json')
    for n,h in {**entry['code'],**ledger['outputs'],**prev['code'],**prev['source']}.items():
        assert old.sha(n)==h,n
    base,hi,blind,actual=[np.load(P/('s119-'+n+'.npy'),allow_pickle=False)
                         for n in ('sim','dense','blind','archive')]
    assert base.shape==(TOTAL,4,5,2) and np.isfinite(base).all()
    assert hi.shape==(256,5,2) and blind.shape==(5,480,2,2) and actual.shape==(7,48,4,2,2,2)
    verify_paths(base,hi)
    pilot_inputs(blind,actual)
    sim,joint=simulation(base,hi)
    pilot=evaluate(actual)
    gates=old.read('s119-gates.json')
    saved=gates['simulation'].pop('joint')
    assert len(saved)==3
    for val,(n,l,h) in zip(saved,joint):
        assert n==val['n'] and max(abs(l-val['low']),abs(h-val['high']))<=1e-8
    ok=sim['null'] and sim['placebo'] and sim['stable'] and pilot['stable']
    go=ok and sim['adequate'] and pilot['controls'] and all(pilot['hits']['H'])
    assert gates==dict(simulation=sim,pilot=pilot,checks=ok,followup=go,unit_claim=False)
    elapsed=time.process_time()-start
    assert old.MAXERR<=1.e-8 and ERR<=1.e-7 and elapsed<750
    print('PASS S119 alternate integration, 256 sets, all pilot series and decision tables. Score',ERR,
          'tables',old.MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
