"""Outward interval check of one piecewise linear two-phone trajectory."""
from fractions import Fraction as Q
from math import isqrt

GRID = 10**24


def floor(x):
    return Q(x*GRID//1, GRID)


def root(x):
    return Q(isqrt(int(x*GRID**2)), GRID)


class I:
    def __init__(self, a, b=None):
        if isinstance(a, I):
            self.lo, self.hi = a.lo, a.hi
        else:
            self.lo, self.hi = Q(a), Q(a if b is None else b)
        assert self.lo <= self.hi

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __add__(self, rhs):
        rhs = I(rhs)
        return I(self.lo+rhs.lo, self.hi+rhs.hi)

    __radd__ = __add__

    def __sub__(self, rhs):
        return self+-I(rhs)

    def __rsub__(self, lhs):
        return -self+lhs

    def __mul__(self, rhs):
        rhs = I(rhs)
        z = [x*y for x in (self.lo, self.hi) for y in (rhs.lo, rhs.hi)]
        return I(floor(min(z)), -floor(-max(z)))

    __rmul__ = __mul__

    def __truediv__(self, rhs):
        rhs = I(rhs)
        assert rhs.lo > 0
        return self*I(1/rhs.hi, 1/rhs.lo)

    def sqrt(self):
        assert self.lo >= 0
        return I(root(self.lo), root(self.hi)+Q(1, GRID))

    def magnitude(self):
        return max(-self.lo, self.hi)

    def show(self, n=9):
        def fmt(x):
            a, b = divmod(abs(x), 10**n)
            return ("-" if x < 0 else "")+str(a)+"."+str(b).zfill(n)
        return "["+fmt(self.lo*10**n//1)+", "+fmt(-(-self.hi*10**n//1))+"]"


def add(a, b):
    return tuple(u+v for u, v in zip(a, b, strict=True))


def mul(k, a):
    return tuple(k*u for u in a)


def sub(a, b):
    return add(a, mul(-1, b))


def norm(a):
    return sum(u*u for u in a).sqrt()


def unit(a):
    return tuple(u/norm(a) for u in a)


C, S, V = 1400, I("14.999"), I("9.999")
X, Z = I("-292.1279429960956"), I("58.4199674462908")
FIRST = (I(0), I("240.01000002076887"))
LAST = add(FIRST, (I("-0.5226313419666662"), I("-2.0768880071324387e-08")))
B = [(I("0.04925695240656517"), I("-0.008231417837613013")),
     (I("0.04849516592096415"), I("-0.008879168833641314"))]
BIAS = I("-5.35")
INTERVALS = [I("24.183421", "24.353525"), I("11.536083", "11.645782")]


def packet(k):
    center = (FIRST, LAST)[k]
    src = (X, Z if k == 0 else -Z)
    speed = S if k == 0 else -S
    axis = unit(B[k])
    midvel = mul(V, axis if k == 0 else (axis[1], -axis[0]))
    mean = [add(center, mul(I(sign)/2, B[k])) for sign in (-1, 1)]
    r = [norm(sub(p, src)) for p in mean]
    delta = (r[1]-r[0])/(C-speed)
    tau = (r[0]+r[1])/(2*C)
    assert delta.lo > 0
    nodes = [(tau, mean)]
    for j, sign in enumerate((-1, 1)):
        dt = sign*delta/2
        vel = mul(speed, unit(sub(mean[j], src)))
        other = sub(mul(2, midvel), vel)
        velocities = [vel, other] if j == 0 else [other, vel]
        end = [add(p, mul(dt, u)) for p, u in zip(mean, velocities)]
        arrival = tau+dt
        assert arrival.lo > 0
        residual = norm(sub(end[j], src))-C*arrival
        assert residual.lo <= 0 <= residual.hi and residual.magnitude() < Q(1, 10**14)
        assert (r[j]+speed*dt).lo > 0
        nodes.append((arrival, end))
    obs = INTERVALS[k]
    shifted = delta*10**6+BIAS
    slack = min(shifted.lo-obs.lo, obs.hi-shifted.hi)+Q(5, 2)
    assert slack > 0
    print("packet", k+1, "physical us", (delta*10**6).show(),
          "with bias", shifted.show(), "slack us >", "%.6f" % float(floor(slack*10**6)//1/10**6))
    return sorted(nodes, key=lambda v:v[0].lo), delta, tau


def main():
    assert __debug__
    left, a, t = packet(0)
    right, b, u = packet(1)
    nodes = left+right
    clock = ((I(206869)+I(212190))/120000-t-u)/2
    for frame, time in zip((206869, 212190), (t, u)):
        err = clock+time-I(frame)/120000
        assert err.magnitude() < Q(4, 1000)
        print(frame, "signed time residual ms", (1000*err).show(10))
    print("contrast us", ((a-b)*10**6).show(), "common clock s", clock.show(12))
    turn = 1000*norm(sub(B[1], B[0]))
    assert turn.hi < 1
    print("mean-to-mean vector change mm", turn.show())
    lengths, tilt, speeds, mids, depths = [], [], [], [], []
    for _, pos in nodes:
        baseline = sub(pos[1], pos[0])
        length = norm(baseline)
        ratio = baseline[1]/length
        assert baseline[0].lo > 0 and length.hi < Q(1, 20)
        assert ratio.magnitude() < Q(182, 1000)
        # In this half-plane the tilt constraint is a convex wedge.
        lengths.append(length.hi)
        tilt.append(ratio.magnitude())
        for _, depth in pos:
            assert 240 < depth.lo <= depth.hi < 275
            depths.append(depth.lo)
    for (t1, p1), (t2, p2) in zip(nodes, nodes[1:]):
        gap = t2-t1
        assert gap.lo > 0
        d1, d2 = [sub(q, p) for p, q in zip(p1, p2)]
        speeds.extend([(norm(d)/gap).hi for d in (d1, d2)])
        mids.append((norm(add(d1, d2))/(2*gap)).hi)
    assert max(speeds) < 15 and max(mids) < 10
    def up(values):
        return "%.9f" % float(-(-max(values)*10**9//1)/10**9)
    print("max upper length m / tilt / phone / midpoint speeds",
          *map(up, (lengths, tilt, speeds, mids)))
    print("minimum depth m lower", "%.9f" % float((min(depths)*10**9//1)/10**9))
    print("all six knots and five segments pass")


if __name__ == "__main__":
    main()
