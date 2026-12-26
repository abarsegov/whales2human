"""Causal, boundary-driven RB-06 simulation for one event stream."""
from collections import defaultdict
from fractions import Fraction as F
import heapq


def simulate(events, lag, replace=True, strict=False):
    lag = F(lag)
    if lag < 0:
        raise ValueError('lag must be nonnegative')
    queue = []
    sequence = 0

    def add(t, kind, event):
        nonlocal sequence
        heapq.heappush(queue, (t, sequence, kind, event))
        sequence += 1

    for e in events:
        add(e.start, 'bs' if e.focal else 'as', e)
        if e.end is not None:
            if e.end < e.start:
                raise ValueError('end precedes start')
            add(e.end, 'be' if e.focal else 'ae', e)

    first_complete = {}
    active = set()
    target_active = set()
    target_release = None
    all_release = None
    forecast = None  # (expiry, cue)
    hits = {}
    issued = replaced = lost = 0
    while queue:
        t = queue[0][0]
        batch = defaultdict(list)
        while queue and queue[0][0] == t:
            _, _, kind, e = heapq.heappop(queue)
            batch[kind].append(e)

        # A's count becomes available only at its end.
        starts = batch['bs']
        for e in starts:
            active.add(id(e))
        if starts and forecast is not None and t <= forecast[0]:
            hits[t] = forecast[1].line
            forecast = None
            target_active = {id(e) for e in starts}
            target_release = None
        for e in batch['ae']:
            if e.count >= 3:
                first = first_complete.setdefault((e.bout, e.count), t)
                if first < e.start:
                    add(t + 1, 'issue', e)

        # Endpoints are closed for active screening, but release can be exact.
        for e in batch['be']:
            if id(e) in target_active:
                target_active.remove(id(e))
                target_release = max(target_release or t, t + lag)
            if strict:
                all_release = max(all_release or t, t + lag)
        if forecast is not None and forecast[0] <= t:
            forecast = None
        for cue in sorted(batch['issue'], key=lambda e: e.line):
            if active:
                continue
            targeted_wait = bool(target_active) or (target_release is not None and t < target_release)
            strict_wait = strict and all_release is not None and t < all_release
            fixed_wait = not replace and forecast is not None
            if strict_wait and not targeted_wait and not fixed_wait:
                lost += 1
            if targeted_wait or strict_wait or fixed_wait:
                continue
            if forecast is not None:
                replaced += 1
            forecast = (t + 10, cue)
            issued += 1
        for e in batch['be']:
            active.discard(id(e))
    return {'hits': hits, 'issued': issued, 'replaced': replaced, 'lost': lost}


if __name__ == '__main__':
    from release_rows import Event
    def a(line, start, end):
        return Event(line, 'x', F(start), F(end), False, 3, None)
    def b(line, start, end):
        return Event(line, 'x', F(start), F(end) if end is not None else None, True, 0, None)
    donor = a(1, 0, 1)
    assert simulate([donor, a(2, 1, 2), b(3, 4, 5)], 0)['issued'] == 0
    s = [donor, a(2, 2, 3), a(3, 4, 5), b(4, 7, 8)]
    assert simulate(s, 0) == {'hits': {F(7): 3}, 'issued': 2, 'replaced': 1, 'lost': 0}
    assert simulate(s, 0, replace=False)['hits'] == {F(7): 2}
    assert simulate([donor, a(2, 2, 3), b(3, 14, 15)], 0)['hits'] == {F(14): 2}
    assert not simulate([donor, a(2, 2, 3), b(3, 4, 5)], 0)['hits']
    s = [donor, b(3, 2, 3), a(2, 2, 3)]
    assert simulate(s, 2)['issued'] == 1 and simulate(s, 2, strict=True)['lost'] == 1
    s = [donor, a(2, 2, 3), b(3, 5, 6), b(4, 5, 7), a(5, 7, 8)]
    assert simulate(s, 2)['issued'] == 2  # second issue exactly at release
    assert simulate(s, 2)['hits'] == {F(5): 2}
    print('synthetic checks passed')
