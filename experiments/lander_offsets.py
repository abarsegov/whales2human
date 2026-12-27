"""How many published T-4254 shifts fit after arbitrary recorder-day offsets?"""
from collections import defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations
from math import radians, sin
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ldo_verify

PIN = "1aaba064e3d647088ee2e6f2105684d955a1063ca6485df2149df41b6c832c28"
LO, HI, EPS = F(4, 5), F(6, 5), F(1, 10)


def f5(r):
    return F(4, 3)*F(r["upright_arm_m"])*F(r["sin_angle"]), F(r["shift_ms"])


def upright(r):
    return 2*F(r["pair_lag_ms"]), F(r["shift_ms"])


def plant(r):
    return 2*F(r["pair_lag_ms"]), F(r["planted_ms"])


def clustered(rows, transform):
    days = defaultdict(list)
    for r in rows:
        days[r["recording"][:16]].append(transform(r))
    return list(days.values())


def support(days):
    return sum(map(len, days)), len(days)


def anchor(path, verbose):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == PIN
    rows = list(DictReader(StringIO(raw.decode("utf-8-sig"))))
    one, two = [[r for r in rows if r["look"] == label] for label in ("1", "2")]
    clear = [r for r in two if F(r["score"]) >= 4]
    first = [r for r in one if F(r["score"]) >= 4]
    base = [r for r in clear if F(r["likeness"]) >= F(4, 5) and abs(F(r["shift_ms"])) < F(19, 20)]
    real = [r for r in base if r["sin_angle"] and F(r["sin_angle"]) > 0]
    steep = [r for r in real if float(r["sin_angle"]) >= sin(radians(15))]
    screened = [r for r in real if abs(F(r["shift_ms"])) <=
                F(1, 3) + abs(F(r["four_lag_ms"])) + F(3, 50)]
    placed = [r for r in two if r["planted_ms"]]
    matched = [r for r in real if r["planted_ms"]]
    assert (len(rows), len(one), len(two), len(clear)) == (296, 38, 258, 171)
    if verbose:
        print("total first second clear-second", len(rows), len(one), len(two), len(clear))
        print("set records days zero-intercept slope")
    for label, sample, transform, n, d, target in [
            ("first", first, upright, 12, 6, -.89), ("F2", base, upright, 116, 35, -.33),
            ("F5", real, f5, 114, 34, -.34), ("steep", steep, f5, 63, 18, -.40),
            ("screened", screened, f5, 107, 33, -.04), ("planted", placed, plant, 169, 43, 1.)]:
        dayset = clustered(sample, transform)
        assert support(dayset) == (n, d)
        xy = list(map(transform, sample))
        slope = sum(x*y for x, y in xy)/sum(x*x for x, y in xy)
        assert round(float(slope), 2) == target
        if verbose:
            print(label, n, d, f"{float(slope):.6f}")
    return (clustered(real, f5), clustered(screened, f5), clustered(placed, plant),
            clustered(matched, f5), clustered(matched, plant))


def hits(day, b, eps):
    values = sorted(y-b*x for x, y in day)
    best = left = 0
    for right, y in enumerate(values):
        while y-values[left] > 2*eps:
            left += 1
        best = max(best, right-left+1)
    return best


def fixed(groups, b, eps):
    values = [hits(g, b, eps) for g in groups]
    assert values == [ldo_verify.cover(g, b, eps) for g in groups]
    return sum(values)


def need(groups, b, target):
    # At the first successful tolerance two residuals just fit in a closed window.
    grid = {F(0)}
    for day in groups:
        values = [y-b*x for x, y in day]
        grid.update(abs(x-y)/2 for x, y in combinations(values, 2))
    grid = sorted(grid)
    lo, hi = -1, len(grid)-1
    while lo+1 < hi:
        mid = (lo+hi)//2
        if fixed(groups, b, grid[mid]) >= target:
            hi = mid
        else:
            lo = mid
    assert fixed(groups, b, grid[hi]) >= target
    assert hi == 0 or fixed(groups, b, grid[hi-1]) < target
    return grid[hi]


def band(groups):
    # A subset fits a given day's offset iff every pair of its residuals
    # differs by at most 2*EPS. Its feasible slope interval is closed.
    grid = {LO, HI}
    for day in groups:
        for (x, y), (u, v) in combinations(day, 2):
            if x != u:
                for sign in (-1, 1):
                    b = (y-v+sign*2*EPS)/(x-u)
                    if LO <= b <= HI:
                        grid.add(b)
    counts = [[hits(day, b, EPS) for day in groups] for b in sorted(grid)]
    peak = max(map(sum, counts))
    assert peak == ldo_verify.max_band(groups, LO, HI, EPS)
    return peak, counts


def summarize(label, groups):
    n, d = support(groups)
    singletons = sum(len(g) == 1 for g in groups)
    wide = sum(max(x for x, y in g)-min(x for x, y in g) > 2*EPS for g in groups)
    zero, unit = [fixed(groups, b, EPS) for b in (0, 1)]
    cap, _ = band(groups)
    assert cap >= unit
    print(label, n, d, singletons, wide, zero, unit, cap)
    return n, zero, unit, cap


def primary(real, screened):
    print("set n days singleton span_gt_.2 hits_zero hits_unit hits_band")
    for label, groups in [("real", real), ("screened", screened)]:
        n, zero, unit, cap = summarize(label, groups)
        print("best-band misses", n-cap, "zero misses", n-zero, "107 possible", cap >= 107)
        for b in (0, 1):
            tol = need(groups, b, 107)
            print("b", b, "min ms for 107", tol, f"{float(tol):.7f}")


def control(real, planted, same_real, same_plant):
    n, _ = support(real)
    _, by_slope = band(real)
    misses = []
    for i, day in enumerate(real):
        # Breakpoints of the remaining days are a subset of the full grid.
        retained = max(sum(v)-v[i] for v in by_slope)
        check = ldo_verify.max_band(real[:i]+real[i+1:], LO, HI, EPS)
        assert retained == check
        misses.append(n-len(day)-retained)
    print("leave one day, minimum misses range", min(misses), max(misses))
    print("omissions permitting <=7 misses", sum(m <= 7 for m in misses), "of", len(misses))
    print("set n days singleton span_gt_.2 hits_zero hits_unit hits_band")
    summarize("planted", planted)
    assert list(map(len, same_real)) == list(map(len, same_plant))
    summarize("matched_real", same_real)
    size, zero, unit, _ = summarize("matched_plant", same_plant)
    passed = size > 0 and unit*10 >= size*9 and (unit-zero)*10 >= size
    print("matched discrimination guard", passed)


def main():
    mode, path = sys.argv[1:]
    real, screened, planted, common_real, common_plant = anchor(Path(path), mode == "anchor")
    if mode == "band":
        primary(real, screened)
    elif mode == "control":
        control(real, planted, common_real, common_plant)
    elif mode != "anchor":
        raise ValueError("use anchor, band or control")


if __name__ == "__main__":
    main()
