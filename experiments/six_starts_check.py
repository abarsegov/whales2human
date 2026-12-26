"""Exact conflict-graph checks, independent of chronological ordering."""

from functools import lru_cache


def verify(records):
    """Return the largest disjoint collection and largest balanced sign count."""
    n = len(records)
    adjacency = [0] * n
    for i, (_, ids) in enumerate(records):
        for j in range(i):
            if ids & records[j][1]:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i

    def pareto(points):
        # For both objectives a point dominated in both counts is never useful.
        best_negative = -1
        kept = []
        for positive, negative in sorted(set(points), reverse=True):
            if negative > best_negative:
                kept.append((positive, negative))
                best_negative = negative
        return tuple(kept)

    @lru_cache(None)
    def solve(mask):
        if not mask:
            return ((0, 0),)

        # Components can be solved separately and their count pairs combined.
        component = mask & -mask
        fringe = component
        while fringe:
            bit = fringe & -fringe
            fringe ^= bit
            i = bit.bit_length() - 1
            new = adjacency[i] & mask & ~component
            component |= new
            fringe |= new
        if component != mask:
            return pareto((a + c, b + d)
                          for a, b in solve(component)
                          for c, d in solve(mask ^ component))

        vertices = [i for i in range(n) if mask & (1 << i)]
        i = max(vertices, key=lambda v: (adjacency[v] & mask).bit_count())
        bit = 1 << i
        positive = int(records[i][0] == 1)
        negative = int(records[i][0] == -1)
        without = solve(mask ^ bit)
        with_i = ((a + positive, b + negative)
                  for a, b in solve(mask & ~bit & ~adjacency[i]))
        return pareto((*without, *with_i))

    frontier = solve((1 << n) - 1)
    return max(a + b for a, b in frontier), max(min(a, b) for a, b in frontier)



def max_summary(records, hits):
    """Count optimal subsets by deleting a vertex or its closed neighborhood."""
    adj = [sum(1 << j for j,(_,other) in enumerate(records) if not ids.isdisjoint(other))
           for _,ids in records]

    @lru_cache(None)
    def visit(mask):
        if not mask:
            return (0,1,0,0,0,0)
        i = mask.bit_length()-1
        skip = visit(mask ^ (1 << i))
        n,w,a,b,c,d = visit(mask & ~adj[i])
        slow = int(records[i][0]==1)
        use = (n+1,w,a+slow,b+slow,c+hits[i],d+hits[i])
        if skip[0]!=use[0]:
            return max(skip,use)
        return (use[0],skip[1]+use[1],min(skip[2],use[2]),max(skip[3],use[3]),
                min(skip[4],use[4]),max(skip[5],use[5]))

    return visit((1 << len(records))-1)


if __name__ == "__main__":
    from random import Random

    def brute(records):
        best_size = best_balance = 0
        for mask in range(1 << len(records)):
            used = set()
            counts = [0, 0]
            for i, (sign, ids) in enumerate(records):
                if mask & (1 << i):
                    if used & ids:
                        break
                    used.update(ids)
                    counts[sign == -1] += 1
            else:
                best_size = max(best_size, sum(counts))
                best_balance = max(best_balance, min(counts))
        return best_size, best_balance

    assert verify([]) == (0, 0)
    # Maximum-size independent sets can be less balanced than smaller sets.
    example = [(1, frozenset([i])) for i in range(6)] + [
        (-1, frozenset([0, 1])), (-1, frozenset([2, 3]))]
    assert verify(example) == brute(example) == (6, 2)
    rng = Random(2847)
    for _ in range(250):
        records = [(rng.choice((-1, 1)), frozenset(rng.sample(range(12), rng.randint(1, 4))))
                   for _ in range(rng.randint(0, 11))]
        assert verify(records) == brute(records)
    print("Synthetic tests passed")
