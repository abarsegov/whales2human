"""Best and worst selective recovery at fixed T-91 forecasts. Python >=3.11."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path
import runpy
import sys

RIVALS = ("history", "reverse", "repeat")


def load(csv_path):
    path = Path(__file__).with_name("midpoint.py")
    assert sha256(path.read_bytes()).hexdigest() == "ce479d05205f925801ce70bac2c994ec65a6a5b5d724059e760fe1206472a16d"
    a = runpy.run_path(str(path))
    targets, pool = a["opportunities"](list(a["read_calls"](csv_path)))
    groups, status = defaultdict(list), Counter()
    for g in targets:
        h = a["predict"](g, pool[g.k])
        assert g.y is None or g.y <= 500000
        status[g.y is None, h is None] += 1
        if h is None:
            continue
        # Match the exact quarter step without the phase division's floating roundoff.
        lo = F(3*g.p, 4) + 1
        h = F(h)
        v = {"history": h, "repeat": F(g.p)}
        for name, sign in (("midpoint", 1), ("reverse", -1)):
            v[name] = min(F(500000), max(lo, h + sign*(2*g.x-h)/4))
            assert abs(v[name] - a["adjust"](g, float(h), g.x/g.p, sign)) < 1e-7
        assert all(lo <= x <= 500000 for x in v.values())
        groups[g.b.day].append((g.b.row, g.y, v, (3*g.p)//4 + 1))
    print("status (unobserved, abstained)", dict(status))
    assert status == {(False, False):140, (False, True):4, (True, False):46, (True, True):2}
    assert len(groups) == 7
    return groups


def gain(y, v, name):
    return abs(y-v[name]) - abs(y-v["midpoint"])


def bounds(day, name, sign=1, integer=False):
    """Maximize sign times gain for each possible number of returned calls."""
    obs = [sign*gain(y, v, name) for _, y, v, _ in day if y is not None]
    options = []
    for key, y, v, lo in day:
        if y is not None:
            continue
        optimum = v["midpoint"] if sign == 1 else v[name]
        r = sign*gain(optimum, v, name)
        assert r == abs(v["midpoint"]-v[name])
        if integer:
            # Piecewise linear, so endpoints and adjacent integers at kinks suffice.
            choices = {lo, 500000}
            for x in (v["midpoint"], v[name]):
                choices.update((int(x), int(x)+1))
            r = max(sign*gain(i, v, name) for i in choices if lo <= i <= 500000)
        options.append((r, key))
    options.sort(reverse=True)
    values = [s/(len(obs)+j) for j, s in enumerate(
        accumulate((r for r, _ in options), initial=sum(obs)))]
    # Separate certificate. At a proposed optimum z the maximum possible
    # adjusted total sum(gain - z) must be exactly zero.
    z = max(values)
    assert sum(obs) - len(obs)*z + sum(max(0, r-z) for r, _ in options) == 0
    return values


def by_count(arrays):
    """For each total recovered, allocate the budget across dates."""
    dp = {0:(F(0), ())}
    for row in arrays:
        after = {}
        for k, (s, seq) in dp.items():
            for j, v in enumerate(row):
                pair = s + v, seq + (j,)
                if k+j not in after or pair > after[k+j]:
                    after[k+j] = pair
        dp = after
    return {k:(v/len(arrays), seq) for k, (v, seq) in sorted(dp.items())}


def ms(q):
    return round(float(q)/1000, 7)


def mean(values):
    return sum(values)/len(values)


def run(groups):
    dates = sorted(groups)
    for name in ("midpoint",) + RIVALS:
        mae = mean([mean([abs(v[name]-y) for _, y, v, _ in groups[d] if y is not None])
                    for d in dates])
        print("MAE", name, ms(mae))
    for name in RIVALS:
        curves = [bounds(groups[d], name) for d in dates]
        low = [bounds(groups[d], name, -1) for d in dates]
        integer = [bounds(groups[d], name, integer=True) for d in dates]
        best = [max(row) for row in curves]
        for d, r, l in zip(dates, curves, low):
            print(name, d, "scored,optional", len(groups[d])-len(r)+1, len(r)-1,
                  "at k=0", ms(r[0]), "min,max", ms(-max(l)), ms(max(r)),
                  "argmax", r.index(max(r)), "omit max", ms((sum(best)-max(r))/6))
        upper_all, lower_all = mean([r[-1] for r in curves]), -mean([r[-1] for r in low])
        print("summary", name, "observed", ms(mean([r[0] for r in curves])),
              "all", ms(lower_all), ms(upper_all), "any", ms(-mean([max(r) for r in low])),
              ms(mean(best)), "integer max", ms(mean([max(r) for r in integer])))
        if name == "history":
            assert round(ms(lower_all), 2) == -4.58 and round(ms(upper_all), 2) == 1.71
            for label, matrix in (("continuous", curves), ("integer", integer)):
                options = by_count(matrix)
                assert len(options) == 47
                for cutoff in [0, 2000]:
                    feasible = [(k, ms(v), seq) for k, (v, seq) in options.items()
                                if (v > 0 if cutoff == 0 else v >= cutoff)]
                    print(label, "first", cutoff, feasible[:1])
                    if feasible:
                        k = feasible[0][0]
                        print("previous upper", k-1, ms(options[k-1][0]))
            flips = sum(sum(s*v for s, v in zip(signs, best)) >= sum(best)
                        for signs in product((-1, 1), repeat=len(dates)))
            print("minimum sign fraction", flips, "of", 2**len(dates))


if __name__ == "__main__":
    run(load(Path(sys.argv[1])))
