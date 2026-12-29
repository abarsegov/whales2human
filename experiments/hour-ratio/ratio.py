"""Paired design variance from cell totals and direct inversion for percent change."""
import sys
from math import fsum, sqrt
from pathlib import Path
from statistics import NormalDist

from frame import frame

Z = NormalDist().inv_cdf(.975)


def contrast(rows, b, a, paired=True):
    """Estimate total and sampling variance of b*before + a*after over missing hours."""
    totals, variances = [], []
    for t in rows:
        size, n = t["N"], t["n"]
        first = b*t["sum_b"]+a*t["sum_a"]
        second = b*b*t["sum_bb"]+a*a*t["sum_aa"]+2*b*a*t["sum_ba"]
        centered = second - first*first/n
        if not paired:
            centered -= 2*b*a*(t["sum_ba"]-t["sum_b"]*t["sum_a"]/n)
        assert centered >= -1e-9
        totals.append(first*size/n)
        variances.append(size*(size-n)*centered/(n*(n-1)))
    return fsum(totals), fsum(variances)


def ci(value, var):
    half = Z*sqrt(var)
    return value-half, value+half


def invert(rows,B,A):
    # Test the zero contrast for each candidate percentage. Positive scale
    # (A+B) gives the inequality directly, without treating it as fixed.
    def test(p):
        b, a = -200-p, 200-p
        return (b*B+a*A)**2-Z**2*contrast(rows,b,a)[1]
    c = test(0)
    h = 100.
    high, low = test(h), test(-h)
    k = (high+low-2*c)/(2*h*h)
    m = (high-low)/(2*h)
    if k<=0:
        raise ArithmeticError("Unbounded or degenerate confidence set")
    d = sqrt(m*m-4*k*c)
    roots = [(-m-d)/(2*k),(-m+d)/(2*k)]
    point = 200*(A-B)/(A+B)
    assert test(point)<0
    for outer,root in zip((-200.,200.),roots):
        assert test(outer)>0
        inner = point
        for _ in range(65):
            p = (inner+outer)/2
            if test(p)>0:
                outer=p
            else:
                inner=p
        assert abs(root-inner)<1e-8 and abs(test(root))/(A+B)**2<1e-8
    return roots


def evaluate(cells,base):
    pooled = base["2023"]+base["2024"]
    for key in ("all","2023","2024"):
        rows = [t for (season,_),t in cells.items() if key in ("all",season)]
        ref = pooled if key=="all" else base[key]
        db, da = -1/(3*ref["missing_before"]), 1/(3*ref["missing_after"])
        gap, var = contrast(rows,db,da)
        wrong = contrast(rows,db,da,False)[1]
        b = contrast(rows,1,0)[0]
        a = contrast(rows,0,1)[0]
        B, A = b+ref["before"], a+ref["after"]
        point = 200*(A-B)/(A+B)
        factor = 400/(A+B)**2
        linear = ci(point,contrast(rows,-A*factor,B*factor)[1])
        if key=="all":
            assert abs(gap+.08161)<1e-5 and abs(point+4.98023)<1e-5
            assert max(abs(x-y) for x,y in zip(ci(gap,var)+linear,(-.3587,.1955,-16.27,6.30)))<.01
        print(key,"added before/after %.6f %.6f"%(b,a))
        print("  missing difference %.6f SE %.6f interval %.6f %.6f"%(gap,sqrt(var),*ci(gap,var)))
        print("  diagnostic SE if covariance ignored %.6f"%sqrt(wrong))
        print("  midpoint percent %.6f linear interval %.6f %.6f"%(point,*linear))
        if "--reference" in sys.argv:
            continue
        exact = invert(rows,B,A)
        delta = max(abs(x-y) for x,y in zip(linear,exact))
        both = all(lo<=0<=hi for lo,hi in (linear,exact))
        print("  inverted %.6f %.6f largest shift %.6f"%(*exact,delta))
        if key=="all":
            print("  pooled check", "pass" if both and delta<=1 else "fail")


if __name__ == "__main__":
    evaluate(*frame(Path(sys.argv[1])))
