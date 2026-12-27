"""Independent, direct-prefix reference for OOR-01 scheduling."""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR


def schedule(stamps, fs, left, right, valid):
    """Return (issue tick, four earlier ticks), with predictor support only."""
    rate = Decimal(str(fs))
    if rate not in (Decimal('10.0'), Decimal('12.5')):
        raise ValueError('unsupported sample rate')
    if left < 0 or right < left or right > len(valid):
        raise ValueError('invalid segment bounds')

    def ceil(value):
        return int(value.to_integral_value(rounding=ROUND_CEILING))

    ticks = sorted({int((Decimal(stamp) * rate).to_integral_value(rounding=ROUND_FLOOR))
                    for stamp in stamps})
    ticks = [tick for tick in ticks if left <= tick < right]
    # Half-open sample ranges, with the basis anchored to an integer tick.
    def covered(anchor, lo, hi):
        start = anchor + ceil(Decimal(lo) * rate)
        stop = anchor + ceil(Decimal(hi) * rate)
        return left <= start <= stop <= right and all(valid[start:stop])

    issued = []
    for i, t in enumerate(ticks):
        if issued and Decimal(t - issued[-1][0]) < 6 * rate:
            continue
        earlier = [s for s in ticks[:i] if 6 * rate <= t - s <= 60 * rate]
        if len(earlier) < 4:
            continue
        anchors = tuple(earlier[-4:])
        a, b, c, d = anchors
        if Decimal(d - a) < 5 * rate:
            continue
        if any(Decimal(y - x) > 15 * rate for x, y in zip(anchors, anchors[1:] + (t,))):
            continue
        # Both endpoints, both actual interiors, and their reflected counterparts.
        templates = (a, b, c, d, a + d - b, a + d - c)
        if not all(covered(t, lo, hi) for lo, hi in
                   (('-5.5', '-0.5'), ('-10.5', '-5.5'), ('-15.5', '-10.5'))):
            continue
        if not all(covered(s, '0.5', '5.5') for s in templates):
            continue
        issued.append((t, anchors))
    return issued


def _checks():
    import numpy as np
    # Non-integral sampling rate: decimal strings are floored exactly and merged.
    stamps = ['40', '22', '10', '16', '28', '40.079', '34']
    good = np.ones(1000, dtype=bool)
    result = schedule(stamps, 12.5, 0, 1000, good)
    assert result == [(425, (125, 200, 275, 350)), (500, (200, 275, 350, 425))], result
    assert schedule(stamps + ['70', '71'], 12.5, 0, 1000, good)[:2] == result
    bad = good.copy()
    bad[132] = False  # first anchor's template, not the outcome
    assert schedule(stamps, 12.5, 0, 1000, bad) == [(500, (200, 275, 350, 425))]
    assert schedule(['10', '16', '22', '40'], 12.5, 0, 1000, good) == []
    # An invalid future target cannot suppress a valid issued forecast.
    bad = good.copy()
    bad[505] = False
    assert schedule(stamps, 12.5, 0, 1000, bad) == result
    assert schedule(stamps, 12.5, 150, 1000, good) == [(500, (200, 275, 350, 425))]
    # Decimal boundary precision and integer-rate support.
    assert schedule(['10', '16', '22', '28', '34'], 10.0, 0, 600,
                    np.ones(600, dtype=bool)) == [(340, (100, 160, 220, 280))]


if __name__ == '__main__':
    _checks()
    print('OOR-01 prefix synthetic checks passed')
