"""Independent OME-01 reference: past-only, issue-relative harmonic bank."""
from fractions import Fraction
import numpy as np


def bank(prefix, fs):
    """Return normalized complex fits (sensor, window, axis), newest window first.

    prefix has shape (N, 6), columns A[0:3], M[0:3]; issue tick is N.
    """
    x = np.asarray(prefix, dtype=float)
    rate = Fraction(str(fs))
    if x.ndim != 2 or x.shape[1] != 6 or rate not in (Fraction(10), Fraction(25, 2)):
        raise ValueError("expected (N, 6) and fs 10 or 12.5")
    out = np.empty((2, 12, 3), dtype=complex)
    for j in range(12):
        start = -Fraction(11, 2) - 5*j
        lo = -((-rate*start).numerator // (-rate*start).denominator)  # ceil(rate*start)
        end = rate*(start+5)
        hi = -((-end.numerator)//end.denominator)
        k = np.arange(lo, hi)
        if len(k) == 0 or len(x)+lo < 0 or hi > 0:
            raise ValueError("prefix does not cover the full bank")
        values = x[len(x)+k]
        if not np.isfinite(values).all():
            raise ValueError("bank contains nonfinite samples")
        u = k / float(rate)
        trend = np.column_stack((np.ones(len(k)), u-u.mean()))
        harmonic = np.column_stack((np.cos(2*np.pi*u/5), np.sin(2*np.pi*u/5)))
        # Frisch-Waugh-Lovell: remove the trend from both response and basis.
        d = np.linalg.lstsq(trend, np.column_stack((values, harmonic)), rcond=None)[0]
        residual = np.column_stack((values, harmonic)) - trend @ d
        h = residual[:, 6:]
        coeff = np.linalg.solve(h.T @ h, h.T @ residual[:, :6])
        z = (coeff[0] - 1j*coeff[1]).reshape(2, 3)
        norm = np.linalg.norm(z, axis=1, keepdims=True)
        out[:, j, :] = np.divide(z, norm, out=np.zeros_like(z), where=norm >= 1e-12)
    return out


def _self_test():
    for fs in (10, 12.5):
        n = int(80*fs)
        k = np.arange(n)-n
        u = k/fs
        phase = 0.37
        amplitudes = np.array([1., 2., -3., 4., -2., 1.])
        x = np.cos(2*np.pi*u[:, None]/5 + phase)*amplitudes
        x += (2 + .007*u[:, None])*np.arange(1, 7)
        got = bank(x, fs)
        expected = (amplitudes.reshape(2, 3) /
                    np.linalg.norm(amplitudes.reshape(2, 3), axis=1, keepdims=True)
                    * np.exp(1j*phase))
        np.testing.assert_allclose(got, np.broadcast_to(expected[:, None, :], got.shape), atol=2e-12)
        # Rotation of all three axes rotates the complex fitted vector identically.
        rotation = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
        xr = x.copy()
        xr[:, :3] = x[:, :3] @ rotation.T
        xr[:, 3:] = x[:, 3:] @ rotation.T
        np.testing.assert_allclose(bank(xr, fs), got @ rotation.T, atol=2e-12)
        # At an earlier anchor, the same oscillation has phase -omega*L.
        lag_ticks = round(3.2*fs)
        earlier = bank(x[:-lag_ticks], fs)[:, 0, :]
        projected = got[:, 0, :] * np.exp(-2j*np.pi*(lag_ticks/fs)/5)
        np.testing.assert_allclose(earlier, projected, atol=2e-12)
    print("OME independent bank self-tests passed (10, 12.5 Hz)")


if __name__ == "__main__":
    _self_test()
