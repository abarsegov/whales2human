"""S116 algebra checks, with no archived observations."""
import sys,itertools,math
from pathlib import Path
from fractions import Fraction
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s116_score import win,benchmark,folded,order,compare,comparison,assign,conclusions,TEST


def enumeration():
    for n in range(2,10):
        signs=np.array(list(itertools.product((-1,1),repeat=n)))
        ordered=np.abs(np.sort(signs*np.arange(1,n+1),axis=1))
        best=0
        for i,j in itertools.combinations(range(n),2):
            hits=int((ordered[:,j]>ordered[:,i]).sum())
            assert win(i+1,j+1,n)==Fraction(hits,2**n)
            best+=max(hits,2**n-hits)
        assert abs(benchmark(n)['accuracy']-best/(2**n*math.comb(n,2)))<1.e-12


def examples():
    x=np.broadcast_to((np.arange(30)-14.5)[None,:,None],(2,30,2)).copy()
    r=order(folded(x))
    assert np.array_equal(r,order(folded(4-2*x)))
    assert (r==0).sum()==60
    a=np.ones_like(r)
    row=compare(a,dict(U=a,R=a*0,M=-a),np.ones_like(r,dtype=bool))
    assert row['UR_bound']==row['RM_bound']==1 and row['UM_bound']==2
    assert row['UM_change']==-2 and row['UR_tie']==1740
    x[:,:,1]*=-1
    assert not comparison(x).any()
    assert assign(np.array([10.,-10.,2000.,-2000.,4000.,-4000.])).tolist()==[1,0,3,2,5,4]
    records=[dict(arm=a,effect=1.,p=.01,available=24) for a in TEST for i in range(3)]
    assert conclusions(records)['H']['passes']
    for field,value in [('effect',-1.),('p',.013),('available',17)]:
        changed=[r.copy() for r in records]
        changed[1][field]=value
        assert not conclusions(changed)['H']['passes']
    # Every choice of at most two cut points on this grid leaves an open third empty.
    for a,b in itertools.combinations_with_replacement(range(13),2):
        assert any(not any(t<x<t+4 for x in (a,b)) for t in (0,4,8))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    enumeration()
    examples()
    print('PASS S116 exhaustive ranks through n=9, folded ties, bounds, placements and cut fixtures')
