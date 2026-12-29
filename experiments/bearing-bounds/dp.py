"""Independent subset-DP oracle for maximal bipartite multigraph matchings."""
from collections import defaultdict
from fractions import Fraction


def _merge(dst, state, count, low, high):
    if state in dst:
        n, lo, hi = dst[state]
        dst[state] = (n + count, min(lo, low), max(hi, high))
    else:
        dst[state] = (count, low, high)


def verify(edges, costs, picked):
    edges = list(edges)
    picked = list(picked)
    # Tagged vertices keep the two key spaces separate.
    adjacency = defaultdict(set)
    for rank, u, v in edges:
        adjacency[(0, u)].add((1, v))
        adjacency[(1, v)].add((0, u))
    components = []
    unseen = set(adjacency)
    while unseen:
        stack = [unseen.pop()]
        vertices = set(stack)
        while stack:
            for vertex in adjacency[stack.pop()]:
                if vertex in unseen:
                    unseen.remove(vertex)
                    vertices.add(vertex)
                    stack.append(vertex)
        components.append([e for e in edges if (0, e[1]) in vertices])

    picked_ranks = {e[0] for e in picked}
    if len(picked_ranks) != len(picked) or any(e not in edges for e in picked):
        raise ValueError('picked must contain distinct edges from edges')
    if len({e[1] for e in picked}) != len(picked) or len({e[2] for e in picked}) != len(picked):
        raise ValueError('picked must be a matching')
    if len({e[0] for e in edges}) != len(edges):
        raise ValueError('edge ranks must be unique')
    if any(not isinstance(costs[e[0]], Fraction) for e in edges):
        raise TypeError('all costs must be Fraction')

    def component_dp(component, mode):
        left = list(dict.fromkeys(e[1] for e in component))
        right = list(dict.fromkeys(e[2] for e in component))
        vbit = {v: 1 << i for i, v in enumerate(right)}
        chosen = [e for e in picked if e in component]
        target_left = {e[1] for e in chosen}
        target_right = {e[2] for e in chosen}
        line_l = {e[0][2] for e in chosen}
        line_r = {e[0][3] for e in chosen}
        lb = {x: 1 << i for i, x in enumerate(line_l)}
        rb = {x: 1 << i for i, x in enumerate(line_r)}
        target_v = sum(vbit[v] for v in target_right)
        all_l, all_r = (1 << len(lb)) - 1, (1 << len(rb)) - 1
        by_left = defaultdict(list)
        for e in component:
            by_left[e[1]].append(e)
        # State: used right vertices, neighbors of unmatched left vertices,
        # selected source-line masks, cardinality. Values count/min/max sums.
        states = {(0, 0, 0, 0, 0): (1, Fraction(0), Fraction(0))}
        for u in left:
            nxt = {}
            neighbors = 0
            for _, _, v in by_left[u]:
                neighbors |= vbit[v]
            for (used, required, lm, rm, size), (n, lo, hi) in states.items():
                if mode != 'keys' or u not in target_left:
                    _merge(nxt, (used, required | neighbors, lm, rm, size), n, lo, hi)
                if mode == 'keys' and u not in target_left:
                    continue
                for rank, _, v in by_left[u]:
                    bit = vbit[v]
                    if used & bit or (mode == 'keys' and v not in target_right):
                        continue
                    if mode == 'rows':
                        if rank[2] not in lb or rank[3] not in rb:
                            continue
                        new_lm, new_rm = lm | lb[rank[2]], rm | rb[rank[3]]
                    else:
                        new_lm, new_rm = 0, 0
                    cost = costs[rank]
                    _merge(nxt, (used | bit, required, new_lm, new_rm, size + 1), n, lo + cost, hi + cost)
            states = nxt
        result = {}
        for (used, required, lm, rm, size), value in states.items():
            if required & ~used:
                continue
            if mode == 'keys' and used != target_v:
                continue
            if mode == 'rows' and (lm != all_l or rm != all_r):
                continue
            _merge(result, size, *value)
        return result

    answer = {}
    for mode in ('all', 'size', 'keys', 'rows'):
        totals = {0: (1, Fraction(0), Fraction(0))}
        for component in components:
            local = component_dp(component, mode)
            updated = {}
            for a, (na, la, ha) in totals.items():
                for b, (nb, lb, hb) in local.items():
                    _merge(updated, a + b, na * nb, la + lb, ha + hb)
            totals = updated
        allowed = [(k, val) for k, val in totals.items() if k and (mode != 'size' or k == len(picked))]
        if not allowed:
            answer[mode] = (0, None, None)
        else:
            answer[mode] = (sum(x[1][0] for x in allowed),
                            min(x[1][1] / x[0] for x in allowed),
                            max(x[1][2] / x[0] for x in allowed))
    return answer
