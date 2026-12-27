"""Conditional movement contrasts on the frozen T-4008 panel."""
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
from io import StringIO
from pathlib import Path
import sys

import numpy as np

if not __debug__:
    raise RuntimeError("Assertions required")
HERE = Path(__file__).resolve().parent
PARENT = HERE / "phase-attraction/score.py"
assert sha256(PARENT.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "5e8364e94a0fce3672b5e07bed1cdd7535df1527eb5ddbdba69f8a8eb54a56d2"
)


def load(name, filename):
    spec = spec_from_file_location(name, filename)
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


parent = load("phase_attraction", PARENT)
verify = load("am_verify", HERE / "am_verify.py")
CARDINAL = np.arange(4) * np.pi / 2


def projected(z, w, cells):
    """Remove a common complex deflection per tag and selected frequency."""
    amp = np.abs(z)
    n = np.column_stack((-z.imag, z.real)) / amp[:, None]
    data = np.column_stack((amp[:, None] * n, (w * np.conj(z)).imag / amp))
    out = np.zeros_like(data)
    groups = defaultdict(list)
    for i, key in enumerate(cells):
        groups[key].append(i)
    dimensions = 0
    for ids in groups.values():
        design = n[ids]
        fit, _, rank, _ = np.linalg.lstsq(design, data[ids], rcond=1e-12)
        dimensions += len(ids) - rank
        if len(ids) > rank:
            out[ids] = data[ids] - design @ fit
    np.testing.assert_allclose(out, verify.residual(z, w, cells), atol=1e-9, rtol=0)
    return out[:, :2], out[:, 2], dimensions


def alternate(z, d, phi):
    a = np.abs(z)
    x = phi - np.angle(z)
    scale = (np.sqrt(1 - (d*np.sin(x))**2) - d*np.cos(x)) / (1+d)
    assert np.all((scale >= 0) & (scale <= 1 + 1e-12))
    return scale*z + a*d/(1+d)*np.exp(1j*phi)


def synthetic():
    parent.ideal()
    unit = np.exp(2j * np.pi * np.arange(256) / 256)
    z = np.concatenate([unit, 3*unit])
    t = np.arange(70) / 10
    d = .5 * np.minimum(1, t)
    for phi in CARDINAL:
        for values in (2*unit, z):
            target = parent.plants(values[:, None], d, phi)[0]
            mimic = alternate(values[:, None], d, phi)
            np.testing.assert_allclose(target, mimic, atol=1e-9, rtol=0)
            x, y, _ = projected(values, target[:, -1], [0] * values.size)
            b = np.array([np.cos(phi), np.sin(phi)]) / 3
            np.testing.assert_allclose(x @ b, y, atol=1e-9, rtol=0)
            rms = np.sqrt(np.mean(y*y))
            expected = 0 if values.size == 256 else np.sqrt(.5)/3
            assert abs(rms - expected) < 1e-9
    print("All four angles. Shared absolute movement, fixed amplitude: 0 deg")
    print(f"Amplitudes 1 and 3 deg, shared absolute movement: {expected:.9f} deg RMS")
    print("Amplitude-proportional deflection + no phase shift reproduces every wave to 1e-9 deg.")


def panels(root):
    parent.verify(root)
    sys.path.insert(0, str(HERE.parent / "tools"))
    with redirect_stdout(StringIO()):
        raw = parent.panels(root)
    active = parent.dates(raw[12, 0]) & parent.dates(raw[12, 30])
    ready = {lag: [r for r in raw[12, lag] if r.day in active] for lag in (0, 7, 30)}
    main = parent.disjoint(ready[0])
    assert len(ready[0]) == 1048 and len(main) == 292
    assert len({r.group for r in main}) == 6
    return main, ready


def weight(group, day):
    result = parent.weights(group, day)
    assert abs(result.sum() - 1) < 1e-10
    return result


def arrays(cases):
    z = np.asarray([r.z for r in cases])
    keys = [(r.day, int(round(r.base[1]*100))) for r in cases]
    g = np.asarray([r.group for r in cases])
    day = np.asarray([r.day for r in cases])
    return z, keys, g, day


def gram(x, w):
    return x.T @ (w[:, None] * x)


def eigen(x, wt):
    v = np.linalg.eigvalsh(gram(x, wt))
    assert v[0] > -1e-10
    return np.maximum(v, 0)


def design(cases):
    z, cells, g, day = arrays(cases)
    zero = np.zeros_like(z)
    x, _, dim = projected(z, zero, cells)
    flat_x, _, _ = projected(2*z/np.abs(z), zero, cells)
    assert np.max(np.abs(flat_x)) < 1e-9
    print("Pinned inputs OK. 1048 eligible, 292 nonoverlapping. Equal A control <1e-9.")
    print("subset n cells residual_dim rank RMS_min_deg RMS_max_deg at d=.5")
    select = [("all", g >= 0)]
    for k in sorted(set(g)):
        select.append(("only_" + str(k), g == k))
        select.append(("omit_" + str(k), g != k))
    for label, keep in select:
        keys = [c for c, ok in zip(cells, keep) if ok]
        xx, _, dimension = projected(z[keep], zero[keep], keys)
        np.testing.assert_allclose(xx, x[keep], atol=1e-9, rtol=0)
        vals = eigen(xx, weight(g[keep], day[keep]))
        print(label, int(keep.sum()), len(set(keys)), dimension, int(sum(vals > 1e-10)),
              *(f"{np.sqrt(v)/3:.9f}" for v in vals))
    assert 0 < dim < len(cases)



def fit(x, y, wt):
    sw = np.sqrt(wt)
    coef = np.linalg.lstsq(sw[:, None] * x, sw * y, rcond=1e-12)[0]
    if np.linalg.norm(coef) > .5:
        a, b = gram(x, wt), x.T @ (wt*y)

        def solve(penalty):
            return np.linalg.solve(a + penalty*np.eye(2), b)

        left, right = 0., 1.
        while np.linalg.norm(solve(right)) > .5:
            right *= 2
        for _ in range(96):
            mid = (left + right)/2
            if np.linalg.norm(solve(mid)) > .5:
                left = mid
            else:
                right = mid
        coef = solve(right)
    np.testing.assert_allclose(coef, verify.fit(x, y, wt), rtol=0, atol=1e-9)
    return coef


def score(x, y, g, day, expected=None):
    """One training fit per held linked group. No data-dependent direction search."""
    prediction = np.empty_like(y)
    groups = sorted(set(g))
    informative = 0
    for k in groups:
        test, train = g == k, g != k
        if min(eigen(x[test], weight(g[test], day[test]))) > 1e-10:
            informative += 1
        w = weight(g[train], day[train])
        b = fit(x[train], y[train], w)
        if expected is not None and min(eigen(x[train], w)) > 1e-10:
            np.testing.assert_allclose(b, expected, atol=1e-9, rtol=0)
        prediction[test] = x[test] @ b
    wt = weight(g, day)
    old, new = wt @ (y*y), wt @ ((y - prediction)**2)
    assert old > 1e-20
    return informative, np.sqrt(old), np.sqrt(new), 100*(1-new/old)


def measured(cases):
    z, keys, g, day = arrays(cases)
    w = np.array([r.target(r.pitch)*(1+abs(r.z)) for r in cases])
    x, y, dimension = projected(z, w, keys)
    return x, y, g, day, dimension


def plants(cases):
    x, y, g, day, _ = measured(cases)
    z, cells, _, _ = arrays(cases)
    # A common displacement may differ by frequency and date.
    common = np.array([np.exp(1j*(int(tag) + hz)) for tag, hz in cells])
    null = (.5 + .5*np.sin(np.angle(z))) * z + common
    _, check, _ = projected(z, null, cells)
    assert np.max(np.abs(check)) < 1e-9
    print("Shared-motion null <1e-9 deg. Both projection and constrained-fit checks active.")
    print("angle_deg informative_groups ideal_gain_pct background_gain_pct")
    gains = []
    for phi in CARDINAL:
        b = np.array([np.cos(phi), np.sin(phi)]) / 3
        delta = x @ b
        reset = parent.plants(z, .5, phi)[0]
        _, check, _ = projected(z, reset, cells)
        np.testing.assert_allclose(delta, check, atol=1e-9, rtol=0)
        ideal = score(x, delta, g, day, expected=b)
        real = score(x, y+delta, g, day)
        print(round(np.rad2deg(phi)), ideal[0], f"{ideal[3]:.8f}", f"{real[3]:.8f}")
        gains.append(real[-1])
    print("All measured-background gains >=2%:", min(gains) >= 2)



def field(main, ready):
    print("panel n dimension informative RMS_zero_deg RMS_held_deg gain_pct")
    def show(label, cases):
        x, y, g, day, dim = measured(cases)
        info, zero, held, gain = score(x, y, g, day)
        print(label, len(cases), dim, info, f"{zero:.8f}", f"{held:.8f}", f"{gain:.8f}")
        return info, gain

    count, gain = show("full", main)
    deletions = []
    for k in sorted({r.group for r in main}):
        sub = [r for r in main if r.group != k]
        deletions.append(show("omit_" + str(k), sub)[1])
    aligned = {lag: {r.line: r for r in cases} for lag, cases in ready.items()}
    common = set.intersection(*(set(panel) for panel in aligned.values()))
    shared = [r for r in ready[0] if r.line in common]
    days = parent.dates(shared)
    matched = parent.disjoint([r for r in shared if r.day in days])
    assert len([r for r in shared if r.day in days]) == 743
    print("743 anchors pass all three screens before nonoverlap.")
    result = {}
    for lag in (0, 7, 30):
        sample = [aligned[lag][r.line] for r in matched]
        assert all((r.day, r.group, r.k-10*lag) == (s.day, s.group, s.k)
                   for r, s in zip(matched, sample))
        assert [r.line for r in parent.disjoint(sample)] == [r.line for r in sample]
        result[lag] = show("matched_" + str(lag), sample)
    passes = (min([count] + [v[0] for v in result.values()]) >= 4
              and min(gain, result[0][1]) >= 2 and min(deletions) > 0
              and result[0][1] > max(result[7][1], result[30][1]))
    print("Field screen (also requires separate plant screen):", passes)



if __name__ == "__main__":
    _, folder, mode = sys.argv
    if mode == "synthetic":
        synthetic()
    elif mode == "design":
        design(panels(Path(folder))[0])
    elif mode == "plants":
        plants(panels(Path(folder))[0])
    elif mode == "field":
        field(*panels(Path(folder)))
    else:
        raise SystemExit("Choose synthetic, design, plants or field")
