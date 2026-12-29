"""Independent exhaustive partition oracle for small solver instances."""
import itertools
import math
import random


def partitions(nodes):
    if not nodes:
        yield ()
        return
    first, *rest = nodes
    for tail in partitions(rest):
        yield (frozenset((first,)),) + tail
        for i in range(len(tail)):
            yield tail[:i] + (tail[i] | {first},) + tail[i + 1:]


def score(nodes, edges, options, classes):
    classes = list(map(frozenset, classes))
    flat = [x for group in classes for x in group]
    assert all(classes) and len(flat) == len(nodes) and set(flat) == set(nodes), 'invalid coverage'
    assert all(not ({a, b} <= group) for group in classes for a, b in edges), 'forbidden pair'
    where = {x: group for group in classes for x in group}
    total = 0.0
    for target, choices in options.items():
        candidates = set().union(*choices)
        selected = frozenset(candidates & where[target])
        assert selected in choices, 'missing selected independent subset'
        total += choices[selected]
    return total


def oracle(nodes, edges, options):
    best = None
    for classes in partitions(nodes):
        if any({a, b} <= group for group in classes for a, b in edges):
            continue
        value = score(nodes, edges, options, classes)
        if best is None or value > best[0]:
            best = (value, classes)
    return best


def choices(candidates, edges, value):
    result = {}
    for bits in itertools.product((0, 1), repeat=len(candidates)):
        subset = frozenset(x for x, bit in zip(candidates, bits) if bit)
        if all(not ({a, b} <= subset) for a, b in edges):
            result[subset] = float(value(subset))
    return result


def check(solve):
    count = 0
    def run(nodes, edges, options):
        nonlocal count
        expected, _ = oracle(nodes, edges, options)
        value, classes = solve(nodes, set(edges), options)
        actual = score(nodes, edges, options, classes)
        assert math.isclose(value, actual, rel_tol=1e-9, abs_tol=1e-9), (value, actual, nodes, edges, options)
        assert math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9), (actual, expected, nodes, edges, options)
        count += 1

    # Transitivity: target 1 is also a candidate for target 2.
    nodes = (0, 1, 2)
    edges = {(0, 2)}
    run(nodes, edges, {1: choices((0,), edges, lambda s: 5 if s else 0),
                       2: choices((0, 1), edges, lambda s: 7 if 1 in s else 0)})
    # Conflicting targets cannot both reuse the same history.
    edges = {(1, 2)}
    run(nodes, edges, {1: choices((0,), edges, lambda s: 4 if s else 0),
                       2: choices((0,), edges, lambda s: 6 if s else 0)})
    # Compatible targets may both reuse the same history.
    edges = set()
    run(nodes, edges, {1: choices((0,), edges, lambda s: 4 if s else 0),
                       2: choices((0,), edges, lambda s: 6 if s else 0)})
    rng = random.Random(60421)
    # Exhaust all graphs on four vertices, with varied non-additive losses.
    nodes = tuple(range(4))
    pairs = list(itertools.combinations(nodes, 2))
    for mask in range(1 << len(pairs)):
        edges = {p for i, p in enumerate(pairs) if mask & (1 << i)}
        options = {b: choices(tuple(range(b)), edges, lambda s: rng.randint(-9, 9)) for b in nodes}
        run(nodes, edges, options)
    # Additional deterministic graphs and target/candidate subsets, including ties.
    for _ in range(100):
        n = rng.randrange(1, 7)
        nodes = tuple(range(n))
        edges = {p for p in itertools.combinations(nodes, 2) if rng.random() < .35}
        options = {}
        for b in nodes:
            if rng.random() < .8:
                candidates = tuple(a for a in range(b) if rng.random() < .7)
                options[b] = choices(candidates, edges, lambda s: rng.randint(-4, 4) / 2)
        run(nodes, edges, options)
    return count


if __name__ == '__main__':
    print('oracle self-check:', check(oracle), 'cases passed')
