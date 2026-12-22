"""Independent fixed-grid depth/range check. Usage: python range_blind_grid.py SCORER CLALL

Only aggregate counts and minimum spans are printed; no click times or data are emitted.
"""
import hashlib
import importlib.util
import sys
from fractions import Fraction

import numpy as np

SCORER_SHA256 = "1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c"


def load_scorer(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SCORER_SHA256:
            raise ValueError("scorer SHA-256 mismatch")
    spec = importlib.util.spec_from_file_location("frozen_scorer", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def indices_at(times, targets):
    """Locate corresponding click times, allowing floating arithmetic roundoff."""
    i = np.searchsorted(times, targets)
    hi = np.minimum(i, len(times) - 1)
    lo = np.maximum(i - 1, 0)
    ix = np.where(np.abs(times[lo] - targets) <= np.abs(times[hi] - targets), lo, hi)
    if not np.allclose(times[ix], targets, rtol=0, atol=1e-8):
        raise ValueError("shared click could not be matched to depth")
    return ix


def hour_sets(times):
    # Each membership can change only at t - 3600 or t. Include every
    # crossing itself and an exact rational point in every open interval.
    tt = [Fraction.from_float(float(t)) for t in times]
    crossings = sorted({x for t in tt for x in (t - 3600, t)})
    probes = crossings + [(a + b) / 2 for a, b in zip(crossings, crossings[1:])]
    return {tuple(i for i, t in enumerate(tt) if s <= t < s + 3600)
            for s in probes} - {()}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python range_blind_grid.py SCORER CLALL")
    m = load_scorer(sys.argv[1])
    clicks = m.read(sys.argv[2])
    a, b = clicks["sw19_241a"], clicks["sw19_241b"]
    ta, tb = a[0], b[0] + 4230.0
    stretches = m.bouts(ta, tb)
    if len(stretches) != 50:
        raise ValueError("expected exactly 50 shared stretches")
    rows = []
    for stretch in stretches:
        ia = indices_at(ta, stretch[:, 0])
        ib = indices_at(tb, stretch[:, 0] + stretch[:, 1])
        t, d = np.median(stretch, axis=0)
        z = np.median(np.abs(a[1, ia] - b[1, ib]))
        rows.append((t, d, z))
    rows = np.array(sorted(rows, key=lambda x: x[0]))
    t, d, z = rows.T
    blocks = np.r_[0, np.cumsum(np.diff(t) > 600)]
    mid = (t.min() + t.max()) / 2
    offsets = np.arange(-1000, 1001, 10) / 1000.0
    drifts = np.arange(-50, 51) * 1e-6
    abs_delay = np.abs(d[None, :] - offsets.repeat(len(drifts))[:, None]
                       - np.tile(drifts, len(offsets))[:, None] * (t - mid)[None, :])
    feasible = abs_delay > np.maximum(0, z / 1500 - .020)[None, :]
    ranges = np.sqrt(np.maximum(0, (1500 * abs_delay) ** 2 - z[None, :] ** 2))

    def evaluate(keep):
        if not len(keep):
            return 0, None
        valid = np.all(feasible[:, keep], axis=1)
        count = int(valid.sum())
        if not count:
            return count, None
        retained_blocks = blocks[keep]
        medians = np.column_stack([
            np.median(ranges[valid][:, keep][:, retained_blocks == block], axis=1)
            for block in np.unique(retained_blocks)
        ])
        spans = np.max(medians, axis=1) - np.min(medians, axis=1)
        return count, float(np.min(spans))

    def report(name, cases):
        results = [evaluate(keep) for keep in cases]
        fitted = [value for _, value in results if value is not None]
        value = f"{min(fitted):.6f} m" if fitted else "no fit"
        print(f"{name}: cases={len(results)}, no_fit={len(results) - len(fitted)}, minimum_span={value}")
        return results

    all_indices = np.arange(len(t))
    full = report("full", [all_indices])
    print(f"full feasible clocks: {full[0][0]}")
    report("delete_block", [all_indices[blocks != block] for block in np.unique(blocks)])
    report("delete_hour", [np.array([i for i in all_indices if i not in subset], dtype=int)
                           for subset in sorted(hour_sets(t))])


if __name__ == "__main__":
    main()
