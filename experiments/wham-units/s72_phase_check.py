"""Independent spectral check for the prescribed WhAM pulse rotation."""

import numpy as np


_N = 1024
_FS = 16_000.0
_CARRIER_FS = 44_100.0
_BANDS = ((192 - 24, 192 + 24), (256 - 24, 256 + 24),
          (320 - 24, 320 + 24), (384 - 24, 384 + 24))
_TOL = 1e-10


def _bad(message):
    raise ValueError(message)


def verify_rotation(original, shifted, residual):
    """Verify a real length-1024 pulse array after the specified carrier rotation.

    ``residual`` is a sample count at 44.1 kHz (normally +3 or -3), and may be
    scalar or one value per leading pulse index.  The return value is the
    maximum absolute verification error; all checks must be below 1e-10.
    """
    x = np.asarray(original)
    y = np.asarray(shifted)
    if x.shape != y.shape or x.ndim < 1 or x.shape[-1] != _N:
        _bad("arrays must have equal shape and final length 1024")
    if not np.issubdtype(x.dtype, np.floating) or not np.issubdtype(y.dtype, np.floating):
        _bad("pulses must be real floating-point arrays")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        _bad("non-finite pulse")

    lead_shape = x.shape[:-1]
    r = np.asarray(residual, dtype=np.float64)
    try:
        r = np.broadcast_to(r, lead_shape if lead_shape else ())
    except ValueError:
        _bad("residual does not broadcast over pulses")
    if not np.all(np.isfinite(r)):
        _bad("non-finite residual")

    xf = np.fft.fft(x, axis=-1)
    yf = np.fft.fft(y, axis=-1)
    # A real signal must have conjugate-symmetric DFT coefficients.
    real_err = max(float(np.max(np.abs(xf - np.conj(xf[..., (-np.arange(_N)) % _N])))),
                   float(np.max(np.abs(yf - np.conj(yf[..., (-np.arange(_N)) % _N])))))
    scale = 1.0
    if real_err > _TOL * scale:
        _bad("non-real spectral representation")

    mask = np.zeros(_N, dtype=bool)
    for lo, hi in _BANDS:
        mask[lo:hi + 1] = True
        mask[-hi:-lo + 1] = True
    outside = np.concatenate((xf[..., ~mask].ravel(), yf[..., ~mask].ravel()))
    if outside.size and float(np.max(np.abs(outside))) > _TOL * scale:
        _bad("spectral leakage outside prescribed bands")

    # Every pulse must contain energy in every positive support band.
    for lo, hi in _BANDS:
        if np.any(np.sum(np.abs(xf[..., lo:hi + 1]), axis=-1) <= _TOL * scale):
            _bad("missing positive support band")

    signed_freqs = np.zeros(_N)
    for lo,hi in _BANDS:
        center=(lo+hi)*_FS/(2*_N)
        signed_freqs[lo:hi+1]=center
        signed_freqs[-hi:-lo+1]=-center
    phase = np.exp(2j * np.pi * signed_freqs * np.asarray(r)[..., None] / _CARRIER_FS)
    expected = xf * phase
    spectral_err = float(np.max(np.abs(yf - expected))) / scale
    magnitude_err = float(np.max(np.abs(np.abs(yf) - np.abs(xf)))) / scale
    norm_err = float(np.max(np.abs(np.linalg.norm(y, axis=-1) - np.linalg.norm(x, axis=-1)))) / scale

    # Compare each isolated analytic-band magnitude envelope pointwise.
    envelope_err = 0.0
    for lo, hi in _BANDS:
        band = np.zeros(_N, dtype=bool)
        band[lo:hi + 1] = True
        # Positive-frequency-only inverse FFT is the analytic band signal.
        xa = np.fft.ifft(np.where(band, xf, 0), axis=-1) * 2.0
        ya = np.fft.ifft(np.where(band, yf, 0), axis=-1) * 2.0
        envelope_err = max(envelope_err, float(np.max(np.abs(np.abs(ya) - np.abs(xa)))) / scale)

    maximum = max(spectral_err, magnitude_err, norm_err, envelope_err)
    if maximum >= _TOL:
        _bad(f"rotation verification error {maximum:.3e} >= 1e-10")
    return maximum


def _toy(sign):
    rng = np.random.default_rng(7201)
    shape = (4, 30, _N)
    spectrum = np.zeros(shape, dtype=np.complex128)
    rotated = np.zeros_like(spectrum)
    residual = np.full(shape[:-1], sign * 3.0)
    for j,k in enumerate((192,256,320,384)):
        a = rng.uniform(.2,1.,(*shape[:-1],49))
        phi = rng.uniform(-np.pi,np.pi,a.shape)
        ids=np.arange(k-24,k+25)
        turn=2*np.pi*(3000+1000*j)*residual[...,None]/44100
        for f,angle in ((spectrum,phi),(rotated,phi+turn)):
            f[...,ids]=a*np.exp(1j*angle)
            f[...,-ids]=np.conj(f[...,ids])
    return np.fft.ifft(spectrum).real,np.fft.ifft(rotated).real,residual


if __name__=="__main__":
    for sign in (-1,1):
        x,y,r=_toy(sign)
        assert verify_rotation(x,y,r)<_TOL
        # A whole-pulse fractional translation moves the envelope and must fail.
        frequencies=np.fft.fftfreq(_N,1/_FS)
        shifted=np.fft.ifft(np.fft.fft(x)*np.exp(2j*np.pi*frequencies*r[...,None]/44100)).real
        for wrong in (_toy(-sign)[1],1.01*y,shifted,y+1e-4*np.cos(2*np.pi*100*np.arange(_N)/_N)):
            with np.testing.assert_raises(ValueError):
                verify_rotation(x,wrong,r)
    print("PASS S72 multibin carrier and envelope checks")
