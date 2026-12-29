"""Bounds for one fixed projection and a common residual-cue adjustment."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import arrays, cases_at, read_inputs
from predict import forecast
from independent import check


def moments(error, cue, g):
    mats, cross, energy = [], [], []
    for group in np.unique(g):
        local = group == g
        e, u = error[local], cue[local]
        mats.append(e.T @ e / len(u))
        cross.append(u @ e / len(u))
        energy.append(u @ u / len(u))
    return np.array(mats), np.array(cross), np.array(energy)


def minimize(aa, bb, ss):
    if min(ss) <= 0:
        raise ValueError("no timing residual in one group")
    # Constant coordinate scaling changes neither projection family nor value.
    scale = np.diag(aa.mean(0))**0.5
    A = aa / scale[:, None] / scale[None, :] / ss[:, None, None]
    B = bb / scale / ss[:, None]
    np.linalg.cholesky(A)
    w = np.ones(len(ss)) / len(ss)
    for step in range(4001):
        mat = (w @ A.reshape(len(w), -1)).reshape(4, 4)
        vec = w @ B
        z = np.linalg.solve(mat, vec)
        upper = z @ vec
        az = (A @ z) @ z
        bz = B @ z
        grad = 2*bz - az
        if upper <= 0:
            return w/ss, None, step, 0., 0.
        lower = max(0., upper * np.min((2*bz - upper) / az))
        if upper-lower <= 1e-10 or step == 4000:
            break
        i = np.argmax(np.where(w > 0, grad, -np.inf))
        j = np.argmin(grad)
        if i == j:
            break
        H, h = A[j] - A[i], B[j] - B[i]

        def derivative(x):
            y = np.linalg.solve(mat + x*H, vec + x*h)
            return (2*h-H@y) @ y

        lo, hi = 0., w[i]
        if derivative(hi) > 0:
            for _ in range(43):
                mid = (hi + lo) / 2
                if derivative(mid) < 0:
                    lo = mid
                else:
                    hi = mid
            delta = (lo+hi)/2
        else:
            delta = hi
        if w[i] - delta == w[i] or w[j] + delta == w[j]:
            break
        w[i] -= delta
        w[j] += delta
    return w/ss, z/upper/scale, step, lower, upper


def oracle(e, u, g):
    a, b, s = moments(e, u, g)
    lam, v, n, lo, hi = minimize(a, b, s)
    high, low = check(e, u, g, lam, v)
    assert high >= low and abs(hi-high) < 1e-9 and abs(lo-low) < 1e-9
    print("groups", " ".join(np.unique(g)), "steps", n)
    print("  weights", " ".join(repr(float(x)) for x in lam))
    if v is not None:
        print("  witness", " ".join(repr(float(x)) for x in v))
    print("  fraction low high (outward)", repr(float(low)), repr(float(high)))
    return low, high


def run(data):
    pred, p, _ = forecast(data)
    _, y, c, g = data[:4]
    e, u = y - pred[:, 2], c - p
    pooled = check(e, u, g, np.ones(len(set(g))))[0]
    print("equal-group pooled oracle upper, fraction", repr(float(pooled)))
    print("nominal, then five-group subsets without refitting")
    low, high = oracle(e, u, g)
    five = []
    for k in np.unique(g):
        ix = g != k
        five.append(oracle(e[ix], u[ix], g[ix]))
    print("full bracket, percent", f"{100*low:.9f}", f"{100*high:.9f}")
    print("best five bracket, percent", f"{100*max(t[0] for t in five):.9f}",
          f"{100*max(t[1] for t in five):.9f}")


if __name__ == "__main__":
    db = read_inputs.read(*sys.argv[1:])
    data, _ = arrays(db, cases_at(db)[0])
    run(data)
