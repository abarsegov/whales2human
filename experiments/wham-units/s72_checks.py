"""Small, dependency-free (apart from NumPy) clock and layout verifier."""

from fractions import Fraction
from functools import lru_cache

import numpy as np


K = (0,256,101,155,27,283,128,182)
_RATE = 88200 * 16000


def _round_half_up(value: Fraction) -> int:
    return (value.numerator * 2 + value.denominator) // (2 * value.denominator)


@lru_cache(maxsize=8)
def derive_clock(k):
    """Return the 459 frame indices and their exact integer clock ticks."""
    if k not in K:
        raise ValueError("unexpected k")
    start = min(96,14 + _round_half_up(Fraction(k * 441, 768)))
    indices = tuple(range(start, start + 459))
    values = tuple(
        (
            (
                Fraction(24000 - 160 * k, 16000)
                + Fraction(384 + 768 * j, 44100)
            )
            * _RATE
        )
        for j in indices
    )
    assert all(t.denominator == 1 for t in values)
    return tuple(map(int, values)), indices


def verify_clock(k, ticks):
    """Check an exact clock sequence for one permitted k."""
    expected, _ = derive_clock(k)
    actual=tuple(ticks)
    if actual != expected or not all(isinstance(t,(int,np.integer)) for t in actual):
        raise ValueError("invalid frame centers")
    return True


def verify_layout(samples,ks,converted=False):
    a=np.asarray(samples)
    unit=441 if converted else 160
    assert a.shape==(len(ks),unit*1000) and np.isfinite(a).all()
    assert a.dtype==(np.float32 if converted else np.float64)
    assert len(set(ks))==len(ks) and set(ks).issubset(K)
    count=0
    worst=0.
    ref=None
    for row,k in zip(a,ks):
        x=row.reshape(1000,unit)
        # Include one full guard unit on both sides of the tapered interior.
        lo=29+k
        hi=681+k
        packets=np.r_[x[1:18],x[981:998]]
        other=np.concatenate((x[:1],x[18:lo],x[hi:981],x[998:]))
        assert np.all(other==other[0,0]) and (converted or other[0,0]==0.)
        aligned=np.concatenate((x[lo:hi],packets,other))
        if ref is None:
            ref=aligned
        diff=np.abs(aligned-ref)
        count+=int(np.count_nonzero(diff))
        worst=max(worst,float(diff.max()))
        if converted:
            assert worst<=1.e-7 and np.all((diff==0)|(np.nextafter(ref,aligned)==aligned))
        else:
            assert count==0
    return dict(different=count,worst=worst)


if __name__=='__main__':
    first=[]
    for k in K:
        ticks,ids=derive_clock(k)
        first.append(ids[0])
        assert verify_clock(k,ticks)
        lo,hi=np.array([ticks[0],ticks[-1]])/88200-24000
        assert lo<4800 and hi>108800
        assert lo+160*k>2720+256 and hi+160*k<157120-256
    assert first==[14,96,72,96,30,96,88,96]
    assert [441*k-768*_round_half_up(Fraction(k*441,768)) for k in K]==[0,0,-3,3,-381,-381,-384,-378]
    y=np.zeros((8,160000))
    for j,k in enumerate(K):
        y[j,4800+k*160]=1
    assert verify_layout(y,K)['different']==0
    y[1,70000]=1
    with np.testing.assert_raises(AssertionError):
        verify_layout(y,K)
    print('PASS S72 absolute clocks, residuals, guards and veto')
