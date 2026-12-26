"""TH-07: replay the published encoder and audit the frozen trio scorer."""
from collections import defaultdict
from math import log2
from pathlib import Path
import sys

import anonymous_encode
from pulse_bits import Encoder, TOTAL
from trio_read import panels
import trio_score


class ObservedEncoder(Encoder):
    """Capture actual probability costs for each encoded gap."""
    def __init__(self):
        super().__init__()
        self.gaps = []
        self.cost = 0.0
        self.width = 0
        self.width_bits = 0
        self.in_uint = False

    def bit(self, p1, value=None):
        self.cost -= log2((p1 if value else TOTAL-p1)/TOTAL)
        if not self.in_uint and self.width_bits < 5:
            self.width = (self.width << 1) | value
            self.width_bits += 1
            if self.width_bits == 5 and self.width == 0:
                self.end_gap()
        return super().bit(p1, value)

    def uint(self, x, n):
        assert self.width_bits == 5 and self.width > 0 and n == self.width-1
        self.in_uint = True
        try:
            super().uint(x, n)
        finally:
            self.in_uint = False
        self.end_gap()
        return self

    def end_gap(self):
        self.gaps.append(self.cost)
        self.cost = 0.0
        self.width = 0
        self.width_bits = 0


def losses(x, y, mode):
    made = []
    class Capture(ObservedEncoder):
        def __init__(self):
            super().__init__()
            made.append(self)
    original = anonymous_encode.Encoder
    anonymous_encode.Encoder = Capture
    try:
        anonymous_encode.encode(x, y, mode)
    finally:
        anonymous_encode.Encoder = original
    assert len(made) == 1 and len(made[0].gaps) == max(0, len(x)-1)
    assert made[0].width_bits == 0 and made[0].cost == 0
    early = sum(c for a,b,c in zip(x, x[1:], made[0].gaps) if b < 30000)
    late = sum(c for a,b,c in zip(x, x[1:], made[0].gaps) if a >= 30000)
    return early, late


def gains(x, y):
    a, b, c = (losses(x, y, mode) for mode in 'ABC')
    return (b[0]-c[0], b[1]-c[1], a[1]-c[1]), (a,b,c)


def choose(a, b):
    weight = 0.5 if abs(a[0]-b[0]) <= 1e-10 else float(a[0] > b[0])
    d = (2*weight-1)*(a[1]-b[1])
    g = weight*a[1] + (1-weight)*b[1]
    h = weight*a[2] + (1-weight)*b[2]
    return weight, d, g, h


def average(values):
    return tuple(sum(row[i] for row in values)/len(values) for i in range(3))


def panel_mean(trios, cache):
    slots = defaultdict(list)
    for trio in trios:
        outcomes = []
        for i in range(3):
            sides = [j for j in range(3) if j != i]
            a, b = (cache[(trio[i].key, trio[j].key)] for j in sides)
            outcomes.append(choose(a, b)[1:])
        slots[trio[0].key[:3]].append(average(outcomes))
    days = defaultdict(list)
    for slot, rows in slots.items():
        days[slot[0]].append(average(rows))
    return average([average(rows) for rows in days.values()]) if days else None


def main(root):
    for panel, _, sets in panels(root):
        cache = {}
        references = {}
        pair_error = choice_error = cost_error = 0.0
        for label in ('main', 'strict'):
            for trio in sets[label]:
                for i in range(3):
                    sides = [j for j in range(3) if j != i]
                    for j in sides:
                        x, y = trio[i], trio[j]
                        key = (x.key, y.key)
                        if key not in cache:
                            got, costs = gains(x.times, y.times)
                            totals = []
                            ref = trio_score.score(x.times, y.times, totals=totals)
                            cost_error = max(cost_error, *(abs(a-b) for p,q in zip(costs,totals,strict=True)
                                                          for a,b in zip(p,q,strict=True)))
                            pair_error = max(pair_error, *(abs(a-b) for a,b in zip(got, ref, strict=True)))
                            cache[key] = got
                            references[key] = ref
                    a, b = (cache[(trio[i].key, trio[j].key)] for j in sides)
                    got = choose(a, b)
                    ra, rb = (references[(trio[i].key, trio[j].key)] for j in sides)
                    ref = trio_score.choose(ra, rb)
                    choice_error = max(choice_error, *(abs(u-v) for u,v in zip(got, ref, strict=True)))
        print(f'{panel} distinct ordered pairs {len(cache)} max deviations in costs, gains, choices',
              *(f'{v:.3e}' for v in (cost_error,pair_error,choice_error)))
        assert max(cost_error,pair_error,choice_error) <= 1e-9
        for label in ('main', 'strict'):
            mean = panel_mean(sets[label], cache)
            print(label, 'D G H', ' '.join(f'{v:.8f}' for v in mean) if mean is not None else 'unavailable')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
