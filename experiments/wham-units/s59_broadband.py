"""S59 broadband control. No pulse timing targets or schedule metadata enter here."""
import numpy as np
STEP=24576000
DEN=88200


def peaks(x,radius):
    enabled=np.flatnonzero(x>=4*x.mean())
    selected=[]
    while len(enabled):
        pos=enabled[np.argmax(x[enabled])]
        selected.append(int(pos))
        enabled=enabled[abs(enabled-pos)>radius]
    return sorted(selected)


def controls(wave,grid,origin):
    assert wave.shape==(160000,) and grid.shape==(459,)
    centers=np.rint(grid/DEN).astype(np.int64)-origin
    assert centers[0]>=256 and centers[-1]+256<len(wave)
    energy=np.convolve(wave**2,np.hanning(513),'same')
    part=energy[centers[0]:centers[-1]+1]
    assert np.isfinite(part).all() and part.mean()>0.
    native=[(int(centers[0])+origin+i)*DEN for i in peaks(part,800)]
    return energy[centers],native
