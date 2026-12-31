"""S135 exact small checks before either rendering is compared."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s135_score import aggregate,primary,reference,grade,verify_pair
from s135_verify import pairs,decision


def examples():
    # Perfectly repeated, rendering-specific, opposite across clocks and missing.
    c=np.array([[-1,-1,1,0],[-1,-1,-1,-1],[-1,1,-1,1],[-1,1,1,1]])
    for j,k in enumerate([0,1,-1,0]):
        assert aggregate(c[:,[j]])[1]==k
    counts,d=aggregate(c)
    assert counts==dict(pairs(c.T)) and d==0
    assert counts['A']['repeat']==F(2,3) and counts['A']['missing']==1
    for vals in ([-1,1],[1,1],[-1,-1]):
        both=np.array([vals]*4)
        assert aggregate(both)[1]==0
    small=primary([1]*24)
    allwins=primary([2]*24)
    assert small['wins']==0 and small['p']==1 and allwins['p']==F(1,2**24)
    for e in (small,allwins):
        for m in ('H2','U'):
            for a in [0,1]:
                assert grade(e,a,m,True)==decision(m,a,e['p'],e['first'],e['second'],e['delta'])
    equal=np.full((24,4,60),-1)
    maps=np.stack([np.roll(np.arange(24),i) for i in range(24)])
    row,z=reference(equal,maps)
    assert row['p']==1 and row['delta']==0 and all(z==2880)
    selective=np.ones_like(equal)
    for j in range(24):
        selective[j,:,j]=-1
    row,z=reference(selective,maps)
    assert row['p']==F(1,24) and z[0]==48 and not any(z[1:])
    def setting(j):
        return dict(samples=list(range(30*j,30*j+30)),delays=[[1.]*30,[-1.]*30])
    a,b=[[[setting(base+d*2+r) for r in range(2)] for d in range(24)] for base in (0,48)]
    verify_pair(a,b)
    b[0][0]['delays'][1][3]=1.
    try:
        verify_pair(a,b)
    except AssertionError:
        return
    raise AssertionError('Altered delay accepted')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    examples()
    print('PASS S135 paired errors, symmetry, missing calls, alignment and ties')
