"""Small independent exact fractional-optimization oracle (stdlib only)."""

from fractions import Fraction
from itertools import product


def _check(groups, total):
    if not isinstance(total, int) or isinstance(total, bool) or total < 0:
        raise ValueError("total must be a nonnegative integer")
    out = []
    for group in groups:
        if not group:
            raise ValueError("groups must be nonempty")
        seen = set()
        entries = []
        for item in group:
            if not isinstance(item, (tuple, list)) or len(item) != 2:
                raise ValueError("entry must be (k, xs)")
            k, xs = item
            if not isinstance(k, int) or isinstance(k, bool) or k <= 0 or k in seen:
                raise ValueError("each k must be a positive unique integer per group")
            if not isinstance(xs, tuple) or not xs:
                raise ValueError("xs must be a nonempty tuple")
            vals = tuple(v if isinstance(v, Fraction) else Fraction(v) for v in xs)
            if len(vals) > k or any(v < -1 or v > 1 for v in vals):
                raise ValueError("xs must have length <= k and values in [-1, 1]")
            seen.add(k)
            entries.append((k, vals))
        out.append(tuple(entries))
    return tuple(out)


def _extreme(groups, total, maximize):
    # Dinkelbach: DP state is only the accumulated k sum, not (k, length).
    ratio = Fraction(0)
    seen = set()
    for _ in range(1 + sum(len(g) for g in groups) * 2):
        if ratio in seen:
            raise RuntimeError("fractional iteration did not converge")
        seen.add(ratio)
        dp = {0: (Fraction(0), 0, 0)}  # transformed score, sum(xs), len(xs)
        for group in groups:
            nxt = {}
            for used, state in dp.items():
                for k, xs in group:
                    new_k = used + k
                    if new_k > total:
                        continue
                    sm, ln = sum(xs, Fraction(0)), len(xs)
                    candidate = (state[0] + sm - ratio * ln, state[1] + sm, state[2] + ln)
                    old = nxt.get(new_k)
                    better = old is None or (candidate[0] > old[0] if maximize else candidate[0] < old[0])
                    if old is not None and candidate[0] == old[0]:
                        better = candidate[1] > old[1] if maximize else candidate[1] < old[1]
                    if better:
                        nxt[new_k] = candidate
            dp = nxt
        state = dp.get(total)
        if state is None:
            raise ValueError("no feasible combination")
        score, sm, ln = state
        if score == 0:
            return sm / ln
        ratio = sm / ln
    raise RuntimeError("fractional iteration exceeded finite-state bound")


def bounds(groups, total):
    """Return (minimum mean, maximum mean) over exact-total feasible choices."""
    groups = _check(groups, total)
    return _extreme(groups, total, False), _extreme(groups, total, True)


def _brute(groups, total):
    values = []
    for choices in product(*groups):
        if sum(k for k, _ in choices) == total:
            xs = tuple(v for _, seq in choices for v in seq)
            values.append(sum(xs, Fraction(0)) / len(xs))
    if not values:
        raise ValueError("no feasible combination")
    return min(values), max(values)


def _self_test():
    cases = [
        ([[(1, (Fraction(1, 2),)), (2, (-1, 1))],
          [(1, (0,)), (2, (1, 1,))]], 3),
        ([[(1, (1,)), (3, (-1,))], [(2, (0,)), (4, (1,))]], 5),
        ([[(1, (1,))], [(1, (-1,))]], 2),
    ]
    for groups, total in cases:
        assert bounds(groups, total) == _brute(groups, total)
    try:
        bounds([[(1, (0,))], [(2, (1,))]], 1)
    except ValueError:
        pass
    else:
        raise AssertionError("infeasible case did not raise")
    print("fl74_audit: synthetic oracle checks passed")


if __name__ == "__main__":
    _self_test()
