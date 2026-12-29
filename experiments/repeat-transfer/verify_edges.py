"""Codex verification helper for boundary-aware binary transition counts."""
from itertools import combinations, product


def _compositions(total, parts):
    if parts == 0:
        if total == 0:
            yield ()
        return
    if total < parts:
        return
    for cuts in combinations(range(1, total), parts - 1):
        points = (0,) + cuts + (total,)
        yield tuple(points[i + 1] - points[i] for i in range(parts))


def _counts(bits, left, right):
    seq = (left,) + tuple(bits) + (right,)
    counts = [0, 0, 0, 0]
    for a, b in zip(seq, seq[1:]):
        counts[2 * a + b] += 1
    return tuple(counts)


def alternatives(bits, left, right, limit=200000):
    bits = tuple(bits)
    if not bits or any(type(x) is not int or x not in (0, 1) for x in bits):
        raise ValueError('bits must be a nonempty binary integer sequence')
    if any(type(x) is not int or x not in (0, 1) for x in (left, right)):
        raise ValueError('flanks must be binary integers')
    if type(limit) is not int or limit < 0:
        raise ValueError('limit must be a nonnegative integer')
    target = _counts(bits, left, right)
    totals = (len(bits) - sum(bits), sum(bits))
    result = set()
    # Each full sequence has fixed flank symbols; enumerate its alternating
    # runs and allocate interior symbol totals among those runs.
    for runs in range(1, len(bits) + 3):
        if (left ^ ((runs - 1) & 1)) != right:
            continue
        symbols = tuple(left ^ (i & 1) for i in range(runs))
        cross = [0, 0, 0, 0]
        for a, b in zip(symbols, symbols[1:]):
            cross[2 * a + b] += 1
        if cross[1] != target[1] or cross[2] != target[2]:
            continue
        # Full symbol totals include both flank positions, even in one run.
        full_totals = (totals[0] + (left == 0) + (right == 0),
                       totals[1] + (left == 1) + (right == 1))
        indices = [[i for i, symbol in enumerate(symbols) if symbol == b] for b in (0, 1)]
        for zeros in _compositions(full_totals[0], len(indices[0])):
            for ones in _compositions(full_totals[1], len(indices[1])):
                lengths = [0] * runs
                for i, value in zip(indices[0], zeros):
                    lengths[i] = value
                for i, value in zip(indices[1], ones):
                    lengths[i] = value
                if runs == 1 and lengths[0] < 2:
                    continue
                full = tuple(b for b, length in zip(symbols, lengths) for _ in range(length))
                candidate = full[1:-1]
                if _counts(candidate, left, right) == target:
                    result.add(candidate)
                    if len(result) > limit:
                        raise ValueError('alternative limit exceeded')
    return result


def _self_test():
    for n in range(1, 9):
        candidates = tuple(product((0, 1), repeat=n))
        for left, right in product((0, 1), repeat=2):
            groups = {}
            for bits in candidates:
                groups.setdefault((sum(bits), _counts(bits, left, right)), set()).add(bits)
            for bits in candidates:
                assert alternatives(bits, left, right) == groups[(sum(bits), _counts(bits, left, right))]
    try:
        alternatives((0, 1, 0, 1), 0, 0, limit=0)
    except ValueError:
        pass
    else:
        raise AssertionError('limit guard failed')
    print('verify_edges_fl58: exhaustive tests passed')


if __name__ == '__main__':
    _self_test()
