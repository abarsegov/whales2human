"""Small, dependency-free (apart from NumPy) clock and layout verifier."""

from fractions import Fraction
from functools import lru_cache

import numpy as np


K = (0,64,128,192)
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


def geometry():
    """Integer offsets in units of the 44.1 kHz grid, plus crop support."""
    for i,k in enumerate(K):
        ticks,idx=derive_clock(k)
        assert 0<=min(idx) and max(idx)<574
        left,right=ticks[0]/88200,ticks[-1]/88200
        # Include at least 45 ms beyond every allowed measured center.
        assert left<28800 and right>132800
        assert left+720+560<35000 and right-720-560>36500+29*3250
        assert left-24000+160*k>2720+256 and right-24000+160*k<157120-256
        for m in range(4):
            q=K[i^m]
            delta=(q-k)*441
            stride=round(Fraction(delta,768))
            remainder=delta-768*stride
            assert abs(q-k) in (0,64,128,192)
            assert abs(remainder)==(0,192,384,192)[abs(q-k)//64]
            assert (k*441)%768==(0,576,384,192)[i]
            other,frames=derive_clock(q)
            lookup=dict(zip(frames,other))
            overlap=[(t,lookup[j+stride]) for j,t in zip(idx,ticks) if j+stride in lookup]
            assert len(overlap)>=390
            assert all(a-b==remainder*32000 for a,b in overlap)
    return True
