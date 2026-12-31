"""S133 direct tensor-product quadrature and exact noisy-triple enumeration."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
import csv, json, hashlib, time, sys

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(encoding='ascii',newline='') as fh:
        return [{k:(s if k=='kernel' else Q(s)) for k,s in row.items()}
                for row in csv.DictReader(fh)]


def nodes(u):
    # Simpson quadrature for uniform probability. At zero use each one-sided sign.
    knots = [-Q(1),-u,Q(0),u,Q(1)]
    for a,b in zip(knots,knots[1:]):
        assert a<b
        for x,n in [(a,1),((a+b)/2,4),(b,1)]:
            yield x,(b-a)*n/12,(1 if b>0 else -1)


def check_case(row):
    L,c = row['L'],row['cap']
    u = row['width_us']/5000
    assert 0<u<1 and L*u==c and row['slope_per_ms']*5==L
    x,w,s = zip(*nodes(u))
    F = [max(-c,min(c,L*z)) for z in x]
    t = range(len(x))
    assert sum(w)==1 and sum(a*b*d for a,b,d in zip(x,F,w))==row['mean_xf']
    a = row['coefficient']
    def density(i,j):
        p,q = F[i],F[j]
        if row['kernel']=='base':
            assert a==0
            return 5*(1-abs(p))*(1-abs(q))+(Q(5,2)*abs(p*q) if s[i]!=s[j] else 0)
        assert row['kernel']=='matched' and 0<a<Q(2,5)
        return 1-Q(5,4)*p*q+a*(x[i]-Q(5,8)*p)*(x[j]-Q(5,8)*q)
    K = [[density(i,j) for j in t] for i in t]
    assert min(map(min,K))>=row['lower']>=0
    for i in t:
        assert all(K[i][j]==K[j][i] for j in t)
        assert sum(w[j]*K[i][j] for j in t)==1
        assert sum(w[j]*s[j]*K[i][j] for j in t)==-F[i]
    xy,ab,ac = Q(0),Q(0),Q(0)
    for i,j in product(t,repeat=2):
        v = w[i]*w[j]*K[i][j]
        xy += v*x[i]*x[j]
        ab += v*s[i]*s[j]
        for k in t:
            ac += v*w[k]*K[j][k]*s[i]*s[k]
    assert ab==row['lag1']==-Q(4,5)
    assert ac==row['lag2'] and ac-ab*ab==row['excess']>0
    assert xy*3==row['corr_x']
    if row['kernel']=='matched':
        assert xy==-Q(1,5)


def noise():
    [row] = read('s133-noise.csv')
    assert row['error']==Q(1,100)
    total = first = second = 0
    for i,j,k,d,e,f in product((-1,1),repeat=6):
        p = Q(1 if i==j else 9,10)*Q(1 if j==k else 9,10)/2
        for z in (d,e,f):
            p *= Q(1 if z<0 else 99,100)
        total += p
        first += i*d*j*e*p
        second += i*d*k*f*p
    assert total==1 and first==row['lag1'] and second==row['lag2']
    assert second-first**2==row['excess']>0


def run():
    with (ROOT/'s133-ledger.json').open(encoding='ascii') as fh:
        pin=json.load(fh)
    assert set(pin)=={'code','output'}
    assert set(pin['code'])=={'s133-plan.md','s133_score.py','s133_verify.py'}
    assert set(pin['output'])=={'s133-bound.csv','s133-noise.csv'}
    for section in pin.values():
        for n,v in section.items():
            assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==v
    grid = list(map(Q,['1','.9','.85','.805','.801','.8001']))
    cases = read('s133-bound.csv')
    assert [(d['kernel'],d['cap']) for d in cases]==(
        [('base',c) for c in grid]+[('matched',c) for c in grid[3:]])
    for row in cases:
        check_case(row)
    # Integrate maximal odd response at an infeasible slope, and at threshold.
    for m in (Q(249,100),Q(5,2)):
        upper = sum(w*z*max(-1,min(1,m*x)) for x,w,z in nodes(1/m))
        assert (upper<Q(4,5) if m<Q(5,2) else upper==Q(4,5))
    # Removing the even term at cap 1 preserves the row sums but violates positivity.
    def rejected(k):
        return any(k(x,y)<0 for x,y in product((-1,1),repeat=2))
    assert rejected(lambda x,y:1-Q(5,4)*x*y)
    assert not rejected(lambda x,y:1-Q(4,5)*x*y)
    noise()


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    start=time.process_time()
    run()
    print('PASS S133 exact 9 kernels, 64 noise outcomes and controls, CPU',time.process_time()-start)
