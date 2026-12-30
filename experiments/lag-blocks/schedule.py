"""Reconstruct a superset of schedules from design columns only."""
from collections import defaultdict
from functools import lru_cache
import numpy as np

from design import G, KMAX, SEED, TOTAL, delays, jobs


def regular(rng, cache):
    state = rng.bit_generator.state
    key = (state["state"]["state"], state["state"]["inc"], state["has_uint32"], state["uinteger"])
    assert state["bit_generator"] == "PCG64"
    if key not in cache:
        indices = {}
        for k in range(2,KMAX+1):
            rng.bit_generator.state = state
            indices[k] = int(rng.integers(k))
            if k == 2:
                after = rng.bit_generator.state
            assert rng.bit_generator.state == after
        cache[key] = (indices, after)
    idx, target = cache[key]
    rng.bit_generator.state = target
    return idx


def paths(rows):
    labels = sorted({e for e,*_ in rows})
    cache, valid = {}, []
    for mask in range(1 << G):
        rng = np.random.default_rng(SEED)
        trajectory = []
        for group, recorded, _ in rows:
            j = int(rng.integers(G))
            if labels[j] != group:
                break
            if (mask >> j) & 1:
                indices = {1:int(rng.integers(1))}
            else:
                indices = regular(rng, cache)
            if delays(rng) != recorded:
                break
            trajectory.append(indices)
        else:
            valid.append((mask,trajectory))
    assert len(valid) == 1, len(valid)
    mask, states = valid[0]
    return labels, [e for j,e in enumerate(labels) if (mask >> j) & 1], states, len(cache)


def compatible(idx, spacings):
    found = {}
    for i, x in zip(idx, spacings, strict=True):
        if found.setdefault(i,x) != x:
            return False
    return True


def prune(labels, choices):
    def extend(table, group):
        nxt = defaultdict(int)
        for subtotal, count in table.items():
            for k in choices[group]:
                if subtotal+k <= TOTAL:
                    nxt[subtotal+k] += count
        return nxt

    forward, back = [{0:1}], [{0:1}]
    for e in labels:
        forward.append(extend(forward[-1],e))
    for e in reversed(labels):
        back.append(extend(back[-1],e))
    ways = forward[-1][TOTAL]
    assert ways == back[-1][TOTAL] and ways > 0
    keep = {}
    for i,e in enumerate(labels):
        remaining = back[len(labels)-1-i]
        counts = {k:sum(n*remaining.get(TOTAL-k-s,0) for s,n in forward[i].items()) for k in choices[e]}
        assert sum(counts.values()) == ways
        keep[e] = {k:v for k,v in choices[e].items() if counts[k]}
        assert keep[e]
    return ways, keep


def configurations(labels, keep):
    @lru_cache(None)
    def possible(i, needed):
        if i == len(labels):
            return needed == 0
        return any(k <= needed and possible(i+1,needed-k) for k in keep[labels[i]])

    def walk(i, needed, reverse=False):
        if i == len(labels):
            assert needed == 0
            yield ()
            return
        for k in sorted(keep[labels[i]], reverse=reverse):
            if k <= needed and possible(i+1,needed-k):
                for suffix in walk(i+1, needed-k, reverse):
                    yield (k,*suffix)
    return lambda reverse=False: walk(0,TOTAL,reverse)


def full_run(rows, labels, keep, sizes):
    answer = dict(zip(labels,sizes,strict=True))
    assert sum(sizes) == TOTAL
    rng = np.random.default_rng(SEED)
    for job,(e,marks,_) in enumerate(rows):
        assert labels[rng.integers(G)] == e
        assert rng.integers(answer[e]) == keep[e][answer[e]][job]
        assert delays(rng) == marks


def reconstruct(verbose=False):
    assert __debug__
    assert compatible([0,0,1], ["x","x","x"])
    assert not compatible([0,1,0], ["x","x","y"])
    rows = jobs()
    labels, singletons, states, nstates = paths(rows)
    choices = defaultdict(dict)
    for e in labels:
        ii = [j for j,(group,*_) in enumerate(rows) if group == e]
        for k in states[ii[0]]:
            slots = [states[j][k] for j in ii]
            if compatible(slots, [rows[j][2] for j in ii]):
                choices[e][k] = dict(zip(ii,slots,strict=True))
    ways, keep = prune(labels,choices)
    conf = configurations(labels,keep)
    first, last = next(conf()), next(conf(True))
    for sizes in (first,last):
        full_run(rows,labels,keep,sizes)
    if verbose:
        print("singleton masks, survivors, singleton groups", 2**G, 1, singletons)
        print("states checked for all bounds 2..187",nstates)
        print("encounter jobs local-count compatible-sizes min-max-visited-positions")
        for e in labels:
            seen = [len(set(ids.values())) for ids in keep[e].values()]
            print(e,len(next(iter(keep[e].values()))),len(choices[e]),sorted(keep[e]),min(seen),max(seen))
        print("count vectors",ways)
        print("replayed first and last",first,last)
    return labels, ways, keep, conf


if __name__ == "__main__":
    reconstruct(True)
