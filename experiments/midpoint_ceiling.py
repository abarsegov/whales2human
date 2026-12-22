"""82210f0c. python -I midpoint_ceiling.py UPSTREAM/midpoint.py DIALOGUES.csv"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import midpoint_sensitivity as ms
from midpoint_scalar import decision


def tail_count(daily):
    # Independently count flipped subsets by exact total and original floating sign comparison.
    tail = sum(sum(x for x, v in zip(daily, mask) if v) <= 0
               for mask in product((0, 1), repeat=len(daily)))
    d = list(map(float, daily))
    fp = sum(sum(x*sign for x, sign in zip(d, signs)) >= sum(d)-1e-10
             for signs in product((-1, 1), repeat=len(d)))
    assert tail == fp
    return tail


def endpoints(g, forecast, mode):
    b, y, floor = F(forecast["history"]), F(g.y), F(3*g.p, 4)+1
    def bound(z):
        return min(F(500000), max(floor, z))
    mid = bound(b+(2*g.x-b)/4)
    assert abs(float(mid)-forecast["midpoint"]) < 1e-7
    allowed = [y, bound(y)]
    if mode in ("add", "either"):
        allowed.append(bound(y+mid-b))
    if mode in ("contract", "either"):
        allowed.append(bound(y+(2*g.x-y)/4))
    return min(allowed), max(allowed), b, mid, F(g.p)


def best(lo, hi, base, mid):
    def diff(z):
        return (abs(z-base)-abs(z-mid))/1000
    vertex = hi if mid > base else lo
    check = max(diff(max(lo, min(hi, z))) for z in (lo, hi, base, mid))
    assert diff(vertex) == check
    return check, vertex


def group(values, scores, dates):
    return [mean(v for v, g in zip(values, scores) if g.b.day == d) for d in dates]


def brief(gs, rs):
    tail = tail_count(gs)
    upper, repeat = mean(gs), mean(rs)
    fail = [key for key, bad in (("gain", upper < 2), ("sign", 20*tail > 2**len(gs)),
                                   ("repeat", repeat <= 0)) if bad]
    print(round(float(upper), 6), str(tail)+"/"+str(2**len(gs)), round(float(repeat), 6),
          ",".join(fail) or "no-individual-barrier")


def run(path, csv):
    mp, scores, forecasts = ms.read(path, csv)
    panel = ms.Panel(mp, scores, forecasts)
    dates = sorted({g.b.day for g in scores})
    print("mode, omitted date, highest gain ms, smallest tail, highest advantage over repeat ms, barriers")
    for mode in ("add", "contract", "either"):
        rows = [endpoints(g, forecasts[g], mode) for g in scores]
        gain, yb = zip(*(best(lo, hi, b, m) for lo, hi, b, m, p in rows))
        repeat, yr = zip(*(best(lo, hi, p, m) for lo, hi, b, m, p in rows))
        gs, rs = group(gain, scores, dates), group(repeat, scores, dates)
        for name, arr in (("base", yb), ("repeat", yr)):
            y = np.array(arr, float)
            state, delta = decision(mp, scores, forecasts, y.tolist())
            sim = panel.score(y[None, :])
            assert state == sim[0][0] and abs(delta-sim[1][0]) < 1e-8
            if name == "base":
                np.testing.assert_allclose(sim[3][0], list(map(float, gs)), atol=1e-9, rtol=0)
                exact = tail_count(gs)
                orig = sim[3][0]
                assert exact == int(sum(panel.signs@orig >= orig.sum()-1e-10))
            else:
                alt = ((abs(y-panel.pred[3])-abs(y-panel.pred[1]))@panel.w.T)/1000
                np.testing.assert_allclose(alt, list(map(float, rs)), atol=1e-9, rtol=0)
            print(mode, name, "extreme scalar decision", state, round(delta, 6))
        print(mode, "maxima by date", *np.round(list(map(float, gs)), 6))
        print(mode, "all", end=" ")
        brief(gs, rs)
        for i, d in enumerate(dates):
            print(mode, d, end=" ")
            brief(gs[:i]+gs[i+1:], rs[:i]+rs[i+1:])
        one = [(g, row) for g, row in zip(scores, rows) if g.b.day == "2014-04-24"]
        assert len(one) == 1
        g, (lo, hi, b, m, p) = one[0]
        print(mode, "Apr24 row", g.b.row, "ms observed history midpoint repeat lo hi gain-lo gain-hi",
              *[float(z/1000) for z in (g.y, b, m, p, lo, hi, abs(lo-b)-abs(lo-m), abs(hi-b)-abs(hi-m))])
    print("all kink, rational subset, float and scalar checks passed")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
