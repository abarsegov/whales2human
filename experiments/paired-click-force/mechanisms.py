"""FL49-01. Same raw RMS, different lengths. Input-free sanity checks."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def rms(x):
    return np.sqrt(np.mean(x*x, axis=-1))


def logs(x):
    u = np.linalg.norm(x, axis=-1)
    r = rms(10 * np.diff(u))
    v = rms(10 * np.linalg.norm(np.diff(x, axis=-2), axis=-1))
    return np.log(np.maximum(1e-12, np.stack((v, r), axis=-1)))


def main():
    amplitudes = np.random.Generator(np.random.PCG64(3996)).uniform(1., 5., (4,196,2))
    amplitudes[:,6:196:3,:] = amplitudes[:,5:195:3,::-1].copy()
    i = np.arange(200)
    angle = np.deg2rad(amplitudes.reshape(-1,1)) * np.sin(np.pi*(i/10.))**2
    signs = np.array([1,-1,-1,1])[(i//10)%4]
    assert np.count_nonzero(np.diff(signs)) == 10
    for block in signs.reshape(-1,40):
        assert sum(block)==0 and np.dot(block,np.arange(40))==0
    s, c = np.sin(angle), np.cos(angle)
    u = np.ones_like(s)
    pitch = np.stack([s, 0*u, c], -1)
    shift = np.stack([s*signs, (c-1)*signs, u], -1)
    q = rms(20*np.sin(np.diff(angle)/2))
    a = q * np.sqrt(199/10)/20
    challenge = np.stack([signs*a[:,None],0*u,u], -1)
    curves = []
    for name,x in zip(("pitch","original horizontal","constant-amplitude horizontal"),
                      (pitch,shift,challenge)):
        z = logs(x)
        direct = np.array([audit.dynamic(row) for row in x])
        np.testing.assert_allclose(z, direct, rtol=0, atol=1e-10)
        # Scalar check independent of the vector reconstruction.
        np.testing.assert_allclose(z[:,0], np.log(q), atol=1e-10, rtol=0)
        curves.append(z)
        print(name,"bins",len(z),"radial RMS after floor",
              "%.10g to %.10g"%tuple(np.exp([z[:,1].min(), z[:,1].max()])))
    p, h, alt = curves
    predicted_norm = np.sqrt(1+4*np.sin(angle/2)**2)
    np.testing.assert_allclose(np.exp(h[:,1]),rms(10*np.diff(predicted_norm)),rtol=0,atol=1e-12)
    np.testing.assert_allclose(np.linalg.norm(challenge,axis=2),np.sqrt(1+a[:,None]**2)*u,
                               rtol=0,atol=1e-14)
    print("raw log RMS max absolute differences (pitch vs two alternatives)",
          *(f"{np.max(abs(p[:,0]-v[:,0])):.2g}" for v in (h, alt)))
    print("radial log RMS separations (>1e-10)",
          *(np.sum(abs(p[:,1]-v[:,1])>1e-10) for v in (h, alt)))
    excess = np.sqrt(1+a*a)-1
    print("challenge excess over 1 g: %.9f to %.9f g"%(excess.min(),excess.max()))
    print("challenge acceleration amplitude: %.8f to %.8f g"%(a.min(),a.max()))
    assert np.all(h[:,1]>p[:,1]+1e-10) and np.all(abs(alt[:,1]-p[:,1])<=1e-10)
    print("4 s sum and first moment zero. All checks passed.")


if __name__ == "__main__":
    main()
