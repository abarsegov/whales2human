"""Exact bounds for means formed by adding an arbitrary optional subset."""

from fractions import Fraction


def _fractions(values):
    """Return values as exact Fractions, accepting only ints and Fractions."""
    result = []
    for value in values:
        if not isinstance(value, (int, Fraction)):
            raise TypeError("scores must be integers or fractions.Fraction")
        result.append(Fraction(value))
    return tuple(result)


def exact_bounds(mandatory, optional):
    """Return the attainable mean interval for all allowed optional subsets.

    Every mandatory score is included, and any subset of ``optional`` may be
    included.  The combined set must be nonempty.  The result is
    ``(minimum_mean, maximum_mean)`` as exact ``Fraction`` instances.
    """
    required = _fractions(mandatory)
    candidates = _fractions(optional)
    if not required and not candidates:
        raise ValueError("mandatory and optional cannot both be empty")

    required_count = len(required)
    required_sum = sum(required, Fraction(0))
    ordered = sorted(candidates)

    def mean(extra):
        return (required_sum + sum(extra, Fraction(0))) / (required_count + len(extra))

    minimum = None
    maximum = None
    # For each cardinality, the smallest mean uses the sorted prefix and the
    # largest uses the sorted suffix; checking every cardinality is exact.
    for count in range(len(ordered) + 1):
        if required_count + count == 0:
            continue
        low = mean(ordered[:count])
        high = mean(ordered[len(ordered) - count :]) if count else mean(())
        minimum = low if minimum is None or low < minimum else minimum
        maximum = high if maximum is None or high > maximum else maximum
    return minimum, maximum


__all__ = ["exact_bounds"]
