"""Independent, derivative-free check. Reads only the published count table."""
import heapq
from fractions import Fraction as F
from pathlib import Path


def update(p, multiplier):
    return multiplier*p/(1-p+multiplier*p)


def gain(p, q, y):
    return (p-y)**2 - (q-y)**2


def enclose(mean, tol=F(1,10**7)):
    # Favor y=0. The best downward shift is q=p/(2-p).
    def q(p):
        return p/(2-p)

    def attained(p):
        return (p-q(p))**2 if mean else gain(p, q(p), 0)

    def upper(a,b):
        # p and q are increasing. This bound is valid throughout [a,b].
        return (b-q(a))**2 if mean else b*b - q(a)**2

    best, at = F(0), F(0)
    work = [(-F(1),F(0),F(1))]
    while -work[0][0] - best > tol:
        _, a, b = heapq.heappop(work)
        mid = (a+b)/2
        value = attained(mid)
        if value > best:
            best, at = value, mid
        heapq.heappush(work, (-upper(a,mid),a,mid))
        heapq.heappush(work, (-upper(mid,b),mid,b))
    hi = -work[0][0]
    assert best <= hi and hi-best <= tol
    print("conditional" if mean else "realized", "witness y=0 baseline", at,
          "halved odds", q(at), "interval", best, hi, "leaves", len(work))
    return best, hi


def main():
    for i in range(101):
        p = F(i,100)
        for k in (F(1,2),F(2,3),F(1),F(3,2),F(2)):
            q = update(p,k)
            assert q == 1-update(1-p,1/k)
            assert (1-q)*gain(p,q,0) + q*gain(p,q,1) == (q-p)**2
            for y in (0,1):
                assert gain(p,q,y) == gain(1-p,1-q,1-y)
                assert gain(p,q,y) <= gain(p,update(p,2 if y else F(1,2)),y)
                if p in (0,1) or k == 1:
                    assert gain(p,q,y) == 0
    assert gain(F(74,100),update(F(74,100),F(1,2)),1) < 0
    assert gain(F(74,100),update(F(74,100),F(1,2)),0) > F(20267,100000)
    print("endpoints, both outcomes, reversal and conditional identity verified")
    real, mean = enclose(False), enclose(True)
    rows = (Path(__file__).with_name("bound.txt")).read_text().splitlines()
    checks = 0
    for line in rows:
        fields = line.split()
        if fields[0] not in ("nominal","field","plus_one","minus_one"):
            continue
        n, actual, m, both, nr, ne = map(int,fields[2:8])
        target = F(n,200)
        for (lo,hi), count in ((real,nr),(mean,ne)):
            assert (count-1)*hi < target <= count*lo
        for (lo,hi), count, col in ((real,actual,8),(real,m,9),(mean,m,11),(real,both,13)):
            assert count*lo/n <= F(fields[col]) <= count*hi/n + F(1,10**9)
            if col != 8:
                assert count*hi < target if fields[col+1] == "short" else count*lo >= target
        checks += 1
    assert checks == 16
    print("verified all 16 rows, adjacent integer gates and two-wearer challenges")


if __name__ == "__main__":
    main()
