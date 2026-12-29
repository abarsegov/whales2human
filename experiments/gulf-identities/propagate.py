"""Second solver: branch on complete earlier sets and propagate forced classes."""
from math import fsum
from pathlib import Path
import runpy


def certify(nodes, edges, options, start=None, limit=200_000):
    adjacent = {x: set() for x in nodes}
    for u, v in edges:
        adjacent[u].add(v)
        adjacent[v].add(u)
    targets = sorted(options)
    scope, tables, masks = {}, {}, {}
    for b in targets:
        tab = tables[b] = sorted(options[b], key=options[b].get)
        scope[b] = set().union(*tab)
        buf = {a: bytearray((len(tab)+7)//8) for a in scope[b]}
        for j, subset in enumerate(tab):
            for a in subset:
                buf[a][j//8] |= 1 << (j%8)
        masks[b] = {a: int.from_bytes(bits, "little") for a, bits in buf.items()}
        masks[b][b] = (1 << len(tab)) - 1

    def finish(groups):
        used = set().union(*(s for s, _ in groups))
        return tuple(frozenset(s) for s, _ in groups) + tuple(
            frozenset([a]) for a in nodes if a not in used)

    def extend(groups, b, subset):
        # A new equality can connect several existing forced classes.
        group = {b} | subset
        blocked = scope[b] - subset
        for x in group:
            blocked.update(adjacent[x])
        rest = []
        for other, exclusions in groups:
            if group.isdisjoint(other):
                rest.append((other, exclusions))
            else:
                group.update(other)
                blocked.update(exclusions)
        if not group.isdisjoint(blocked):
            return None
        return rest + [(group, blocked)]

    def reduce_domain(c, domain, group, blocked):
        # Either c touches none of this class or it touches all members
        # in its scope, and avoids every known exclusion.
        lookup = masks[c]
        touched, inside = 0, domain
        for a in group:
            if a in lookup:
                touched |= lookup[a]
                inside &= lookup[a]
        if touched & domain:
            for a in blocked:
                if a in lookup:
                    inside &= ~lookup[a]
            return (domain & ~touched) | inside
        return domain

    def loss(b, domain):
        return options[b][tables[b][domain.bit_length()-1]]

    def bound(fixed, domains):
        return fsum(fixed + [loss(b, d) for b, d in domains.items()])

    def evaluate(classes):
        where = {a: g for g in classes for a in g}
        assert set(where) == set(nodes) and len(nodes) == sum(map(len, classes))
        assert all(b not in where[a] for a,b in edges)
        return fsum(options[b][frozenset(scope[b] & where[b])] for b in targets)

    witness = finish([]) if start is None else start
    best = evaluate(witness)
    initial = {b: masks[b][b] for b in targets}
    active = [(bound([], initial), initial, [], [])]
    steps = 0
    while active and steps < limit:
        upper, domains, fixed, groups = active.pop()
        if upper <= best:
            continue
        steps += 1
        # Prefer the currently most expensive alternative to give up.
        def priority(b):
            d = domains[b]
            m = d ^ (1 << (d.bit_length()-1))
            return float("inf") if not m else loss(b,d)-loss(b,m)
        b = max(domains, key=priority)
        j = domains[b].bit_length()-1
        subset = tables[b][j]
        rest = domains[b] ^ (1 << j)
        if rest:
            others = domains.copy()
            others[b] = rest
            val = bound(fixed, others)
            if val > best:
                active.append((val, others, fixed, groups))
        merged = extend(groups, b, subset)
        if merged is None:
            continue
        rem = {c: reduce_domain(c, d, *merged[-1])
               for c,d in domains.items() if c != b}
        if not all(rem.values()):
            continue
        now = fixed + [options[b][subset]]
        ub = bound(now, rem)
        if ub <= best:
            continue
        if not rem:
            witness = finish(merged)
            best = evaluate(witness)
            assert abs(best-ub) < 1e-12
        else:
            active.append((ub, rem, now, merged))
    return best, witness, max([best] + [x[0] for x in active]), steps


def solve(nodes, edges, options):
    value, witness, upper, _ = certify(nodes, edges, options)
    assert value == upper
    return value, witness


if __name__ == "__main__":
    oracle = runpy.run_path(str(Path(__file__).with_name("partition_oracle.py")))
    print(oracle["check"](solve), "independent partition tests passed")
