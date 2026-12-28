"""Exact sensitivity bounds for the drift/noise summary.

The input values are printed to three decimal places.  Each printed value is
therefore treated as an independent interval of +/- 0.0005, clipped at zero.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from fractions import Fraction
from itertools import product
from typing import Sequence


_HALF_THOUSANDTH = Fraction(1, 2000)


def _printed(value: object) -> Fraction:
    """Parse a non-negative decimal string exactly, then make its interval."""
    if not isinstance(value, str):
        raise ValueError("weight, modeled, and heard must be decimal strings")
    try:
        decimal = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid decimal: {value!r}") from exc
    if not decimal.is_finite() or decimal < 0:
        raise ValueError(f"value must be finite and non-negative: {value!r}")
    return Fraction(decimal)


def _interval(value: str) -> tuple[Fraction, Fraction]:
    center = _printed(value)
    return max(Fraction(0), center - _HALF_THOUSANDTH), center + _HALF_THOUSANDTH


def _ratio_bounds_from_lists(
    numerator: Sequence[tuple[Fraction, Fraction]],
    denominator: Sequence[tuple[Fraction, Fraction]],
) -> tuple[float, float]:
    nlo = sum((x[0] for x in numerator), Fraction(0))
    nhi = sum((x[1] for x in numerator), Fraction(0))
    dlo = sum((x[0] for x in denominator), Fraction(0))
    dhi = sum((x[1] for x in denominator), Fraction(0))
    if dhi == 0:
        raise ValueError("ratio is undefined: denominator is identically zero")
    # All quantities are nonnegative, so these are the exact extrema.  If the
    # denominator can be zero but is not identically zero, the upper endpoint
    # is unbounded and cannot be represented by the requested finite tuple.
    if dlo == 0 and nhi > 0:
        raise ValueError("ratio is undefined at a permitted zero denominator")
    return float(nlo / dhi), float(nhi / dlo)


def check(rows: list[tuple[object, object, object, object]]) -> tuple[tuple[float, float, float, float], ...]:
    """Return (near_lo, near_hi, size_lo, size_hi) for all leave-one-out cases.

    ``rows`` contains ``(flag01, weight, modeled, heard)``.  Flag 1 contributes
    to the near numerator; flag 0 contributes to the far denominator.  The
    size ratio is modeled-sum / heard-sum.  The first result uses all rows,
    followed by one result omitting each row in order.
    """
    parsed: list[tuple[int, tuple[Fraction, Fraction], tuple[Fraction, Fraction], tuple[Fraction, Fraction]]] = []
    for row in rows:
        if len(row) != 4:
            raise ValueError("each row must have four fields")
        flag, weight, modeled, heard = row
        if flag not in (0, 1, "0", "1"):
            raise ValueError("flag must be 0 or 1")
        parsed.append((int(flag), _interval(weight), _interval(modeled), _interval(heard)))
    if not parsed:
        raise ValueError("at least one row is required")

    cases = [parsed] + [parsed[:i] + parsed[i + 1 :] for i in range(len(parsed))]
    result: list[tuple[float, float, float, float]] = []
    for case in cases:
        near = [r[1] for r in case if r[0] == 1]
        far = [r[1] for r in case if r[0] == 0]
        near_lo_sum = sum((x[0] for x in near), Fraction(0))
        near_hi_sum = sum((x[1] for x in near), Fraction(0))
        far_lo_sum = sum((x[0] for x in far), Fraction(0))
        far_hi_sum = sum((x[1] for x in far), Fraction(0))
        if near_hi_sum + far_hi_sum == 0:
            raise ValueError("near share is undefined: all weights are zero")
        near_lo_denominator = near_lo_sum + far_hi_sum
        if near_lo_denominator == 0:
            raise ValueError("near share is undefined at a permitted zero denominator")
        near_lo = float(near_lo_sum / near_lo_denominator)
        near_hi_denominator = near_hi_sum + far_lo_sum
        if near_hi_denominator == 0:
            raise ValueError("near share is undefined at a permitted zero denominator")
        near_hi = float(near_hi_sum / near_hi_denominator)
        size_lo, size_hi = _ratio_bounds_from_lists([r[2] for r in case], [r[3] for r in case])
        result.append((near_lo, near_hi, size_lo, size_hi))
    return tuple(result)


def _tests() -> None:
    # Symmetric printed weights and independent modeled and heard terms.
    got = check([(1, "1.000", "1.000", "2.000"), (0, "1.000", "3.000", "4.000")])
    assert got[0][0:2] == (0.49975, 0.50025)
    assert abs(got[0][2] - 3.999 / 6.001) < 1e-15
    assert abs(got[0][3] - 4.001 / 5.999) < 1e-15
    assert len(got) == 3
    # Equality must not be treated as a strict success: near > .5 and size >= .5.
    eq = check([(1, "1.000", "0.500", "1.000"), (0, "1.000", "0.500", "1.000")])[0]
    assert eq[0] < 0.5 < eq[1]
    assert eq[2] < 0.5 < eq[3]
    assert not (eq[0] > 0.5 and eq[2] >= 0.5)
    # Independently enumerate all 512 endpoints of a three-row example.
    example = [(1, "0.000", "0.000", "0.001"),
               (1, "1.000", "0.001", "1.000"),
               (0, "2.000", "1.000", "0.800")]
    corners = [(max(0, x-1), x+1) for x in (0, 0, 2, 2000, 2, 2000, 4000, 2000, 1600)]
    for drop, bounds in enumerate(check(example), start=-1):
        values = []
        for corner in product(*corners):
            use = [i for i in range(3) if i != drop]
            near = sum(corner[3*i] for i in use if i != 2)
            values.append((near / sum(corner[3*i] for i in use),
                           sum(corner[3*i+1] for i in use) / sum(corner[3*i+2] for i in use)))
        a, b = zip(*values)
        assert bounds == (min(a), max(a), min(b), max(b))
    try:
        check([(1, "0.000", "0.000", "0.000")])
    except ValueError:
        pass
    else:
        raise AssertionError("zero denominator must be rejected")


if __name__ == "__main__":
    _tests()
    print("dne_verify: endpoint, equality, and exhaustive synthetic checks passed")
