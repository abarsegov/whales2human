"""S95 standalone arithmetic probe. Never used to replace the WC-01 adapter."""
import numpy as np

MASK=(1<<52)-1
LOW=(1<<26)-1


def total(values):
    """Integer sum in units of 2**(-1074), with no floating point rounding."""
    a=np.asarray(values,dtype=np.float64).ravel()
    if not (0<len(a)<=441000 and np.isfinite(a).all()):
        raise ValueError('Expected 1 through 441000 finite terms')
    bits=a.view(np.uint64)
    exp=((bits>>52)&2047).astype(np.int32)
    mant=((bits&MASK)|((exp!=0).astype(np.uint64)<<52)).astype(np.int64)
    mant[bits>>63!=0]*=-1
    shifts=np.maximum(exp-1,0)
    # Split signed mantissas as floor(m/2**26) and a nonnegative remainder.
    # Each bin contains at most 441000 terms below or equal to 2**27 in magnitude.
    # Every partial integer sum fits exactly in 53 bits, including cancellation.
    hi=np.bincount(shifts,weights=(mant>>26).astype(float))
    lo=np.bincount(shifts,weights=(mant&LOW).astype(float))
    nz=np.flatnonzero((hi!=0)|(lo!=0))
    return sum(((int(hi[j])<<26)+int(lo[j]))<<int(j) for j in nz)


def exactmean(x):
    """Round the sum to nearest binary64 before dividing by count."""
    return (total(x)/(1<<1074))/x.size


def stages(y,mode):
    if mode not in ('P','M','E','B') or y.dtype!=np.float64 or y.shape!=(441000,):
        raise ValueError('Unexpected diagnostic input')
    mean=exactmean(y) if mode in ('M','B') else y.mean()
    centered=y-mean
    energy=centered*centered
    rms=np.sqrt(exactmean(energy) if mode in ('E','B') else energy.mean())
    if not np.isfinite(rms) or rms<=0:
        raise ValueError('Degenerate')
    scale=.05/rms
    scaled=centered*scale
    cap=min(1.,.99/np.max(np.abs(scaled)))
    capped=scaled*cap
    return (float(mean),float(scale),float(cap)),(centered,scaled,capped,capped.astype(np.float32))


def stable_probe(y):
    return stages(y,'B')[1][-1]
