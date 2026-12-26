"""Independent causal decoder for anonymous stream packets."""

from bisect import bisect_right
from struct import unpack_from

from anonymous_context import token
from pulse_bits import Decoder
from pulse_model import correct, quantize


def decode(packet, y, mode, lag=0, limit=None):
    if mode not in ("A", "B", "C"):
        raise ValueError("mode must be A, B or C")
    count, first = unpack_from(">II", packet)
    if not count or (limit is not None and limit <= 0):
        return []
    count = min(count, limit) if limit is not None else count
    result = [int(first)]
    if count == 1:
        return result
    decoder = Decoder(packet[8:])
    global_stats = {}
    stages = [{} for _ in range("ABC".index(mode) + 1)]

    def read_bit(prefix, keys):
        base = global_stats.setdefault(prefix, [0, 0])
        p = quantize(2 * base[1] + 1, 2 * base[0] + 2)
        pending = []
        for table, key in zip(stages, keys):
            stat = table.setdefault((prefix, key), [0, 0, 0])
            pending.append((stat, p))
            p = correct(p, stat)
        bit = decoder.bit(p)
        base[0] += 1
        base[1] += bit
        for stat, predicted in pending:
            stat[0] += 1
            stat[1] += bit
            stat[2] += predicted
        return bit

    for _ in range(count - 1):
        now = result[-1]
        own = result[-96:]
        gaps = [b - a for a, b in zip(own[-8:], own[-7:])] if len(own) >= 8 else [b - a for a, b in zip(own, own[1:])]
        median = sorted(gaps)[len(gaps) // 2] if gaps else 500
        sign = (gaps[-1] > median) - (gaps[-1] < median) if gaps else 0
        keys = [(median.bit_length(), sign)]
        if mode != "A":
            end = bisect_right(y, now)
            side = y[max(0, end - 96):end]
            pooled = sorted(own + list(side))
            active = len(pooled) - bisect_right(pooled, now - 8000)
            tail = pooled[-9:]
            pgaps = sorted(b - a for a, b in zip(tail, tail[1:]))
            pooled_median = pgaps[len(pgaps) // 2] if pgaps else 0
            keys.append((active.bit_length(), pooled_median.bit_length()))
            if mode == "C":
                end_lag = bisect_right(y, now - lag)
                delayed = y[max(0, end_lag - 96):end_lag]
                keys.append(token([t - now for t in own],
                                  [t + lag - now for t in delayed]))
        width = 0
        for depth in range(5):
            width = (width << 1) | read_bit(("w", depth, width), keys)
        negative = read_bit(("s", width), keys) if width else 0
        magnitude = (1 << (width - 1)) | decoder.uint(width - 1) if width else 0
        gap = median + (-magnitude if negative else magnitude)
        result.append(int(now + gap))
    return result
