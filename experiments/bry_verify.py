from decimal import Decimal, localcontext
from fractions import Fraction

C = Fraction(14691, 10)

def vote(gap_us, depth, r, e_ms, speed, floor_ms):
    assert type(gap_us) is int and gap_us >= 0
    assert isinstance(depth, str)
    assert all(type(x) is int and x >= 0 for x in (r, e_ms, speed, floor_ms))
    h = Fraction(depth)
    assert h > 0 and speed < C
    gap = Fraction(gap_us, 1_000_000)
    bound = Fraction(2 * e_ms, 1000) + 2 * (h + r) / C
    return bound < gap < Fraction(floor_ms, 1000) * (1 - speed / C) - bound

def verify(arrivals, positions, source, flags, emission_us, floor_ms):
    assert len(arrivals) == len(flags) == len(emission_us) == 8
    assert len(positions) == 4 and all(len(p) == 3 for p in positions)
    assert len(source) == 3 and type(floor_ms) is int and floor_ms >= 0
    assert all(type(x) is int for x in arrivals + emission_us)
    assert all(type(x) is int and x in (0, 1) for x in flags)
    assert all(isinstance(x, str) for p in positions for x in p)
    with localcontext() as ctx:
        ctx.prec = 50
        pos = [[Decimal(x) for x in p] for p in positions]
        src = [Decimal(str(x)) for x in source]
        assert all(x.is_finite() for p in pos for x in p) and all(x.is_finite() for x in src)
        assert all(p[2] > 0 for p in pos) and src[2] > 0
        used = set()
        for i in range(8):
            station = i % 4
            key = (emission_us[i], station, flags[i])
            assert key not in used
            used.add(key)
            p = pos[station]
            dz = src[2] - p[2] if flags[i] == 0 else src[2] + p[2]
            distance = ((src[0] - p[0]) ** 2 + (src[1] - p[1]) ** 2 + dz ** 2).sqrt()
            predicted = Decimal(emission_us[i]) + distance * Decimal(1_000_000) / Decimal('1469.1')
            assert abs(Decimal(arrivals[i]) - predicted) <= 1000
    times = sorted(set(emission_us))
    assert all(b - a >= floor_ms * 1000 for a, b in zip(times, times[1:]))
    return True

def _tests():
    # Exact inequalities use a zero uncertainty setting and decimal depth chosen
    # so that B is exactly 20 ms and the upper limit is 80 ms.
    assert not vote(20000, '14.691', 0, 0, 0, 100)
    assert vote(20001, '14.691', 0, 0, 0, 100)
    assert vote(79999, '14.691', 0, 0, 0, 100)
    assert not vote(80000, '14.691', 0, 0, 0, 100)
    pos = [['0', '0', '14.691'] for _ in range(4)]
    src = [0.0, 0.0, 14.691]
    emissions = [0] * 8
    flags = [0] * 4 + [1] * 4
    assert verify([0] * 4 + [20000] * 4, pos, src, flags, emissions, 25)
    assert not vote(20000, '14.691', 0, 0, 0, 100)
    # Four emissions, with arbitrary missing rays and differing ray choices.
    emissions = [0, 30000, 60000, 90000, 60000, 90000, 0, 30000]
    flags = [0, 1, 0, 1, 1, 0, 1, 0]
    arrivals = [t + (20000 if f else 0) for t, f in zip(emissions, flags)]
    assert verify(arrivals, pos, src, flags, emissions, 25)
    for i in range(4):
        assert not vote(abs(arrivals[i + 4] - arrivals[i]), '14.691', 0, 1, 10, 25)
    # A displaced receiver remains compatible with its corresponding travel time.
    displaced = [['1', '0', '14.691']] + pos[1:]
    shifted_arrivals = [681, 0, 0, 0, 20012, 20000, 20000, 20000]
    assert verify(shifted_arrivals, displaced, src, [0] * 4 + [1] * 4, [0] * 8, 25)
    # Position error and a nonzero speed bound widen the safe region.
    assert vote(25000, '14.691', 0, 0, 0, 100)
    assert not vote(25000, '14.691', 5, 0, 0, 100)
    assert vote(79000, '14.691', 0, 0, 0, 100)
    assert not vote(79000, '14.691', 0, 0, 20, 100)
    assert vote(50000, '14.691', 0, 0, 0, 100)
    for bad in ([0] * 8, [0] * 4 + [22001] * 4):
        try:
            verify(bad, pos, src, [0] * 4 + [1] * 4, [0] * 8, 25)
        except AssertionError:
            pass
        else:
            raise AssertionError('invalid certificate accepted')
    try:
        verify(arrivals, pos, src, flags, emissions, 31)
    except AssertionError:
        pass
    else:
        raise AssertionError('spacing violation accepted')
    print('bry_verify: synthetic tests passed')

if __name__ == '__main__':
    _tests()
