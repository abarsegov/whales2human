"""Streaming packet writer, separate from the reader."""
from pulse_bits import Encoder
from pulse_model import Model


def encode(events, mode):
    assert events and events[0][0] == 0 and events == sorted(events)
    writer = Encoder()
    model = Model(mode)
    i = tick = run = 0
    while i < len(events):
        if run == 32:
            destination = events[i][0] // 32
            assert destination >= tick
            writer.gamma(destination - tick + 1)
            tick = destination
            run = 0
        prob = model.probabilities(tick)
        start = i
        values = [[], []]
        while i < len(events) and events[i][0] // 32 == tick:
            ms, ch = events[i]
            values[ch].append(ms % 32)
            i += 1
        for bit in (0, 1):
            writer.bit(prob[bit], int(bool(values[bit])))
        for offsets in values:
            if offsets:
                writer.gamma(len(offsets))
                for x in offsets:
                    writer.uint(x, 5)
        model.observe(tick, events[start:i])
        if i > start:
            writer.bit(2048, int(i == len(events)))
            run = 0
        else:
            run += 1
        tick += 1
    return writer.finish()
