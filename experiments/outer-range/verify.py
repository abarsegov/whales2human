"""RNG29-03. Check the witnesses in Cartesian coordinates."""
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bounds
import cross
from cohort import validated

T = bounds.MARGIN
F = bounds.LIMIT


def changed(point, k):
    r,a,z = point
    return r*k*math.cos(math.radians(a)),r*k*math.sin(math.radians(a)),z


def direct(mid, path, factors, center_scale=1.):
    x = changed(mid,center_scale)
    return math.dist(x, changed(path[0],factors[0])) - math.dist(x, changed(path[1],factors[1]))


def check(case, f):
    mid = case.center
    result = []
    for path,sign,initial in zip(case.paths,(1,-1),case.inward):
        assert sign*(path[1][2]-path[0][2]) == initial > 0
        values = cross.limits(mid,path,f)
        for (val,factors),ref in zip(bounds.attainable(mid,path,f),values):
            assert abs(ref-val)<1e-7
            assert all(1-f <= k <= 1+f for k in factors)
            assert abs(direct(mid,path,factors)-ref)<1e-7
        result.append(values)
    return min(x[1] for x in result), min(x[0] for x in result)


def common_check(c):
    signs = []
    for path in c.paths:
        endpoint = [direct(c.center,path,(k,k),k) for k in (1-F,1+F)]
        ref = cross.common(c.center,path,F)
        assert all(math.isclose(v,w,abs_tol=1e-6,rel_tol=1e-11)
                   for v,w in zip(ref,bounds.shared(c.center,path)))
        signs.append(1 if min(endpoint)>T else -1 if max(endpoint)<-T else 0)
    label = "both" if min(signs) == 1 else "strict" if -1 in signs else "open"
    assert bounds.shared_label(c) == label
    return label

def main(repo):
    cross._test()
    complete = validated(repo)
    total = brackets = reverse = 0
    for c in complete:
        upper, lower = check(c,F)
        label = common_check(c)
        if min(c.change) < 0:
            total += 1
            assert label == "strict"
            bracket = bounds.bracket(c)
            if bracket:
                lo,hi = bracket
                assert check(c,lo/1e6)[0] < -T
                assert check(c,hi/1e6)[0] > T
                assert upper > T
                brackets += 1
            else:
                assert upper < -T
                print(c.period, c.ordinal, "best joint signed change",f"{upper:.6f}")
        else:
            assert lower < -T
            reverse += 1
    assert (total,brackets,reverse) == (13,11,9)
    print("All 22 cases checked with a single fixed center in each case")
    print(total, "strict under shared scale,", brackets, "brackets verified at both ends")
    print(reverse, "converse witnesses checked")


if __name__ == "__main__":
    main(sys.argv[1])
