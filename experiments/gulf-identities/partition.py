"""Maximize additive losses over identities with pairwise exclusions."""
from collections import deque
from math import fsum


def join(nodes, selected, edges, scope):
    # Every asserted equality is an undirected link carrying its decision ID.
    links = {n: [] for n in nodes}
    for b, subset in selected.items():
        for a in sorted(subset):
            links[b].append((a, (b, a)))
            links[a].append((b, (b, a)))
    labels, groups = {}, []
    for root in nodes:
        if root in labels:
            continue
        stack = [root]
        labels[root] = root
        group = set()
        while stack:
            node = stack.pop()
            group.add(node)
            for x, _ in links[node]:
                if x not in labels:
                    labels[x] = root
                    stack.append(x)
        groups.append(frozenset(group))

    def path(a, b):
        q = deque([(a, ())])
        seen = {a}
        while q:
            node, prefix = q.popleft()
            if node == b:
                return prefix
            for x, link in links[node]:
                if x not in seen:
                    seen.add(x)
                    q.append((x, prefix + (link,)))
        raise AssertionError("not connected")

    # A legal partition must reverse at least one decision on a conflict.
    for a, b in edges:
        if labels[a] == labels[b]:
            return None, path(a, b)
    for b, candidates in scope.items():
        for a in candidates:
            if a not in selected[b] and labels[a] == labels[b]:
                return None, path(a, b) + ((b, a),)
    return tuple(groups), ()


def search(nodes, edges, options, limit=200_000):
    """Return witnessed maximum, partition, upper bound and expanded count."""
    nodes, edges, targets = sorted(nodes), sorted(edges), sorted(options)
    scope = {b: sorted(set().union(*options[b])) for b in targets}
    # Bit j means the j-th assignment for this target is still possible.
    table, masks = {}, {}
    for i, b in enumerate(targets):
        tab = table[b] = sorted(options[b], key=options[b].get, reverse=False)
        raw = {a: bytearray((len(tab) + 7) // 8) for a in scope[b]}
        for j, subset in enumerate(tab):
            for a in subset:
                raw[a][j // 8] |= 1 << (j % 8)
        for a, bits in raw.items():
            masks[b, a] = i, int.from_bytes(bits, 'little')
    initial = tuple((1 << len(table[b])) - 1 for b in targets)
    single = frozenset()
    best = fsum(options[b][single] for b in targets)
    witness = tuple(frozenset([n]) for n in nodes)
    def value(d):
        return fsum(options[b][table[b][m.bit_length() - 1]]
                    for b, m in zip(targets, d))
    pending = [(value(initial), initial)]
    visited = 0
    while pending and visited < limit:
        upper, allowed = pending.pop()
        if upper <= best:
            continue
        visited += 1
        chosen = {b: table[b][m.bit_length() - 1] for b, m in zip(targets, allowed)}
        groups, conflict = join(nodes, chosen, edges, scope)
        if groups is not None:
            best, witness = upper, groups
            continue
        # Disjoint exhaustive split by the first changed literal on the path.
        # Forcing all literals unchanged would preserve the contradiction.
        children = []
        current = list(allowed)
        for b, a in conflict:
            i, yes = masks[b, a]
            here = current[i]
            same = here & (yes if a in chosen[b] else ~yes)
            flip = here ^ same
            if flip:
                current[i] = flip
                child = tuple(current)
                bound = value(child)
                if bound > best:
                    children.append((bound, child))
            current[i] = same
        pending.extend(sorted(children, key=lambda x: x[0]))
    return best, witness, max([best] + [u for u, _ in pending]), visited


def solve(nodes, edges, options):
    best, witness, upper, _ = search(nodes, edges, options)
    assert best == upper
    return best, witness


if __name__ == "__main__":
    from pathlib import Path
    from runpy import run_path
    oracle = run_path(str(Path(__file__).with_name("partition_oracle.py")))
    print(oracle["check"](solve), "partition problems matched exhaustive enumeration")
