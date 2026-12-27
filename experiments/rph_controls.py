"""RPH-03. Independent clocks and deliberate placement in irregular gaps."""
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import product
from random import Random

from stream_phase import Block, decimal, hist, joint, moment, partition, sw, upper


def series(calls, duration):
    starts, roles = zip(*sorted(calls))
    t = tuple(v-starts[0] for v in starts)
    assert all(0 < y-x <= 10 for x, y in zip(t, t[1:]))
    return Block("toy", t, (duration,)*len(t), roles)


def clocks():
    cache = {}
    tails = []
    forced = 0
    for x, y in product(range(40), repeat=2):
        calls = [(4*i+offset, who) for i in range(12)
                 for offset, who in ((D(x)/10, 1), (D(y)/10+D(".05"), 0))]
        b = series(calls, D(1))
        if b not in cache:
            cache[b] = hist(partition(b)["M"])
        law = cache[b]
        assert sw(b.bits) == 23
        tails.append(upper(law, 23))
        forced += sum(n > 0 for n in law) == 1
    print("periodic pairs unique_relative forced reject_at_025 min_upper max_upper",
          len(tails), len(cache), forced, sum(p <= F(1, 40) for p in tails),
          decimal(min(tails)), decimal(max(tails)))


def plant():
    rng = Random(3803465)
    laws = []
    total = edges = 0
    for _ in range(16):
        starts = [D(0)]
        for i in range(24):
            starts.append(starts[-1]+D(rng.randint(20, 80))/10)
        calls = [(t, 1) for t in starts]
        calls += [((starts[i]+starts[i+1])/2, 0) for i in range(3, 21)]
        b = series(calls, D(".4"))
        assert sw(b.bits) == 36
        total += sw(b.bits)
        edges += len(b.bits)-1
        laws.append(hist(partition(b)["M"]))
    h = joint(laws)
    p = upper(h, total)
    mu = F(moment(h), sum(h))
    variable = sum(sum(x > 0 for x in law) > 1 for law in laws)
    print("plant blocks variable edges observed expected excess_per100 upper",
          len(laws), variable, edges, total, "%.6f %.6f" % (mu, 100*(total-mu)/edges), decimal(p))
    print("passes size tail", 100*(total-mu) >= edges, p <= F(1, 40))


if __name__ == "__main__":
    clocks()
    plant()
