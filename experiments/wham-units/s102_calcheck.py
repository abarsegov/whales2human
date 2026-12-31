"""Independent S102 calibration replay via parity scans and interval inequalities."""
import hashlib,math,json,sys
from pathlib import Path
import numpy as np
from scipy.special import bdtr,bdtrc
from scipy.optimize import brentq
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
N=16384
TOL=1.e-9


def coefficients():
    nodes,weights=np.polynomial.legendre.leggauss(160)
    z=(nodes+1)*.5
    h=np.tanh(40*z)
    p=weights@h/2
    q=weights@(z*h)/2
    return np.linalg.solve([[p,.5],[q,1/3]],[1.,.5])


def replay(j,i,a,b):
    gen=np.random.Generator(np.random.PCG64([261231102,305,j,i]))
    u=gen.uniform(size=(6144,30))
    init=gen.uniform(size=(6144,1))<.5
    f=a*np.tanh(u*40)+u*b if j==1 else np.ones_like(u)
    flip=2*gen.uniform(size=(6144,29))<1+.8*f[:,:-1]*f[:,1:]
    neg=np.cumsum(np.hstack((init,flip)),axis=1)%2
    v=np.where(neg==0,u,-u)
    assert (np.sign(v[:,1:]*v[:,:-1])==np.where(flip,-1,1)).all()
    local_min=v.min(1)[:,None]
    local_max=v.max(1)[:,None]
    shared_min=np.repeat(local_min.reshape(128,48).min(1),48)[:,None]
    shared_max=np.repeat(local_max.reshape(128,48).max(1),48)[:,None]
    criteria=[(-1.,1.),(-u.max(1)[:,None],u.max(1)[:,None]),(shared_min,shared_max),(local_min,local_max)]
    out=np.zeros((128,4),dtype='<u2')
    for column,(lo,hi) in enumerate(criteria):
        total=np.zeros(6144,'i4')
        assert np.all(hi>lo)
        shift=2*v-(lo+hi)
        near=40*np.abs(shift)<=hi-lo
        for k in range(0,30,2):
            total+=(np.sign(shift[:,k])==np.sign(shift[:,k+1])) & (near[:,k]|near[:,k+1])
        out[:,column]=total.reshape(128,48).sum(axis=1)
    return out


def intervals(k):
    tail=1/1600
    lo=0. if k==0 else brentq(lambda p:bdtrc(k-1,N,p)-tail,0.,1.)
    hi=1. if k==N else brentq(lambda p:bdtr(k,N,p)-tail,0.,1.)
    return lo,hi


def main():
    record=json.loads((ROOT/'s102-calibration.json').read_bytes())
    for filename in ('s102_calibration.py','s102-calibration-plan.md'):
        assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==record['inputs'][filename]
    a,b=coefficients()
    intervals_by_key={}
    assert len(record['blocks'])==256
    for j,law in enumerate('GS'):
        h=hashlib.sha256()
        decisions=[]
        for i in range(128):
            z=replay(j,i,a,b)
            h.update(z.tobytes())
            binary=z<6
            decisions.append(binary)
            assert record['blocks'][128*j+i]==[law,i,*map(int,np.count_nonzero(binary,axis=0))]
        info=record[law]
        assert h.hexdigest()==info['sha256']
        calls=np.vstack(decisions)
        for c,key in enumerate('PVMR'):
            block=info['group'][key]
            t=calls[:,c]
            n=int(np.count_nonzero(t))
            u,w=intervals(n)
            intervals_by_key[law,key]=u,w
            assert n==block['n'] and n/N==block['rate']
            assert abs(block['lo']-u)<TOL and abs(block['hi']-w)<TOL
            assert block['lost']==np.count_nonzero(calls[:,0]>t)
            assert block['gained']==np.count_nonzero(calls[:,0]<t)
        flag=.025
        val=flag if j==0 else a*math.log(math.cosh(1))/40+b/3200
        p=.5*((1-.8)-(1-flag)**2+.8*(1-val)**2)
        ref=math.fsum(math.comb(720,k)*p**k*(1-p)**(720-k) for k in range(6))
        assert abs(info['reference']-ref)<TOL and abs(info['group']['P']['rate']-ref)<=.02
    states={}
    for key in 'PVMR':
        a,b=intervals_by_key['G',key]
        u,v=intervals_by_key['S',key]
        state='unresolved'
        if a>=.8 and v<=.05:
            state='qualify'
        if b<.8 or u>.05:
            state='ruled out'
        states[key]=state
    assert states==record['decisions'] and states['P']=='qualify'
    print('PASS S102 calibration replay, 32768 experiments, exact counts and interval inversion')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise RuntimeError('Use assertions')
    with threadpool_limits(1):
        main()
