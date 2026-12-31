"""S103 analytic fixtures. Reads no archived observations."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s103_lock import train,adjust
from s103_score import measure,lag,test,analysis,ALL


def main():
    w=np.array([1.,1.])/np.sqrt(2)
    y=np.arange(30)-14.5
    base=np.column_stack([y,np.zeros(30)])
    artifact=np.column_stack([np.zeros(30),np.sin(np.arange(30))])
    x=np.stack([base+j*artifact for j in (-1.,2.,1.,-2.)])
    v,lam=train([x,x],w)
    assert np.allclose(v,[5/np.sqrt(26),1/np.sqrt(26)])
    assert lam>0 and np.array_equal(adjust(w,np.zeros((2,2)))[0],w)
    assert np.allclose(adjust(w,np.eye(2))[0],w)
    assert np.allclose(train([x*5],w)[0],v)
    t=np.arange(30)*.1-1.45
    a=measure(x@w,t)
    b=measure(x@v,t)
    assert b['single']>a['single'] and b['energy']<a['energy']
    assert b['opposite']>.9999 and b['rho']>a['rho']
    assert measure((x@w)[:2],t)['opposite'] is None
    assert test([-1,0,1,1])==(2,1,.5)
    assert lag((-1.)**np.arange(30))==(1.,1.,0.)
    data={(bank,r,arm,c,d):b for bank in (102,99) for r in (0,1) for arm in ALL for c in 'GCSI' for d in range(24)}
    rows,gates=analysis(data,[])
    assert len(rows['order'])==56 and not gates['robust'] and not gates['candidate']
    print('PASS S103 shrinkage, transfer, timing and decision fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
