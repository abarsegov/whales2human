"""Independent audit of the synthetic s53 fits against s52 tracks.

Usage: python work/s53_geometry.py [--tracks PATH] [--fits PATH]
       python work/s53_geometry.py --toy

The default input paths are next to this script. This script requires NumPy.
It does not read or write anything in toy mode.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np


DRAW = 24
POLICY = 2
VIEW = 2
FRAME = 459
WINDOW = slice(12, 447)
N = 435
TOL = 1e-8


def _require_array(data: np.lib.npyio.NpzFile, key: str, shape: tuple[int, ...]) -> np.ndarray:
    if key not in data:
        raise ValueError(f"missing key: {key}")
    a = data[key]
    if a.dtype != np.dtype("float64") or a.shape != shape:
        raise ValueError(f"{key}: expected float64 {shape}, got {a.dtype} {a.shape}")
    if not np.isfinite(a).all():
        raise ValueError(f"{key}: non-finite values")
    return a


def _check(label: str, found: np.ndarray, expected: np.ndarray) -> float:
    if found.shape != expected.shape:
        raise ValueError(f"{label}: shape mismatch {found.shape} versus {expected.shape}")
    err = float(np.max(np.abs(found - expected)))
    if not np.isfinite(err) or err > TOL:
        raise ValueError(f"{label}: max absolute error {err:.3g} exceeds {TOL:.0e}")
    return err


def _hats() -> np.ndarray:
    t = np.arange(N, dtype=np.float64)
    knots = np.linspace(0.0, N - 1.0, 9)
    eye = np.eye(9, dtype=np.float64)
    return np.column_stack([np.interp(t, knots, eye[k]) for k in range(9)])


HATS = _hats()


def _basis(base: np.ndarray, model: int) -> np.ndarray:
    """Return a 435-row design matrix for one 459-frame receiver trace."""
    if model == 0:
        return base[WINDOW, None]
    shifted = np.column_stack((base[11:446], base[12:447], base[13:448]))
    if model == 1:
        return shifted
    if model == 2:
        return (shifted[:, :, None] * HATS[:, None, :]).reshape(N, 27)
    raise ValueError(f"unknown model: {model}")


def _qr_coeff(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Full unweighted OLS with a QR decomposition and no intercept."""
    q, r = np.linalg.qr(x, mode="reduced")
    if np.linalg.matrix_rank(r) != x.shape[1]:
        raise ValueError("rank deficient design matrix")
    return np.linalg.solve(r, q.T @ y)


def _fit_errors(base: np.ndarray, raw: np.ndarray, residual: np.ndarray,
                cross: np.ndarray) -> tuple[float, float]:
    max_residual = 0.0
    max_cross = 0.0
    for draw in range(DRAW):
        for policy in range(POLICY):
            for effect in range(11):
                for model in range(3):
                    x = [_basis(base[draw, policy, effect, view], model)
                         for view in range(VIEW)]
                    y = [raw[draw, policy, effect, view] for view in range(VIEW)]
                    beta = [_qr_coeff(x[view], y[view]) for view in range(VIEW)]
                    for view in range(VIEW):
                        own = y[view] - x[view] @ beta[view]
                        other = y[view] - x[view] @ beta[1 - view]
                        label = f"draw={draw} policy={policy} effect={effect} model={model} view={view}"
                        max_residual = max(max_residual, _check(
                            f"residual {label}", residual[draw, policy, effect, model, view], own))
                        max_cross = max(max_cross, _check(
                            f"cross {label}", cross[draw, policy, effect, model, view], other))
    return max_residual, max_cross


def _expected_from_tracks(tracks: np.ndarray, patch: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # Version pairs are ordered Local, Early, Late, Solo; edit pairs are even, odd.
    c = tracks[..., 0, :]
    scale = c.std(axis=(2, 4), ddof=0)  # draw, policy, view
    if np.any(scale <= 0):
        raise ValueError("zero natural scale")
    natural = (c[:, :, 1::2] - c[:, :, 0::2]) / scale[:, :, None, :, None]
    patch_d = (patch[:, :, :, :, 1] - patch[:, :, :, :, 0]) / scale[:, :, None, None, :, None]
    local, early, late, solo = (natural[:, :, k] for k in range(4))
    core_inside = patch_d[:, :, 0, 0]
    core_outside = patch_d[:, :, 0, 1]
    wide_inside = patch_d[:, :, 1, 0]
    wide_outside = patch_d[:, :, 1, 1]
    bases = [solo, solo, solo, core_inside, solo, wide_inside] + [solo] * 5
    changed = [early, late, core_outside, local, wide_outside, local]
    expected_base = np.stack(bases, axis=2)
    expected_raw = np.empty((DRAW, POLICY, 11, VIEW, N), dtype=np.float64)
    for effect in range(6):
        expected_raw[:, :, effect] = (changed[effect][..., WINDOW] - bases[effect][..., WINDOW]) / 2.0
    b = solo[..., WINDOW]
    expected_raw[:, :, 6] = 0.06 * b
    expected_raw[:, :, 7] = (solo[..., 11:446] - solo[..., 12:447]) / 2.0
    alternating = np.array([1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0])
    modulation = np.interp(np.arange(N), np.linspace(0, N - 1, 9), alternating)
    expected_raw[:, :, 8] = 0.06 * b * (1.0 + 0.5 * modulation)
    # Effects 9 and 10 are seeded synthetic controls; their raw values are
    # treated as supplied. Their fits are still independently checked.
    return expected_base, expected_raw


def audit(tracks_path: Path, fits_path: Path) -> None:
    with np.load(tracks_path, allow_pickle=False) as source:
        tracks = _require_array(source, "tracks", (DRAW, POLICY, 8, VIEW, 6, FRAME))
        patch = _require_array(source, "patch", (DRAW, POLICY, 2, 2, 2, VIEW, FRAME))
    with np.load(fits_path, allow_pickle=False) as source:
        base = _require_array(source, "base", (DRAW, POLICY, 11, VIEW, FRAME))
        raw = _require_array(source, "raw", (DRAW, POLICY, 11, VIEW, N))
        residual = _require_array(source, "residual", (DRAW, POLICY, 11, 3, VIEW, N))
        cross = _require_array(source, "cross", (DRAW, POLICY, 11, 3, VIEW, N))
    expected_base, expected_raw = _expected_from_tracks(tracks, patch)
    eb = _check("base", base, expected_base)
    er = _check("raw effects 0:9", raw[:, :, :9], expected_raw[:, :, :9])
    rr, cr = _fit_errors(base, raw, residual, cross)
    print(f"PASS base={eb:.3g} raw={er:.3g} residual={rr:.3g} cross={cr:.3g}; tolerance={TOL:g}")
    print("Effects 9 and 10: raw seed values not independently reconstructed; fits checked.")


def toy() -> None:
    """Exercise scale, comparison mapping, QR projection, and receiver transfer."""
    t = np.arange(FRAME, dtype=np.float64)
    tracks = np.empty((DRAW, POLICY, 8, VIEW, 6, FRAME), dtype=np.float64)
    for version in range(8):
        for view in range(VIEW):
            for channel in range(6):
                wave = (np.sin((0.011 + 0.001 * view) * t + 0.17 * version)
                        + 0.15 * np.cos((0.043 + 0.002 * channel) * t))
                tracks[:, :, version, view, channel] = wave + 0.03 * version
    patch = np.empty((DRAW, POLICY, 2, 2, 2, VIEW, FRAME), dtype=np.float64)
    for mask in range(2):
        for arm in range(2):
            for edit in range(2):
                patch[:, :, mask, arm, edit] = (
                    0.2 * mask + 0.1 * arm + 0.04 * edit
                    + np.sin(0.017 * t)[None, None, None, :] * (1 + 0.03 * edit))
    base, raw = _expected_from_tracks(tracks, patch)
    assert base.shape == (DRAW, POLICY, 11, VIEW, FRAME)
    assert raw.shape == (DRAW, POLICY, 11, VIEW, N)
    x0 = _basis(base[0, 0, 0, 0], 0)
    x1 = _basis(base[0, 0, 0, 1], 0)
    y0, y1 = 0.11 * x0[:, 0], -0.07 * x1[:, 0]
    b0, b1 = _qr_coeff(x0, y0), _qr_coeff(x1, y1)
    _check("toy own 0", y0 - x0 @ b0, np.zeros(N))
    _check("toy own 1", y1 - x1 @ b1, np.zeros(N))
    _check("toy cross 0", y0 - x0 @ b1, 0.18 * x0[:, 0])
    _check("toy cross 1", y1 - x1 @ b0, -0.18 * x1[:, 0])
    for model in range(3):
        x = _basis(base[0, 0, 0, 0], model)
        y = x @ np.linspace(-0.03, 0.04, x.shape[1])
        _check(f"toy model {model}", y - x @ _qr_coeff(x, y), np.zeros(N))
    print("PASS toy scale, comparison mapping, 3 QR designs, and receiver transfer")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument("--tracks", type=Path, default=here / "s52-tracks.npz")
    parser.add_argument("--fits", type=Path, default=here / "s53-fits.npz")
    parser.add_argument("--toy", action="store_true")
    args = parser.parse_args()
    if args.toy:
        toy()
    else:
        audit(args.tracks, args.fits)


if __name__ == "__main__":
    main()
