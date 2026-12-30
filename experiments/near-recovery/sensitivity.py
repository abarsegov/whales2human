"""Fixed-score diagnostics. These do not estimate error rates from the plant files."""
from fractions import Fraction as F
from math import ceil
import numpy as np

from recount import check, binom, panel
from fl72_count import count


def crossing(fn, goal):
    lo,hi = 0.,1.-1e-8
    assert fn(lo) < goal < fn(hi)
    for _ in range(56):
        mid = (lo+hi)/2
        if fn(mid) < goal:
            lo = mid
        else:
            hi = mid
    return hi


def threshold(j,w,counts,target):
    n,m,e,l = map(int,counts)
    k = F(2*j*n,w*m)
    down = max(0,ceil(l - target*e/k))
    up = max(0,ceil(e - k*l/target))
    return down if down < l else None,up if up < e else None


def main():
    cases,panels,j,w,draws,interval = check()
    print("file J W early late hits-E hits-L minimum late losses to <=2.98 and early losses to >=2.98")
    for name,rows in panels.items():
        counts = list(map(int,panel(rows).sum(axis=0)))
        pair = threshold(j,w,counts,F(298,100))
        expected = (j,w,*counts,*pair)
        assert count(cases,rows) == expected
        print(name,*expected)
    n,m,e,l = map(int,panel(panels["plants-near.csv.gz"]).sum(axis=0))
    r = F(e*m,l*n)
    effect = F(2*j,w)/r
    for target in (F(298,100),F(1)):
        low,_ = threshold(j,w,(n,m,e,l),target)
        current = effect*(l-low)/l
        previous = effect*(l-low+1)/l
        assert current <= target < previous
        print("near to",float(target),"losses",low,"of",l,
              "adjacent ratios",f"{float(previous):.7f}",f"{float(current):.7f}")
    tail = lambda d: binom(draws/(1-d)).mean()
    critical = crossing(tail,.05)
    assert abs(tail(critical)-.05) < 1e-10
    lower = 1-1/interval[0]
    assert abs(interval[0]*(1-lower)-1) < 1e-10
    print("proportional later losses only, tail=.05",f"{critical:.8f}",
          "lower=1",f"{lower:.8f}")
    assert all(F(e,n)*(1-d)/(F(l,m)*(1-d)) == r for d in (F(1,10),F(1,2),F(9,10)))
    print("equal proportional losses cancel")

    # The early share of successful latent pairs is s=R*r/(2+R*r).
    # The measured share equals (1-a)*s + b*(1-s).
    f = F(j,j+w)
    def implied(a,b):
        assert 0<=a<1 and 0<=b<1 and a+b<1 and b<f<1-a
        return 2*(f-b)/(r*(1-a-f))
    assert implied(0,0)==effect
    s0 = r/(2+r)
    b = (f-s0)/(1-s0)
    a = 1-f/s0
    assert 0 < b < 1 and a < 0
    assert implied(0,b)==1 and s0+b*(1-s0)==f
    assert implied(F(1,10),0)>effect
    print("f",float(f),"latent early at ratio 1",f"{float(s0):.8f}")
    print("later to early alone for ratio 1",f"{float(b):.8f}",
          "early to later alone",f"{float(a):.8f}","infeasible")
    print("early to later at 10 percent gives",f"{float(implied(F(1,10),0)):.8f}")


if __name__ == "__main__":
    main()
