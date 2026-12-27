"""S50 supplementary timing check. Exhaust every integer reference jitter.
No study recordings, projections, effect labels or decisions are read.
"""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s50_replay import grid


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    ticks=grid()
    assert ticks.shape==(2,459)
    assert (np.diff(ticks)==1536*16000).all()
    assert np.all(ticks[0]-ticks[1]==3000000)
    # 16 kHz native samples. Treat endpoints as included.
    allowed=np.arange(-640,641,dtype=np.int64)
    refs=48000+24000*np.arange(5)[:,None]+allowed[None,:]
    assert refs.shape==(5,1281)
    lo=int(refs.min()-14400-192)
    hi=int(refs.max()+14400+192)
    assert (lo,hi)==(32768,159232) and 32000<=lo<hi<160000
    # Minimum distance to a moved group in the same or neighboring series.
    step=int(np.min(refs[1:,0]-refs[:-1,-1]))
    assert step==22720
    nearest=min(8640,step-14400)-192
    assert nearest==8128
    fifth_end=-1920+640+192
    assert fifth_end==-1088
    ref=refs.ravel()
    doubled=ticks.sum(0)
    # Find bracketing paired frame midpoints. Break ties toward the earlier one.
    target=ref*176400
    upper=np.searchsorted(doubled,target)
    assert 0<upper.min() and upper.max()<459
    idx=np.where(doubled[upper]-target<target-doubled[upper-1],upper,upper-1)
    assert idx.min()>=12 and idx.max()+26<459
    assert np.max(abs(doubled[idx]-target))<=24576000
    def centers(offset):
        # Round to nearest native sample, ties to even, with integer arithmetic.
        q,r=np.divmod(ticks[:,idx+offset],88200)
        return q+((r>44100)|((r==44100)&(q%2==1)))-ref[None,:]
    x0=int(centers(-12).min()-256)
    x1=int(centers(26).max()+255)
    d0=int(centers(0).min()-256)
    d1=int(centers(14).max()+255)
    assert -nearest<x0<d0<0<d1<x1<nearest
    assert fifth_end<d0
    print('PASS',ref.size,'references per receiver, direct bounds',d0,d1,
          'predictor bounds',x0,x1,'minimum separation',min(nearest+x0,nearest-x1),'samples')


if __name__=='__main__':
    main()
