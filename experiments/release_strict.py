"""RB-07. Count all-target recognition margins and check them against an event queue."""
from collections import Counter
from fractions import Fraction as F
from math import inf
from pathlib import Path
import sys

from release_rows import block, candidates, inputs
from release_events import simulate


def margins(g):
    earlier = [b for b in g if b.focal]
    assert all(b.end is not None for b in earlier)
    result = {}
    for x in candidates(g):
        if x.target is None:
            continue
        recent = max((b.end for b in earlier if b.start <= x.t), default=None)
        allowance = inf if recent is None else x.t - recent
        assert allowance > 0
        result[x.target] = max(allowance, result.get(x.target, 0))
    return result


def show(records):
    allowed = {k: margins(g) for k, g in records.items()}
    times = sorted([v for d in allowed.values() for v in d.values()], reverse=True)
    last = times[613]
    assert last != inf and len(times) == 660
    above = (last + min(v for v in times if v > last)) / 2
    print('614th margin (s)', last, f'{float(last):.12f}', 'unbounded', times.count(inf))
    print('binding block counts', dict(Counter(block(k) for k, d in allowed.items()
                                                for v in d.values() if v == last)))
    print('seconds bound first rolling issues superseded outside-March2')
    for lag in sorted({F(0), F(1, 2), F(1), last, above}):
        bound = first = hits = issued = replaced = outside = 0
        for k, g in records.items():
            can = {t for t, h in allowed[k].items() if h >= lag}
            fixed = simulate(g, lag, False, True)
            rolling = simulate(g, lag, True, True)
            assert set(fixed['hits']) <= can
            assert set(rolling['hits']) == can
            bound += len(can)
            first += len(fixed['hits'])
            hits += len(rolling['hits'])
            issued += rolling['issued']
            replaced += rolling['replaced']
            if block(k) != '2015-03-02':
                outside += len(can)
        assert (bound >= 614) == (lag <= last)
        print(f'{float(lag):.12f}', bound, first, hits, issued, replaced, outside)


if __name__ == '__main__':
    show(inputs(*map(Path, sys.argv[1:])))
