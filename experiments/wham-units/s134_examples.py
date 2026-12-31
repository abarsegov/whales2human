"""S134 tiny fixtures with no access to measured data."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import permutations
from fractions import Fraction as F
import numpy as np
from s134_score import stats,test
from s134_proxy import observer


def controls():
    a=np.array([1,-1,1,-1,0])
    b=np.array([1,1,-1,-1,0])
    s=stats(a,b)
    assert s['unavailable']==1 and s['agreement']==2 and s['conflicts']==2
    assert s['wrong_given_agreement']==F(1,2) and s['factor']==''
    z=np.array([1,1,1,-1])
    both=stats(z,z)
    assert both['agreement']==4 and both['wrong']==1 and both['factor']==F(1,4)
    p=np.array(list(permutations(range(6))))
    m=np.eye(6,dtype=np.int64)
    for sign in (-1,1):
        row,t=test(sign*m,p,6)
        assert row['tail']==1 and row['flagged'] and row['shared']==(sign>0)
        assert np.array_equal(t,[sum(i==v for i,v in enumerate(h))*sign for h in p])
    assert test(np.ones_like(m),p,6)[0]['p']==1
    shuffled=np.roll(m,1,axis=0)
    assert test(shuffled,p,6)[0]['excess']<0 and not test(shuffled,p,6)[0]['shared']
    try:
        test(m,p[::-1],6)
    except AssertionError:
        pass
    else:
        raise AssertionError('wrong identity accepted')
    assert observer(F(3,4),F(1,2),1)==F(2,3)
    assert observer(F(1,4),F(1,2),-1)==F(1,3)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    controls()
    print('PASS S134 missing, common error, permutation direction, broken pair and conditional proxy')
