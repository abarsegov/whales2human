"""Independent scalar check for a within-block spacing control."""

from fractions import Fraction
from itertools import combinations, permutations


def audit(times, marks, cutoff=40):
    """Return eligible pair count, observed sum, and permutation expectation."""
    if not isinstance(times, list) or not isinstance(marks, list):
        raise ValueError("times and marks must be lists")
    if len(times) != len(marks) or len(times) < 2:
        raise ValueError("matching lists with at least two files are required")
    if any(type(t) is not int for t in times) or len(set(times)) != len(times):
        raise ValueError("times must be unique integers")
    if type(cutoff) is not int or cutoff <= 0:
        raise ValueError("cutoff must be a positive integer")
    if any(not isinstance(m, tuple) or not m or
           any(type(x) is not int for x in m) for m in marks):
        raise ValueError("each file must have a nonempty tuple of integer spacings")

    count = 0
    observed = Fraction(0)
    total = Fraction(0)
    for i, j in combinations(range(len(times)), 2):
        fraction = Fraction(sum(abs(a - b) < cutoff for a in marks[i] for b in marks[j]),
                            len(marks[i]) * len(marks[j]))
        total += fraction
        if 5000 <= abs(times[i] - times[j]) < 31000:
            count += 1
            observed += fraction
    return count, observed, count * total / (len(times) * (len(times) - 1) // 2)


def _self_test():
    times = [0, 4999, 5000, 31000]
    marks = [(0,), (40, 1), (0, 39, 80), (10, 50)]
    count, observed, expected = audit(times, marks)
    assert count == 3
    assert audit([0, 5000], [(0,), (40,)])[1] == 0
    sums = [audit(times, list(p))[1] for p in permutations(marks)]
    assert expected == sum(sums, Fraction()) / len(sums)
    assert observed in sums
    assert audit([0, 31000], [(1,), (1,)])[0] == 0
    for bad_times, bad_marks in [([0, 0], [(1,), (2,)]),
                                  ([0, 1], [(1,), ()]),
                                  ([0, 1], [(1,), (2.0,)])]:
        try:
            audit(bad_times, bad_marks)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    _self_test()
    print("rm_verify: exhaustive permutation audit passed")
