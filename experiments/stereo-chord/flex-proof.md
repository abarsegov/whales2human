# Two routes to the same pair of lag measurements

31 December 2026 UTC · @abarsegov with Codex.
The [rigid derivation](proof.md) and [#5418](https://github.com/DenisSergeevitch/whales2human/pull/5418)
give the observations and geometry. This note supplies the flexible
example and an extra condition that rules it out. Units are metres
and seconds unless otherwise specified. Use positive depth.

## 1. Construct the arrivals

[trajectory.py](trajectory.py) supplies exact decimal coordinates.
Put the emission at time zero. Use its true source for the first
packet and its mirror across the surface for the second. For each
packet specify simultaneous phone positions $P_1,P_2$ at the still
unknown mean of their arrival times. Set $r_j=|P_j-S|$ with the
appropriate source $S$. The receiving phone moves with signed speed
$s$ along its own outward ray from $S$ through $P_j$, using +14.999
for the first packet and −14.999 for the second. Let

$$
t=(r_1+r_2)/(2c),\qquad \delta=(r_2-r_1)/(c-s),\qquad c=1400 .
$$

Both lags are positive. The phone one arrival at $t-\delta/2$ has
range $r_1-s\delta/2$, and phone two at $t+\delta/2$ has range
$r_2+s\delta/2$. These ranges are positive and exactly $c$ times
the respective arrival times. The sum and difference identities give
the equalities analytically. Interval residuals are a secondary check.

Let $(x,z)$ be the unit baseline from phone one to phone two at $t$.
Choose midpoint velocity $m=9.999(x,z)$ in the first packet and
$m=9.999(z,-x)$ in the second. During the first half of each packet
set phone one's velocity $v$ as above and phone two's to $2m-v$.
During the second half set phone two's velocity as above and supply
the complementary velocity to phone one. Join the last knot of
packet one to the first of packet two by a straight line for each
phone. Extend constantly before and after. There are six knots,
five nontrivial linear segments, and no discontinuities in position.
The velocity jumps are intentional.

The depth and length constraints follow by convexity on each
segment. All baseline horizontal components are positive. In that
half-plane limited absolute tilt is a convex wedge, so endpoint
checks suffice throughout. Phone and midpoint speeds are constant
on the open segments and give global Lipschitz speed bounds.
Subsonic motion makes $ct-|P_j(t)-S|$ strictly increasing on the
whole path, hence each computed arrival is unique on its route.
The image segment crosses the plane of reflection. The same common
time offset centers the two frame residuals and the same lag bias
of −5.35 µs satisfies both expanded intervals.

The verifier uses rational endpoints, rounding products and square
roots outward on a $10^{-24}$ grid. Its inputs are exact finite
decimals. The numerical search output merely suggested them.
[bisection.py](bisection.py) solves the two means and four moving
arrivals numerically without these sum and difference formulas.

## 2. A bound that permits unequal lengths

Reuse sections 1–3 of [the chord proof](proof.md) with $B=.05$,
$J=.182$, $d=.020$, $C=1400$, $\lambda=C/c$ and $W=15$. At
the two means use baseline vectors $B b_1,B b_2$, with
$|b_i|\le1$, $|(b_i)_z|\le J$ and $|D|=|b_2-b_1|\le d$.
This relaxes the tilt limit for short baselines. We never require
$D$ to be perpendicular to their mean. The shift of corresponding
chord points is at most $VT+Bd/2$ as before. Keep the same excess
bound $G$, image-gradient cost $E(\ell)$ and constants

$$
T=5321/120000+.008,\quad V=10,\quad
P=CB/(C-W),\quad h_0=240,\quad \tau=W/(C-W),
$$
$$
G=((C+V)T+2P)/h_0,\qquad M=(VT+Bd/2)/h_0,\qquad
E(\ell)=(1+\tau)M/(\ell-M).
$$

We bound the lag contrast in units of $B/C$. Start with the two
simultaneous range differences, each integrated over its own chord
and divided by $B$. The absolute contrast of their integrals and the
absolute motion penalties are bounded by the integrals of the pointwise
absolute quantities. Transfer the late gradient to the early point
at cost $E(\ell)$. At that point write $u,v$ for the direct and image
gradients, $s=(u+v)/2$, $g=\lambda(L-R)/h$, $v-u=2a w$,
$2a=g/\lambda$, $y=w_z=|w|^2$. Thus the remaining integrand is

$$
\lambda |b_2\cdot v-b_1\cdot u|
+\eta\lambda(|b_1\cdot u|+|b_2\cdot v|),
$$

with $\eta=\tau$ for the initial bound or a smaller motion coefficient
proved below. These are bounds on integrated errors before taking
pointwise absolute values. They do not posit a separate physical
lag for each chord point.

Flip both baseline vectors together in this expression if necessary
to make $p=b_1\cdot w\ge0$. Then $p\le K=(1+J)/2$ by the sphere
identity, and the signed difference equals $gp+\lambda D\cdot v$.
For $g\le .27$, $p\le .5$ or opposite signs of the two projections,
including zero, the [old easy-case bound](bound.py) still applies.
Zero excess gives $u=v$ except at possible singular points. A
nonzero chord has at most one singular point. A zero vector has zero
range difference and can be omitted, with $|D|\le d$ constraining
the remaining vector.

In the remaining region the difference is positive and
$b_1\cdot u=k((b_1)_z-p)-ap<0$ by the same sphere geometry.
At $y=1$ we already have $p\le J$. Both projections are negative,
so the integrand becomes

$$
b_1\cdot(gw-2\eta\lambda s)+(1-\eta)D\cdot\lambda v.
$$

Choose any nonnegative real $H$. Using $(b_1)_z=(b_2)_z-D_z$
gives the upper bound

$$
|gw-2\eta\lambda s-H e_z|+JH+
d |(1-\eta)\lambda v-H e_z|.
$$

Rotate the horizontal coordinate to write
$w=(-\sqrt{y(1-y)},0,y)$ and
$\lambda s=U(\sqrt y,0,\sqrt{1-y})$ with
$U^2=\lambda^2-g^2y/4$. Use $\lambda v=\lambda s+gw/2$.
For fixed $y$ the signed expression before applying $H$ is linear
in $(g,U)$ for each admissible vector pair. On a box
$g\in[l,r]$, $y\in[i,j]$, it suffices to bound its four corners
over $[l,r]\times[0,\sqrt{1-l^2 i/4}]$. This argument allows a
different value of $H$ at each corner. Floating point selects an
arbitrary nonnegative rational coefficient. All actual bounds are
evaluated outward with rational arithmetic. For the translation cost
use $\ell=\min(2,l/2+\sqrt{(1-l^2 i/4)/(1-i)})$ as in the rigid proof.

[flex.py](flex.py) bounds the horizontal and vertical components.
[The second implementation](squares.py) instead expands the squared
norms using $w\cdot s=0$. In particular the first squared norm is
$g^2y+4\eta^2 U^2+H^2-2Hgy+4H\eta U\sqrt{1-y}$. Both use the same
relaxation. The second implementation checks the smooth case only.

## 3. Why local smoothness changes the answer

Write $b(t)$ here for the **physical**, unnormalized baseline as
a function of time. Suppose its velocity is Lipschitz with constant
$A=10^4$ m/s² during each of the two individual reception intervals.
No acceleration condition between packets is used.

If $\lambda\le .6$, use $GK+.6(d+2\tau)+E(1)$ directly from
section 2. Otherwise, apply $g\le G$ at the early midpoint.
The early direct range satisfies

$$
R\ge h(1-a)\ge240(1-G/1.2)>175
$$

since $k\ge1$. The late image range at its own midpoint is at least
240. For either packet let $\delta$ be the signed physical lag,
$t$ its mean time, and $d_j$ the position at phone $j$'s arrival
minus its position at $t$. The speed bound gives
$|\delta|\le B/(C-W)$ and $|d_1|+|d_2|\le W|\delta|$. With $X$
denoting midpoint position, the exact difference is

$$
d_2-d_1=X(t+\delta/2)-X(t-\delta/2)
+\tfrac12[b(t+\delta/2)+b(t-\delta/2)-2b(t)] .
$$

The two linear baseline terms cancel. Integrate the Lipschitz bound
on velocity from the center on each side. The norm of the full
expression is at most $V|\delta|+A\delta^2/8$.

The straight displacement segments used to evaluate the two range
changes stay within $B/2+WB/(2(C-W))<.026$ of the simultaneous
midpoint. The derivative norm of the range gradient there and
throughout that ball is bounded by $1/174$. Use one common gradient
at the midpoint. The two remainder terms together cost at most
$W|\delta|\, .026/174$. Thus the error in the range difference
is bounded by $W_*|\delta|$, with

$$
V+\frac{AB}{8(C-W)}+\frac{.026W}{174}<W_*=10.05 .
$$

Consequently $|\delta|\le |\text{simultaneous range difference}|/(c-W_*)$
and $\eta=W_*/(C-W_*)$ is valid in section 2. No division by a
possibly zero lag is needed. We retain the original larger $\tau$
in the transfer cost and the easy cases. [smooth.py](smooth.py)
checks these constants and covers the remaining boxes. Its strict
upper limit is 7.515643093 µs, below the required 7.537639 µs.
This is a sufficient smoothness condition, with no optimality claim.
