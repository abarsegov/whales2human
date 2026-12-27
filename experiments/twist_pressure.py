"""TWC-03. Can a shared vertical trajectory reproduce the local depth contrasts?"""
import sys

import numpy as np

from twist_closure import L, G, BUDGET, grid, basis
from twist_motion import load, assemble


def half(t, samples, amp, r, h, order):
    x, w = grid(t, order)
    a, b, p = samples.T
    along = np.interp(x, t, a)*h
    horizontal = np.interp(x, t, b)*r
    kernel = G*w*(L-x)
    s = basis(x)@amp
    high = kernel@(along + horizontal - 1)
    low = high - kernel@horizontal * BUDGET**2/(2*r*r)
    witness = kernel@(along + horizontal*np.sqrt(1-s*s) - 1)
    return np.array([np.interp(L, t, p)-p[0], low, witness, high])


def audit(label, data):
    p, lo, witness, hi = data.transpose(2, 0, 1)
    assert (lo <= witness+1e-12).all() and (witness <= hi+1e-12).all()
    print(label, "pairs endpoints", len(data), p.size)
    print("median abs observed, median abs reference, max band width (m)",
          *(f"{v:.8f}" for v in (np.median(abs(p)), np.median(abs(hi)), np.max(hi-lo))))
    d = []
    for direction in (1, -1):
        residual = np.maximum(0., np.maximum(lo-direction*p, direction*p-hi))
        d.append(residual)
        print("sign", direction, "median abs reference and witness error (m)",
              *(f"{v:.8f}" for v in (np.median(abs(direction*p-hi)),
                                      np.median(abs(direction*p-witness)))))
    print("direction allowance_m outside fraction_outside complete_pairs")
    for name, error in zip(("+", "-", "either"), [*d, np.minimum(*d)]):
        for tolerance in (0, .01, .10):
            passed = error <= tolerance+1e-10
            print(name, f"{tolerance:.2f}", (~passed).sum(), f"{1-passed.mean():.6f}",
                  passed.all(axis=1).sum())


def run(base, folder):
    panel, schedules, phi, flip = load(base, folder)
    valid, profiles = assemble(panel, schedules, phi, flip, verbose=False)
    contrasts = []
    biggest = 0.
    for i, schedule in enumerate(schedules):
        records = []
        for j, (t, side) in enumerate(schedule):
            def integrate(order):
                return sum(half(t, samples, amp, panel.rad[i], panel.h[i], order)
                           for samples, amp in zip(side, profiles[i, j], strict=True))
            first, second = integrate(6), integrate(12)
            biggest = max(biggest, np.max(abs(first-second)))
            records.append(second)
        contrasts.append(records)
    assert biggest < 1e-10
    contrasts = np.array(contrasts)
    print("PASS six versus twelve Gaussian nodes per segment, disagreement <1e-10 m")
    audit("reversible", contrasts[flip])
    audit("stable", contrasts[~flip])
    print("reversible with unused profiles after closure check", sum(flip & ~valid))


if __name__ == "__main__":
    assert __debug__
    run(*sys.argv[1:])
