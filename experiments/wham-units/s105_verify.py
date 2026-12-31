"""Independent S105 audit. Does not import the simulation module."""
from pathlib import Path
import numpy as np
from scipy.integrate import quad
import math,sys,csv,json,hashlib,itertools
ROOT=Path(__file__).resolve().parent
N=65536
EPS=1e-7
CHANNELS='ERFZB'
COUNTS=[1,4,16,48]


def read(n):
    return json.loads((ROOT/n).read_bytes())


def rows(n):
    with (ROOT/f's105-{n}.csv').open() as f:
        return list(csv.DictReader(f))


def check_files():
    book=read('s105-ledger.json')
    assert len(book['sources'])==3 and len(book['outputs'])==4
    for path,d in {**book['sources'],**book['outputs']}.items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==d
    model=read('s105-model.json')
    assert [model[k] for k in ('seed','batch','N','paths','channels')]==[261231105,512,N,COUNTS,CHANNELS]
    return model


def integrate(f,l=0.,r=1.):
    return quad(f,l,r,epsabs=1e-14,epsrel=1.e-12)[0]


def moments(model):
    x=integrate(lambda z:math.tanh(40*z))
    y=integrate(lambda z:z*math.tanh(40*z))
    a=1/(4*x-6*y)
    b=2-2*a*x
    assert abs(a-model['A'])<1e-11 and abs(b-model['B'])<1e-11
    assert .8*a*a<1 and a*math.tanh(40)+b>0 and b<0
    def smooth(t):
        return a*math.tanh(40*t)+b*t
    borders={'B':[-1,0,1],'F':[-1,-1/40,0,1/40,1],'Z':[-1,-1/40,1/40,1],
             'R':[-1]+[j/160 for j in range(-159,160,2)]+[1]}
    table={}
    for c,z in borders.items():
        arr=[]
        for f in [lambda x:math.copysign(1,x),smooth]:
            v=[]
            for l,r in zip(z,z[1:]):
                cuts=[l,0.,r] if l<0<r else [l,r]
                v.append([sum(integrate(lambda u:f(u)**j,p,q) for p,q in zip(cuts,cuts[1:]))/(r-l)
                          for j in (1,2)])
            arr.append(np.array(v).T)
        table[c]=np.array(arr)
        assert np.max(abs(table[c]-np.array(model['moments'][c])))<1.e-10
    return borders,table,a,b


def subset(borders,table,a,b):
    # Generate from PCG64 words with integer indexing and inverse-CDF signs.
    take=[0,255,511]
    width=512*48
    ids=np.array([48*i+k for i in take for k in range(48)])
    for j,block in itertools.product(range(2),(0,63,127)):
        stream=np.random.PCG64([261231105,j,block])
        def next_uniform(n):
            raw=stream.random_raw((n,width))[:,ids].T
            return (raw>>11).astype(float)/2**53
        u,start,edges=next_uniform(30),next_uniform(1),next_uniform(29)
        paths=u.copy()
        paths[:,0]*=np.where(start[:,0]>=.5,-1,1)
        for k in range(29):
            if j==0:
                same=edges[:,k]<.1
            else:
                v=a*np.tanh(40*u[:,k:k+2])+b*u[:,k:k+2]
                same=2*edges[:,k]<1-.8*v[:,0]*v[:,1]
            paths[:,k+1]*=np.where(same,np.sign(paths[:,k]),-np.sign(paths[:,k]))
        factors=[]
        for v in [np.sign(paths),a*np.tanh(40*paths)+b*paths]:
            factors.append(np.prod(1-.8*v[:,1:]*v[:,:-1],axis=1))
        for k,c in enumerate(CHANNELS):
            if c=='E':
                num,den=factors
            else:
                ix=np.digitize(paths,borders[c][1:-1]).T
                def likelihood(m,q):
                    # Integrate the two coefficients of the next conditional density backwards.
                    mass=np.ones(len(paths))
                    slope=np.zeros(len(paths))
                    for t in ix[::-1]:
                        mass,slope=mass+slope*m[t],-.8*(mass*m[t]+slope*q[t])
                    return mass
                num,den=[likelihood(*z) for z in table[c]]
            log=np.log(num/den).reshape(len(take),48)
            for i,count in enumerate(COUNTS):
                yield j,k,i,np.array(take)+block*512,log[:,:count].sum(1)


def same(row,expected):
    assert set(row)==set(expected)
    for k,v in expected.items():
        if isinstance(v,str):
            assert v==row[k]
        elif v is None:
            assert row[k]==''
        else:
            assert abs(float(row[k])-v)<1.e-10,(k,row[k],v)


def tail(p):
    return math.fsum(math.comb(24,i)*p**i*(1-p)**(24-i) for i in range(18,25))


def posterior(x):
    return float(np.mean(.5+.5*np.tanh(.5*np.abs(x))))


def review(score,model):
    radius=math.sqrt(-.5*math.log(.01/200)/N)
    assert abs(radius-model['radius'])<1.e-13
    group=rows('results')
    tests=rows('null')
    cells={}
    for j,c in enumerate(CHANNELS):
        for i,size in enumerate(COUNTS):
            g,s=score[:,j,i]
            ref=dict(channel=c,paths=size)
            for k,x in [('single',np.r_[g,s]),('pair',g-s)]:
                p=posterior(x)
                ref[k]=p
                ref[k+'_lo']=max(p-radius-EPS,.5)
                ref[k+'_hi']=min(p+radius+EPS,1.)
            for k in ('pair_lo','pair_hi','pair'):
                ref['wins18_'+k]=tail(ref[k]) if size==1 else None
            for name,sign in [('power_lo',-1),('power_hi',1)]:
                rank=N-1-int(N*(.05+sign*radius))
                cutoff=np.partition(s,rank)[rank]-sign*2*EPS
                passed=np.searchsorted(np.sort(g),cutoff,side='left' if sign>0 else 'right')
                ref[name]=min(1,max(0,1-passed/N+sign*radius))
            for k in ('power','pair','single'):
                ref[k+'_80']='excluded' if ref[k+'_hi']<.8 else (
                    'unresolved' if ref[k+'_lo']<.8 else 'achievable')
            same(group.pop(0),ref)
            cells[c,size]=ref
            if i==0:
                for t,x in zip('GS',(g,s)):
                    z=x.reshape(-1,2)
                    p=.5+.5*np.sign(z[:,0]-z[:,1]).mean()
                    e=radius*math.sqrt(2)
                    assert abs(p-.5)<=e
                    same(tests.pop(0),dict(channel=c,law=t,accuracy=p,n=N//2,radius=e,passed=1))
    assert not group and not tests
    pairs=[((a,l),(b,l)) for l in COUNTS for a,b in ('ER','EF','EB','EZ','FB','FZ')]
    pairs.extend(((a,l),(a,k)) for a in CHANNELS for l,k in zip(COUNTS[1:],COUNTS))
    for strong,weak in pairs:
        for test in ('single','pair','power'):
            assert cells[strong][test+'_hi']>=cells[weak][test+'_lo']
    assert all(r['pair_hi']>=r['single_lo'] for r in cells.values())


def main():
    model=check_files()
    score=np.load(ROOT/'s105-scores.npy',allow_pickle=False)
    assert score.shape==(2,5,4,N) and np.isfinite(score).all()
    maxerr=0.
    count=0
    for j,k,i,ids,values in subset(*moments(model)):
        maxerr=max(maxerr,float(max(abs(values-score[j,k,i,ids]))))
        count+=len(ids)
    assert count==360 and maxerr<EPS
    review(score,model)
    print('PASS S105 independent integration, grouped log ratios',count,'max error',maxerr,'all decisions')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    main()
