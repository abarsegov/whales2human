"""Independent solo-anchor verification helpers."""

from collections import defaultdict
from math import fsum


def _interval(call, cutoff):
    """Return the call interval clipped at cutoff.

    A one-point call is treated as open-ended; a two-or-more point call uses
    its first and last times.  ``None`` as the final time is also open-ended.
    """
    times = tuple(call.times)
    if not times:
        raise ValueError("call must have at least one time")
    start = times[0]
    end = times[-1]
    if len(times) == 1 or end is None:
        end = cutoff
    if end > cutoff:
        end = cutoff
    return start, end


def _positive_overlap(left, right):
    return min(left[1], right[1]) > max(left[0], right[0])


def histories(group, pair):
    """Find solo prior calls for the two roles in an overlapping pair.

    The cutoff is the earlier onset of ``pair``.  Only calls ending strictly
    before that cutoff are eligible.  Open/future ends are clipped at cutoff;
    a call is solo only when its clipped interval has no strict positive
    overlap with any other call in ``group``.
    """
    if len(pair) != 2:
        raise ValueError("pair must contain two calls")
    if any(not tuple(call.times) for call in pair):
        raise ValueError("pair calls must have at least one time")
    cutoff = min(tuple(pair[0].times)[0], tuple(pair[1].times)[0])
    calls = tuple(call for call in group if call.times[0] < cutoff)
    clipped = {id(call): _interval(call, cutoff) for call in calls}
    solo = []
    for call in calls:
        start, end = clipped[id(call)]
        if not end < cutoff:
            continue
        if any(other is not call and _positive_overlap(clipped[id(call)], clipped[id(other)])
               for other in calls):
            continue
        solo.append((end, call.line, call))
    solo.sort(key=lambda item: (item[0], item[1]))

    return tuple(tuple(line for _, line, call in solo
                       if (call.focal == target.focal and call.form[0] == target.form[0]))
                 for target in pair)


def means(rows):
    """Average loss vectors: targets within date, then dates equally."""
    by_date_target = defaultdict(list)
    for date, target, vector in rows:
        by_date_target[(date, target)].append(tuple(vector))
    if not by_date_target:
        return ()

    date_vectors = defaultdict(list)
    for (date, _target), vectors in by_date_target.items():
        width = len(vectors[0])
        if any(len(vector) != width for vector in vectors):
            raise ValueError("loss vectors must have equal length")
        target_mean = tuple(
            fsum(vector[index] for vector in vectors) / len(vectors)
            for index in range(width)
        )
        date_vectors[date].append(target_mean)

    date_means = []
    for target_means in date_vectors.values():
        width = len(target_means[0])
        date_means.append(tuple(
            fsum(vector[index] for vector in target_means) / len(target_means)
            for index in range(width)
        ))
    width = len(date_means[0])
    return tuple(
        fsum(vector[index] for vector in date_means) / len(date_means)
        for index in range(width)
    )


if __name__ == "__main__":
    from fractions import Fraction
    from types import SimpleNamespace

    def call(line, focal, whale, start, end):
        return SimpleNamespace(line=line, focal=focal, form=(whale,),
                               times=(Fraction(start), Fraction(end)))

    # Tied endpoints do not overlap; a positive-width overlap vetoes a solo.
    a = call(2, 0, "A", 0, 1)
    b = call(1, 0, "A", 1, 2)
    c = call(3, 1, "B", 2, 3)
    pair = call(9, 0, "A", 4, 5)
    pair_other = call(10, 1, "B", 4, 6)
    others = [call(7, 0, "B", -4, -3), call(8, 1, "A", -2, -1)]
    group = [a, b, c, pair, pair_other] + others
    assert histories(group, (pair, pair_other)) == ((2, 1), (3,))
    assert histories(group, (pair_other, pair)) == ((3,), (2, 1))
    assert histories(group + [call(5, 1, "B", 3, 4)], (pair, pair_other)) == ((2, 1), (3,))

    # Open call reaching the cutoff vetoes the earlier candidate.
    open_call = SimpleNamespace(line=4, focal=0, form=("A",), times=(Fraction(0), None))
    assert histories([a, open_call, pair], (pair, pair)) == ((), ())

    # Repeated targets and duplicate windows are averaged before dates.
    assert means([
        ("d1", "t1", (1, 3)), ("d1", "t1", (3, 5)),
        ("d1", "t2", (5, 7)), ("d2", "t1", (9, 11)),
    ]) == (6.25, 8.25)
    print("anc_verify: synthetic tests passed")
