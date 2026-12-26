"""Bounds for strict callers in a maximum-cardinality reply matching."""


def bounds(edges, strict):
    """Return (maximum total, minimum strict, maximum strict) for matchings."""
    def ordered_matching(first):
        reply_owner = {}

        def augment(caller, seen):
            for reply in edges[caller]:
                if reply in seen:
                    continue
                seen.add(reply)
                if reply not in reply_owner or augment(reply_owner[reply], seen):
                    reply_owner[reply] = caller
                    return True
            return False

        # Augmentation never unmatches a previously matched caller. Processing
        # one group first therefore extends its maximum matching to a maximum
        # matching of all callers while preserving that group's maximum count.
        for caller in sorted(edges, key=lambda c: (c not in first, c)):
            augment(caller, set())
        return len(reply_owner), sum(c in strict for c in reply_owner.values())

    total, maximum = ordered_matching(strict)
    other_total, minimum = ordered_matching(set(edges) - strict)
    assert total == other_total
    return total, minimum, maximum


def _self_test():
    from itertools import product

    callers = range(3)
    pairs = [(c, r) for c in callers for r in range(3)]
    for mask in range(1 << len(pairs)):
        edges = {c: set() for c in callers}
        for i, (c, r) in enumerate(pairs):
            if mask & (1 << i):
                edges[c].add(r)
        for group_mask in range(1 << len(callers)):
            strict = {c for c in callers if group_mask & (1 << c)}
            possibilities = []
            for choices in product(*[[-1, *edges[c]] for c in callers]):
                replies = [r for r in choices if r != -1]
                if len(replies) == len(set(replies)):
                    possibilities.append((len(replies), sum(choices[c] != -1 for c in strict)))
            total = max(n for n, _ in possibilities)
            counts = [n for size, n in possibilities if size == total]
            expected = total, min(counts), max(counts)
            assert bounds(edges, strict) == expected, (edges, strict, expected)
    assert bounds({}, set()) == (0, 0, 0)
    print('Synthetic exhaustive self-test passed (4096 graphs/groups).')


if __name__ == '__main__':
    _self_test()
