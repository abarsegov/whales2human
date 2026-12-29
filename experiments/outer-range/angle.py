"""RNG29-04. Post hoc checks of the two remaining nominal disagreements."""
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bounds import LIMIT, MARGIN, attainable
from cohort import EPS, validated
from verify import direct
from cross import limits


def turn(c, point, angle, away):
    r,b,z = point
    offset = (b - c[1] + 180) % 360 - 180
    magnitude = min(angle, 180-abs(offset) if away else abs(offset))
    delta = math.copysign(magnitude,offset)*(1 if away else -1)
    assert abs(delta) <= angle <= 1
    return (r,b+delta,z), delta


def optimize(case, which, f, angle):
    changes, adjustments = [], []
    for i,path in enumerate(case.paths):
        rays, shifts = zip(*(turn(case.center, p, angle if i==which else 0, j==0)
                             for j,p in enumerate(path)))
        val, factors = attainable(case.center,rays,f)[1]
        cart = direct(case.center,rays,factors)
        assert abs(val-cart)<1e-7
        assert abs(limits(case.center,rays,f)[1]-cart)<1e-7
        for original, ray, k, delta in zip(path,rays,factors,shifts):
            assert 1-f <= k <= 1+f
            assert ray[0] == original[0] and ray[2] == original[2]
            assert abs(ray[1]-original[1]-delta) < 1e-10 and abs(delta)<=angle
            if i != which:
                assert delta == 0
        assert (1 if i==0 else -1)*(rays[1][2]-rays[0][2]) == case.inward[i] > 0
        changes.append(cart)
        adjustments.append((shifts,factors))
    return min(changes), changes, adjustments


def solve(case, which, f):
    label = "angle only" if f == 0 else "angle and range"
    print("late",case.ordinal, "UV"[which], label)
    def score(degrees):
        return optimize(case,which,f,degrees)[0]
    assert score(0)<-MARGIN
    if score(1) <= MARGIN:
        print("  no certified witness at 1 degree", f"{score(1):+.6f}")
        return
    a,b = 0,100000
    while b-a > 1:
        k = (a+b)//2
        if score(k/100000)>EPS:
            b = k
        else:
            a = k
    while a and score(a/100000)>=-MARGIN:
        a -= 1
    while b<100000 and score(b/100000)<=MARGIN:
        b += 1
    lo,hi = a/100000,b/100000
    minimum, moves, params = optimize(case,which,f,hi)
    assert b-a <= 100 and score(lo)<-MARGIN and minimum>MARGIN
    print(f"  angle cap bracket (deg) {lo:.5f} {hi:.5f}, lower best {score(lo):+.7f} m")
    print("  upper witness signed approach (m)",*(f"{x:+.7f}" for x in moves))
    for role,(turns,ks) in zip("UV",params):
        print(" ",role,"bearing changes (deg)",*(f"{x:+.5f}" for x in turns),
              "range changes (%)",*(f"{(k-1)*100:+.8f}" for k in ks))


def main(repo):
    cases = {c.ordinal:c for c in validated(repo) if c.period=="late"}
    for ordinal,which in ((12,1),(26,0)):
        for f in (0.,LIMIT):
            solve(cases[ordinal],which,f)


if __name__ == "__main__":
    main(sys.argv[1])
