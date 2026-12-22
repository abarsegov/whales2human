"""4944f6f9. python -I hawaii_support.py PATH_TO_UPSTREAM_EXPERIMENTS [--procs 2]"""
import argparse
from itertools import combinations
import multiprocessing
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_phase as phase


def decomposition(rows, grid, ix, keep):
    active = rows.sum(0)
    j = ix+1
    v = active[ix]/active[j]
    k = active[keep]/active[j]
    shifted = grid[:, ix]/grid[:, j]
    shifted_k = grid[:, keep]/grid[:, j]
    a = k-shifted_k.mean()
    b = (v-k)-(shifted-shifted_k).mean()
    assert np.isclose(v-shifted.mean(), a+b)
    print("observed, kept and omitted contributions", *np.round([v, k, v-k], 7))
    print("reference, kept and omitted contributions", *np.round([shifted.mean(), shifted_k.mean(),
                                                                  (shifted-shifted_k).mean()], 7))
    print("excess, kept, omitted", *np.round([a+b, a, b], 7))
    print("kept weight, omitted weight", *np.round([active[keep+1]/active[j], 1-active[keep+1]/active[j]], 7))
    ref = shifted.mean()
    i = int(np.argmax(rows[:, ix]-ref*rows[:, j]))
    remaining = (active[ix]-rows[i, ix])/(active[j]-rows[i, j])-ref
    return i, remaining, a+b, b


def run(root, procs):
    phase.synthetic()
    bp, data = phase.source(root)
    dates = list(bp.HELD_OUT)
    jobs = [(root.resolve(), data[date], date, True) for date in dates]
    if procs > 1:
        with multiprocessing.get_context("spawn").Pool(min(procs, len(dates))) as pool:
            results = pool.map(phase.calculate, jobs)
    else:
        results = [phase.calculate(job) for job in jobs]
    real, controls, keys = [], [], []
    grid = np.zeros((1, 12))
    for i, (date, (r, names, _, n), null, counts) in enumerate(results):
        assert n == len(r) == (744, 510, 935)[i] and r[:, 10].sum() == (227, 161, 255)[i]
        print(date, "rows, kept by clock split, median separation (s), shifted range",
              n, int(r[:, 10].sum()), round(np.median(r[:, 11]), 5), min(counts), max(counts))
        phase.describe(date, r)
        real.append(r[:, :4])
        controls.append(null[:, :4])
        keys.extend((date, *key) for key in names)
        grid = (grid[:, None, :]+null[None, :, :]).reshape(-1, 12)
    all_rows = np.vstack([item[1][0] for item in results])
    joined = all_rows.sum(0)
    assert round(joined[2]/joined[3], 4) == 9.1166
    audit = [joined[4]/joined[5], (grid[:, 4]/grid[:, 5]).mean(), joined[6]/joined[7],
             (grid[:, 6]/grid[:, 7]).mean()]
    assert np.allclose(audit, [2.2165168, -.0860936, 3.1556853, 3.0528124], rtol=0, atol=5.1e-8)
    print("reproduced earlier split", *np.round(audit, 7))
    print("pooled median span", round(np.median(all_rows[:, 11]), 5))
    phase.describe("pooled", all_rows)
    print("full minute by clock support")
    top, left, diff, omitted = decomposition(all_rows, grid, 2, 6)
    print("omitted share, >=75%", round(omitted/diff, 7) if diff else None, diff > 0 and omitted >= .75*diff)
    print("largest whole contributor, clock kept, excess after deletion", *keys[top],
          bool(all_rows[top, 10]), round(left, 7))
    print("valid-count split by clock support")
    peak, remain, total, _ = decomposition(all_rows, grid, 0, 8)
    print("largest signed contributor, clock kept, excess after deletion", *keys[peak],
          bool(all_rows[peak, 10]), round(remain, 7))
    print("date(s), combinations, observed control sd excess upper-fraction whole control whole-excess")
    group = list(range(3))
    observed, _, gap, upper = phase.readout(dates, real, controls, group)
    assert np.isclose(total, gap)
    single = [phase.readout(dates, real, controls, [i])[2] for i in group]
    leave = [phase.readout(dates, real, controls, d)[2] for d in combinations(group, 2)]
    checks = [min(map(len, real)) >= 50, observed > 0 and gap > 0, upper <= .025, sum(v > 0 for v in single) >= 2,
              min(leave) > 0, remain > 0]
    print("support direction upper dates omissions influence", *checks, "pass", all(checks))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--procs", type=int, default=1)
    arg = p.parse_args()
    run(arg.source, arg.procs)
