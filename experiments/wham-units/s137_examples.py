"""Artificial controls only. No study site or archived measurement accessed."""
from pathlib import Path
import sys
from fractions import Fraction as F
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s137_common import support,CODE,ROOT
from s137_score import effects,group,upper
from s137_verify import limit


def main():
    for name in CODE:
        if name.endswith('.py'):
            compile((ROOT/name).read_bytes(),name,'exec')
    x=np.zeros((2,2,30,2,2),dtype=np.int64)
    def test():
        result=effects(x,14)
        v=group('H','I','site',result[None])
        assert v==group('H','I','site',effects(x[::-1],14)[None])
        return v
    v=test()
    assert v['hits']==v['reversals']==v['donor_after']==v['home_before']==0
    x[:,:,:,1,1]=200
    assert test()['local']==0 and test()['hits']==0
    x[:,:,14,1,1]=-100
    assert test()['hits']==0 and test()['delta']<0
    x[:,:,14,1,1]=400
    assert test()['hits']==1 and test()['local']==.001 and test()['delta']==.002
    x[:,:,14,:,0]=450
    assert test()['home_after']==4 and test()['hits']==1
    x[1,:,14,:,0]=350
    assert test()['donor_after']==test()['reversals']==2 and test()['hits']==1
    x.fill(0)
    x[0,:,14,1,1]=100
    x[1,:,14,1,1]=-100
    assert test()['hits']==0
    x[0,0,14,1,1]+=1
    assert test()['hits']==1
    assert upper(0)==upper(18)==1 and upper(36)==F(1,2**36)
    assert all(upper(k)==limit(k) for k in range(37))
    assert upper(26)>F(1,40)>=upper(27)
    a=np.zeros(2048)
    b=a.copy()
    b[512]=b[1535]=1.
    support(a,b,1024)
    for k in (511,1536,None):
        z=b.copy()
        if k is not None:
            z[k]=-0.
        else:
            z[:]=0.
        try:
            support(a,z,1024)
        except AssertionError:
            continue
        raise AssertionError('Missed bad support')
    print('PASS S137 artificial local, common, negative, tie, reversals, slot symmetry, bounds and support')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    main()
