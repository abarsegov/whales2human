"""Decompose the gain change from sampling vertical travel more often."""
import argparse
from collections import defaultdict
from math import floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_travel import cohort, DAYS


def levels(p, stop):
    """Shares at four rates and at equal addition, then two additive share changes."""
    raw = np.asarray(p[stop-80:stop+1], dtype=float)
    assert len(raw) == 81 and np.isfinite(raw).all()
    totals = []
    for step in (10, 5, 2, 1):
        d = np.abs(np.diff(raw[::step]))
        totals.append(.1+d.reshape(2, -1).sum(axis=1))
    shares = [a/(a+b) for a, b in totals]
    u, v = totals[3]-totals[0]
    inc = np.diff(raw).reshape(8, 10)
    up = np.maximum(inc, 0).sum(axis=1)
    down = np.maximum(-inc, 0).sum(axis=1)
    extra = 2*np.minimum(up, down).reshape(2, 4).sum(axis=1)
    np.testing.assert_allclose([u, v], extra, rtol=0, atol=1e-11)
    denom = sum(totals[3])
    volume = -(shares[0]-.5)*(u+v)/denom
    timing = (u-v)/(2*denom)
    equal = (totals[0][0]+(u+v)/2)/denom
    assert abs(shares[0]+volume-equal) < 1e-12
    assert abs(equal+timing-shares[-1]) < 1e-12
    return np.array([*shares, equal, volume, timing])


def score(d, outcome_b, outcome_a, history_b, history_a):
    target = outcome_b+outcome_a
    past = history_b+history_a
    error = target-past
    gains = 2*d*error[:5]-d*d
    direct = error[:5]**2-(error[:5]-d)**2
    np.testing.assert_allclose(gains, direct, rtol=0, atol=1e-14)
    changes = 2*d*np.array([target[-2], target[-1], -past[-2], -past[-1]])
    role = 2*d*np.array([outcome_b[-2:].sum()-history_b[-2:].sum(),
                         outcome_a[-2:].sum()-history_a[-2:].sum()])
    assert abs(gains[0]+sum(changes)-gains[3]) < 1e-12
    assert abs(gains[0]+changes[0]+changes[2]-gains[4]) < 1e-12
    assert abs(sum(role)-sum(changes)) < 1e-12
    mixed = np.array([target[3]-past[0], target[0]-past[3]])
    swap = mixed**2-(mixed-d)**2
    np.testing.assert_allclose(swap-gains[0], changes.reshape(2, 2).sum(axis=1), atol=1e-13, rtol=0)
    return np.r_[gains, changes, role, swap]


def panels(et, rows, lookup):
    results = {"relative": defaultdict(list), "parent": defaultdict(list)}
    for r in rows:
        a, b, _, _, x, y, _ = lookup[r["a"], r["b"]]
        d = .05*et["cue"](b)
        ha, hb = levels(x, r["i"]), levels(y, floor(10*b.end))
        fa, fb = levels(x, floor(10*(a.end+1))+80), levels(y, r["j"]+80)
        later = levels(y, r["j"])
        assert abs(fb[0]-r["target"]) < 1e-11
        assert abs(.325+.25*later[0]+.10*ha[0]-r["base"]) < 1e-11
        # Center the five share levels, leave the two additive changes alone.
        center = np.array([.5]*5+[0, 0])
        rel = score(d, fb, -fa, .15*hb, -.15*ha)
        own = score(d, fb-center, 0*fa, .25*(later-center), .10*(ha-center))
        for name, vector in (("relative", rel), ("parent", own)):
            results[name][r["day"]].append(vector)
            if r["day"] == DAYS[-1]:
                results[name]["seven" if r["seven"] else "rest"].append(vector)
    return results


def run(args):
    args.keys = None
    results = panels(*cohort(args))
    for name, by_date in results.items():
        avg = {k: np.mean(v, axis=0) for k, v in by_date.items()}
        avg["earlier"] = np.mean([avg[k] for k in DAYS[:3]], axis=0)
        avg["omit078"] = (avg[DAYS[0]]+avg[DAYS[2]])/2
        if name == "relative":
            np.testing.assert_allclose(avg["earlier"][[0, 3]],
                                       [.0005391195, -.0001354080], rtol=0, atol=1e-10)
            np.testing.assert_allclose(avg[DAYS[-1]][[0, 3]],
                                       [-.0000480332, -.0000511658], rtol=0, atol=1e-10)
        else:
            assert abs(avg["earlier"][0]-.000543) < 1e-6
            assert abs(avg[DAYS[-1]][0]-.00001496) < 1e-8
        for group, vector in avg.items():
            print(name, group, *(f"{v*1e6:.4f}" for v in vector))
        drop = avg["earlier"][0]-avg["earlier"][3]
        print("078-fraction", name, (avg[DAYS[1]][0]-avg[DAYS[1]][3])/(3*drop) if drop else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("code", "table", "pressure"):
        parser.add_argument(field, type=Path)
    run(parser.parse_args())
