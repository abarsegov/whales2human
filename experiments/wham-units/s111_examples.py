"""S111 deterministic analytic examples, without archived predictions."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s111_score as s


def main():
    y=np.array([[[[10.,55.,90.,198.]]]])
    p=np.repeat(y[...,None],2,-1)
    p[...,1]+=40.
    g,h,joint,err,move=s.contrasts(y,p)
    assert joint.all() and not err.any() and not move.any()
    a=s.factorize(y,p)
    assert a['mse']==800 and a['shift']==a['shared']==400 and a['interaction']==a['law']==0
    assert a['ranked']==1 and a['shift_removable']==.5
    p[...,0]=y
    p[...,1]=y
    p+=np.outer([1.,1.,-1.,-1.],[-4.,4.])
    a=s.factorize(y,p)
    assert a['interaction']==16 and a['shift_removable']==1 and a['max_change_median']==16
    q=np.full_like(p,82.)
    assert s.factorize(y,q)['ranked']==0 and not s.contrasts(y,q)[2].any()
    z=p[...,::-1,:]
    assert not s.factorize(y,z)['ranked']
    assert s.passes(10,8) and not s.passes(10,7) and not s.passes(0,0)
    fake=np.broadcast_to([0.,15.,130.,220.],(24,2,30,4)).copy()
    fake[:,:,0]=[1.,501.,2201.,6601.]
    rows,dr=s.summarize('mock',fake,np.repeat(fake[...,None],2,-1))
    assert len(dr)==48 and all(r['calibrated']==1 for r in rows if r['band'] in s.TOL)
    print('PASS S111 common shift, interaction, ties, order and threshold fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
