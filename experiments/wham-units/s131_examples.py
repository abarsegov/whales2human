"""S131 fixtures only. No new simulator streams or models."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s131_common import eligible,US,pins,ROOT
from s130_examples import main as previous
from s130_score import tail
from s131_score import compare


def main():
    previous()
    files=pins()
    for n in files:
        if n.endswith('.py'):
            compile((ROOT/n).read_bytes(),n,'exec')
    x=np.arange(30,dtype=np.int64)*180*US
    assert eligible([x,x+70*US,x,x]) and not eligible([x,x+70*US+1,x,x])
    assert not eligible([x,x[:29],x,x]) and not eligible([x[:9]]*4)
    assert tail(24,19)>.005>tail(24,20)
    # Three distinct points in every signed interval with perfect H order.
    mags=np.array([10,25,50,151,175,190,270,300,600,1200,1900,2300,3400,3800,4400])
    y=np.tile(np.r_[mags,-mags],(24,2,1))
    q=np.zeros((5,24,2,2,30),int)
    q[0]=-abs(y[:,:,None])
    counts,_,out,flags=compare(y,q)
    assert all(r['pairs']==288 for r in counts)
    assert all(r['wins']==24 for r in out if r['method']=='H')
    # The 15-event shift repeats identical magnitudes, so the veto is mandatory.
    assert all(b['primary']=='control_stop' for b in flags)
    if '--portable' not in sys.argv:
        import s131_raw
        from s131_source import grid
        from s107_extract import weights
        for k in (0,3):
            t=grid(k)
            assert np.array_equal(s131_raw.clock(k),t)
            matrix=np.arange(459*3,dtype=float).reshape(459,3)
            for selected in [t[20:50:2],t[:0]]:
                x1,x2=s131_raw.vectors(matrix,t,selected)
                m1,m2=weights(t,selected)
                assert np.allclose(m1@matrix,x1) and np.allclose(m2@matrix,x2)
    print('PASS S131 fixtures, eligibility, endpoint and controls')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--portable']):
        raise ValueError('Enable assertions')
    main()
