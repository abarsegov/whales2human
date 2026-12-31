# A joint bound with equal aperture length at the two reception means

FL244–246 · @abarsegov with Codex · 31 December 2026 UTC.
This calculation uses the [parent notation and sphere observation](https://github.com/wargoblin/whales2human/blob/0e1381190e05ab3862350d701182d08a291b0b45/experiments/paired-surface-lags/proof.md)
with an additional restriction from its rigid-array example. Work in
metres and seconds. This proof addresses one emission, one direct
arrival and one specular image in the same homogeneous half-space.

## 1. Remove asynchrony with the correct sign allowance

Take sound speed $c\ge C=1400$, $\lambda=C/c$. At each packet use
the mean of the two true arrival times. At these means require
baseline vectors $b n_1,b n_2$, the same $0<b\le B=.05$,
$\|n_i\|=1$, $|(n_i)_z|\le J=.182$ and
$\|n_2-n_1\|\le d=.020$. Here $z$ points down.
A zero aperture at a mean forces zero physical lag by the speed
bound. Individual phone speed is at most $W=15$, midpoint speed
at most $V=10$. Receiver depth is at least $h_0=240$.
Only the last pair still needs a lag test. Its means are separated
by at most $T=5321/120000+.008$.

Write $\delta_i$ for signed physical phone-two minus phone-one delay.
Let $U_i$ be the simultaneous path-length difference divided by $b$.
Changing from actual arrivals to the two simultaneous positions
costs at most $W|\delta_i|$ in length by the triangle inequality.
In particular $|\delta_i|\le B/(C-W)$ and

$$
|C\delta_i/b-\lambda U_i|\le \tau\lambda|U_i|,
\qquad \tau=W/(C-W).
$$

Indeed the left side is at most $\lambda W|\delta_i|/b$, and
$|\delta_i|\le b|U_i|/(c-W)$. Thus the normalized physical contrast
is bounded by $\lambda$ times
$|U_2-U_1|+\tau(|U_1|+|U_2|)$.

Each $U_i$ is the integral over $t\in[-1/2,1/2]$ of the unit range
gradient dotted with $n_i$ at the mean-time chord point
$X_i+t b n_i$, where $X_i$ is the simultaneous midpoint. This is
a finite chord, with no plane-wave approximation. The triangle
inequality allows integrating a pointwise upper bound for the entire
expression. In particular, all sign choices below are pointwise.

## 2. Transfer the late image gradient to the early chord

At an early chord point of depth $h$, let $R,L$ be ranges to the
source and its image, $u,v$ their receiver-position gradients.
Put $P=CB/(C-W)$. Each actual early phone is at most $P$ from
this point, since $B+WB/[2(C-W)]\le P$. For the late phones the
corresponding bound is $P+VT$. Compare the two mean travel lengths
for one emission to obtain

$$
0\le g=\lambda(L-R)/h\le G=((C+V)T+2P)/h_0 .
$$

At equal chord parameters the displacement is at most
$VT+Bd/2$. Write $M=(VT+Bd/2)/h_0$. The image direction has
derivative norm equal to inverse image range. The full segment stays
at least $L-(VT+Bd/2)$ away from the image. Therefore replacing the
late image gradient by $v$ in the normalized contrast costs at most

$$
E(\ell)=(1+\tau) M/(\ell-M)
$$

for any lower bound $\ell\le L/h$ with $\ell>M$. This includes the
change in the motion allowance. The coarse choice is $\ell=1$.

## 3. Link the two gradients

At a regular point define $a=(L-R)/(2h)\in[0,1]$ and
$s=(u+v)/2$. The upper bound on $a$ follows by reflecting the
receiver instead of the source. For nonzero excess write
$w=(v-u)/(2a)$. Put $k=(L+R)/(2h)\ge1$.
If the source depth is $z$, then $L v-R u=2z e_z$ and
$4hz=L^2-R^2$. Substitution gives $s=k(e_z-w)$. Unit gradients
give $s\cdot w=0$ and $|s|^2=1-a^2|w|^2$. Consequently

$$
y=|w|^2=w_z,\qquad |2w-e_z|=1,\qquad
k=\sqrt{(1-a^2 y)/(1-y)},\qquad L/h=k+a .
$$

Use the square root only for $y<1$. At $y=1$, $w=e_z$ and only
the small projection case below is needed. Zero excess gives equal
gradients, also covered by the coarse bound. A singular direct
point on a nonzero chord is isolated and does not affect its integral.

## 4. Share the tilt limit between rotation and contrast

Let $n=(n_1+n_2)/2$, $D=n_2-n_1$. Equal spacing gives
$n\cdot D=0$ and $|n|^2=1-|D|^2/4$. Orient both simultaneous
directions together so that $p=n\cdot w\ge0$. This sign choice
is inside an absolute value at a fixed chord point. Set $q=n_z$.
The endpoint constraints imply $|q|+|D_z|/2\le J$. Expanding
$|n-(2w-e_z)|^2$ and retaining its vertical component yields

$$
p\le(1+q)/2-(q-2y+1)^2/4
\le (1+q)/2-(y-K)_+^2,\qquad K=(1+J)/2=.591 .
$$

Here the positive part is zero below K. Let $A_1=n_1\cdot u$ and
$A_2=n_2\cdot v$ after transferring the late gradient. Then

$$
\lambda(A_2-A_1)=gp+\lambda D\cdot s,\qquad
A_2+A_1=2 n\cdot s+aD\cdot w .
$$

If $g\le .27$ or $p\le .5$, bound the integrand by
$\max(.27K,G/2)+d+2\tau+E(1)$. If the static projections have
opposite signs, or either is zero, use
$(1+\tau)(GK+d)+E(1)$ because their absolute sum equals their
absolute difference. These easy cases are below 7.371 µs after
multiplying by $10^6 B/C$.

For $g>.27$ and $p>.5$ the stationary difference above is positive
since $.27\times .5>d$. Also $n\cdot s=k(q-p)<-.318$,
so the sum is negative. For same-sign projections this fixes the
absolute lag cost. An upper bound for the remaining normalized
integrand, before the transfer cost, is therefore

$$
gp+(D-2\tau n)\cdot\lambda s-\tau g D\cdot w/2 .
$$

This sign is important. Replacing the middle term by unconstrained
maxima on both projections discards the tilt information.

## 5. Two numerical covers

Consider a slice $l\le g\le b_0$. We can replace $gp$ by $b_0p$.
Set $r=b_0/[4(1+\tau)]$. Subtract $r e_z$ from $\lambda s$ in
the scalar product. For the added-back term use
$r(D_z-2\tau q)\le 2r[J-(1+\tau)q]$. This cancels the $b_0 q/2$
in the projection bound. By orthogonality the norm of $D-2\tau n$
is at most $N=\sqrt{(1-\tau^2)d^2+4\tau^2}$. Put

$$
U=\sqrt{1-(l/2)^2 y},\quad
\ell=\min(2,l/2+U/\sqrt{1-y}),\quad
H=\max\{r,\sqrt{U^2+r^2-2rU\sqrt{1-y}}\}.
$$

Use $\ell=2$ at $y=1$ by continuity. The lower range bound follows
from concavity of $k+a$ in $a\in[l/2,1]$, taking the smaller
endpoint. For H use $|\lambda s|^2=\lambda^2-(g/2)^2 y\le U^2$
and $s_z/|s|=\sqrt{1-y}$ for nonzero s. The shifted norm is convex
as a function of $|\lambda s|$, so it is enough to take the endpoints
0 and U. Neither step presumes $c=1400$.

The normalized bound on the slice is

$$
b_0/2+2Jr-b_0(y-K)_+^2 + NH+\tau b_0d/2+E(\ell).
$$

The independent [uniform check](uniform.py) uses slices
$[.27,.305]$ and $[.305,G]$. In each bin it uses the largest U for
the positive square term, the smallest U and $\sqrt{1-y}$ for the
subtraction, and the smallest U with the largest $\sqrt{1-y}$ in
the range denominator formula. Integer square roots give lower and
upper bounds on a $10^{-18}$ grid. The 65,536 bins cover both
closed slices, including the extreme-tilt limit.

The earlier [adaptive check](bound.py) uses the same derivation with
$r=g/[4(1+\tau)]$ varying within each rectangle. It bounds the
positive g terms by their upper endpoints and the penalty by the
lower endpoints. In the shifted norm, use the maximum possible U
as a fixed trial endpoint for the entire rectangle and the lower
endpoint of r in the negative term. The range bound is increasing
in y. Integer square roots round out on a $10^{-14}$ grid.
An inherited bound from a parent rectangle stays valid on its children.

Both upper bounds are strictly below the required physical difference.
The stronger one is an upper limit, with no claim that any source
achieves it. No probability or empirical calibration follows from
decreasing the arithmetic enclosure.
