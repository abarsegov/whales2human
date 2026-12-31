"""S123 expected binary information across observed signs, in nats."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import roots_legendre
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s119_core import A,B,f
RHO=.8*A*A
CUTS=(0,125,250,1000)
TERMS=512


def binary(a,b):
    return ((1+a)*(np.log1p(a)-np.log1p(b))+(1-a)*(np.log1p(-a)-np.log1p(-b)))*.5


def moments(lo,hi,n):
    if lo==hi:
        return np.zeros(len(n))
    x,w=roots_legendre(192)
    pieces=sorted(set([lo,hi]+[c/5000 for c in CUTS if lo<c/5000<hi]))
    total=np.zeros(len(n))
    for a,b in zip(pieces,pieces[1:]):
        vals=f(a+(b-a)*(x+1)/2)/A
        assert vals.min()>0 and vals.max()<1
        total+=(b-a)/2*((vals[None,:]**n[:,None])@w)
    return total


def gap_table(c,length=30):
    n=np.arange(1,TERMS+1)
    high=moments(c,1.,n)
    low=moments(0.,c,2*n)
    values=[]
    for k in range(1,length):
        a=.8**k
        pattern=(1-c)**2*c**(k-1)
        constant=binary(a,0.)*pattern
        coeff=np.where(n%2==1,-a,1.)/n
        series=coeff*(RHO**(k*n))*high**2*(low**(k-1))
        total=(length-k)*(constant+series.sum())
        assert total>=-1.e-14
        values.append(total)
    return np.array(values)


def information():
    # tanh is concave for positive arguments. f(0)=0, f(1)>0 and f<=A.
    assert B<0 and A>0 and f(1.)>0 and f(0.)==0 and RHO<1
    assert abs(moments(0.,1.,np.array([1]))[0]*A-1)<1e-12
    bound=29*RHO**(TERMS+1)/((TERMS+1)*(1-RHO))
    assert bound<1e-12
    rows=[]
    for us in CUTS:
        gaps=gap_table(us/5000.)
        total=float(gaps.sum())
        if us==0:
            full=total
            assert full>0 and gaps[1:].sum()==0
        else:
            assert 0<total<=rows[-1]['nats']
        rows.append(dict(cut_us=us,erased=us/5000,adjacent=gaps[0],bridged=gaps[1:].sum(),
                         nats=total,retained=total/full,tail_bound=bound))
    return rows
