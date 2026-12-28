"""Independent finite-subset check; inputs are synthetic or caller supplied."""

from itertools import product
from math import fsum, isfinite


def check(weights, heard):
    """Return (eligible subsets, min/max deletion candidates, guaranteed subsets).

    The last count uses only the specified conservative endpoint bound. A
    deletion with zero remaining heard mass cannot satisfy a defined size gate.
    """
    w, h = list(weights), list(heard)
    if not 1 <= len(w) <= 16 or len(w) != len(h):
        raise ValueError("supply equal-length vectors of 1 to 16 runs")
    try:
        if any(not isfinite(x) or x <= 0 for x in w):
            raise ValueError("weights must be finite and positive")
        if any(not isfinite(x) or x < 0 for x in h) or fsum(h) <= 0:
            raise ValueError("heard masses must be finite, nonnegative, and nonzero")
        wt, ht = fsum(w), fsum(h)
        w, h = [x / wt for x in w], [x / ht for x in h]
    except (TypeError, OverflowError) as exc:
        raise ValueError("vectors must contain finite numbers") from exc

    counts = []
    guaranteed = 0
    for bits in product((0, 1), repeat=len(w)):
        near = fsum(x for x, bit in zip(w, bits) if bit)
        if not 0.465 - 1e-12 <= near <= 0.475 + 1e-12:
            continue
        candidates = [j for j, bit in enumerate(bits)
                      if not bit and 1 - w[j] > 0
                      and near / (1 - w[j]) > 0.5 + 1e-10]
        counts.append(len(candidates))
        usable = [j for j in candidates if 1 - h[j] > 0]
        if usable and all(
            fsum(Y - 0.5 * (1 - h[j]) for j in usable) - Y > 1e-9
            for Y in (0.625, 0.635)
        ):
            guaranteed += 1
    return (len(counts), min(counts, default=None), max(counts, default=None), guaranteed)


def _self_test():
    assert check([47, 20, 17, 16], [1, 1, 1, 1]) == (1, 3, 3, 1)
    assert check([1, 1], [1, 1]) == (0, None, None, 0)
    assert check([47, 53], [1, 1]) == (1, 1, 1, 0)
    assert check([47, 20, 17, 16], [1, 0, 0, 0]) == (1, 3, 3, 0)
    # Compare the enumerator with a distinct integer-mask implementation.
    for n in range(1, 7):
        for weights in product((1, 2, 3), repeat=n):
            total = sum(weights)
            eligible = []
            for mask in range(1 << n):
                near = sum(weights[j] for j in range(n) if mask & (1 << j)) / total
                if .465 - 1e-12 <= near <= .475 + 1e-12:
                    eligible.append(sum(near / (1 - weights[j] / total) > .5 + 1e-10
                                        for j in range(n) if not mask & (1 << j)
                                        and weights[j] < total))
            result = check(weights, [1] * n)
            assert result[:3] == (len(eligible), min(eligible, default=None), max(eligible, default=None))
            assert result[3] == sum(k > 0 and all(
                k * (Y - .5 * (1 - 1 / n)) - Y > 1e-9
                for Y in (.625, .635)) for k in eligible)
    for bad in (([], []), ([1], [0]), ([0], [1]), ([1], [-1]), ([1], [1, 2])):
        try:
            check(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)
    print("cqa_verify: synthetic exhaustive checks passed")


if __name__ == "__main__":
    _self_test()
