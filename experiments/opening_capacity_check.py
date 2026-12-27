"""Independent exact capacity check using choices of endpoints per donor block.

For each block, enumerate endpoint sets of size min(outside capacity, relevant
endpoints); extending any feasible selection to this size cannot lose edges.
Deduplicate the resulting edge subsets before counting maximizers.
"""
from itertools import combinations, product


def verify(component, pool, used):
    """Return (maximum replaceable edges, number of maximizing edge subsets)."""
    endpoints = {endpoint for edge in component for endpoint in edge}
    blocks = {}
    for endpoint in endpoints:
        block = frozenset(pool[endpoint])
        if endpoint not in block:
            raise ValueError("endpoint missing from its block")
        blocks.setdefault(block, set()).add(endpoint)
    block_list = list(blocks)
    if any(a & b for i, a in enumerate(block_list) for b in block_list[i + 1:]):
        raise ValueError("donor blocks must be disjoint or identical")
    choices = []
    for block, relevant in blocks.items():
        capacity = len(block - used)
        choices.append(list(combinations(sorted(relevant), min(capacity, len(relevant)))))
    induced = set()
    for selections in product(*choices):
        selected = set().union(*map(set, selections))
        induced.add(frozenset(i for i, (a, b) in enumerate(component)
                              if a in selected and b in selected))
    best = max(map(len, induced))
    return best, sum(len(subset) == best for subset in induced)


def _checks():
    assert verify([], {}, set()) == (0, 1)
    assert verify([(0, 1)], {0: (0, 1), 1: (0, 1)}, {0, 1}) == (0, 1)
    pool = {i: (0, 1, 2, 3, 4) for i in (0, 1, 2)}
    assert verify([(0, 1), (0, 2), (1, 2)], pool, {0, 1, 2}) == (1, 3)
    pool = {i: (0, 1, 2, 3, 4, 5) for i in (0, 1, 2, 3)}
    assert verify([(0, 1), (0, 2), (0, 3)], pool, {0, 1, 2, 3}) == (1, 3)
    pool = {0: (0, 1, 4), 1: (0, 1, 4), 2: (2, 3, 5), 3: (2, 3, 5)}
    assert verify([(0, 2), (0, 3), (1, 2), (1, 3)], pool, {0, 1, 2, 3}) == (1, 4)
    print("synthetic checks passed")


if __name__ == "__main__":
    _checks()
