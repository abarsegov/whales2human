"""Exact finite-population reference calculations for two noisy proxies."""

from fractions import Fraction as F


def check(s, h, g, e):
    """Return (received, quiet, blocked, single, bridge, brier) exactly.

    Raise ValueError when an input is invalid or a required conditional
    distribution or the two-proxy bridge is unidentified.
    """
    if s not in (-1, 0, 1) or h not in (60, 120):
        raise ValueError("s must be -1, 0, or 1 and h must be 60 or 120")
    if not isinstance(g, F) or not isinstance(e, F) or not (0 <= g <= 1 and 0 <= e <= 1):
        raise ValueError("g and e must be Fractions between 0 and 1")

    c = (F(1, 64), F(1, 4))

    def activity(k):
        return min(F(1), F(2, 7) + F(k, 420)) / 8

    # First aggregate D into the outcome indicator, before adding proxy noise.
    latent = {(l, a, y): F(0) for l in (0, 1) for a in (0, 1) for y in (0, 1)}
    for k in range(1, 1201):
        ak = activity(k)
        b = ak * (activity(61) / ak) ** s if k <= 60 else ak
        p1 = (b - c[0]) / (c[1] - c[0])
        for l, pl in ((0, 1 - p1), (1, p1)):
            pa = c[l] * ak / b
            for a, p_a in ((0, 1 - pa), (1, pa)):
                latent[l, a, int(k <= h)] += pl * p_a / 1200

    cells = {(a, x, z, y): F(0) for a in (0, 1) for x in (0, 1)
             for z in (0, 1) for y in (0, 1)}
    for (l, a, y), mass in latent.items():
        for common_flip, pg in ((0, 1 - g), (1, g)):
            k = l ^ common_flip
            for x in (0, 1):
                px = 1 - e if x == k else e
                for z in (0, 1):
                    pz = 1 - e if z == k else e
                    cells[a, x, z, y] += mass * pg * px * pz

    def total(a=None, x=None, z=None, y=None):
        return sum((v for (aa, xx, zz, yy), v in cells.items()
                    if (a is None or a == aa) and (x is None or x == xx)
                    and (z is None or z == zz) and (y is None or y == yy)), F(0))

    def ratio(num, den):
        if den == 0:
            raise ValueError("required conditional distribution has zero probability")
        return num / den

    p_a = [total(a=a) for a in (0, 1)]
    received = ratio(total(a=1, y=1), p_a[1])
    quiet = ratio(total(a=0, y=1), p_a[0])
    blocked = F(0)
    for l in (0, 1):
        emitter_l = sum((latent[l, 1, y] for y in (0, 1)), F(0))
        quiet_l = sum((latent[l, 0, y] for y in (0, 1)), F(0))
        blocked += ratio(emitter_l, p_a[1]) * ratio(latent[l, 0, 1], quiet_l)

    single = sum((ratio(total(a=1, x=x), p_a[1]) *
                  ratio(total(a=0, x=x, y=1), total(a=0, x=x))
                  for x in (0, 1)), F(0))

    # Multiplying each bridge equation by P(A=0,Z=z) avoids extra divisions.
    m00, m01 = total(a=0, x=0, z=0), total(a=0, x=1, z=0)
    m10, m11 = total(a=0, x=0, z=1), total(a=0, x=1, z=1)
    r0, r1 = total(a=0, z=0, y=1), total(a=0, z=1, y=1)
    det = m00 * m11 - m01 * m10
    if det == 0:
        raise ValueError("two-proxy bridge is not uniquely identified")
    b0, b1 = (r0 * m11 - m01 * r1) / det, (m00 * r1 - r0 * m10) / det
    bridge = (b0 * total(a=1, x=0) + b1 * total(a=1, x=1)) / p_a[1]

    # The MSE reduction is the weighted squared difference of conditional means.
    brier = F(0)
    for x in (0, 1):
        for z in (0, 1):
            mass = total(x=x, z=z)
            if not mass:
                continue
            base = total(x=x, z=z, y=1) / mass
            for a in (0, 1):
                subgroup = total(a=a, x=x, z=z)
                if subgroup:
                    improved = total(a=a, x=x, z=z, y=1) / subgroup
                    brier += subgroup * (improved - base) ** 2
    return received, quiet, blocked, single, bridge, brier
