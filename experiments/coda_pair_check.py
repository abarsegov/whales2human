"""Independent aggregate-only check of Norwegian coda pairing and click gaps."""
import bisect
import math
import re
import statistics
import struct
from decimal import Decimal

N = 53567
NAMES = 534988669 - 527381899
TAGS = ('sw19_241a', 'sw19_241b')


def _strings(buf, pos, count):
    out = []
    for _ in range(count):
        flags, size = struct.unpack_from('>Ii', buf, pos)
        pos += 8
        if flags & 255 != 9 or size < -1 or size >= 65536:
            raise ValueError('Invalid string')
        if size == -1:
            out.append(None)
        else:
            if pos + size > len(buf):
                raise ValueError('Truncated string')
            out.append(buf[pos:pos + size].decode('utf-8'))
            pos += size
    return out


def _codas(buf):
    if not isinstance(buf, bytes) or len(buf) < NAMES + 8:
        raise ValueError('Expected complete frame bytes')
    if struct.unpack_from('>II', buf) != (0x313, 17):
        raise ValueError('Unexpected frame')
    names = _strings(buf, NAMES, 17)
    headers = [m.start() for m in re.finditer(
        rb'\x00..[\x0a\x0d\x0e\x10]' + re.escape(struct.pack('>I', N)),
        buf[:NAMES], re.S)]
    if len(headers) != 17 or len(set(names)) != 17:
        raise ValueError('Unexpected columns')
    cols = dict(zip(names, headers))
    def numeric(name, kind, fmt):
        pos = cols[name]
        if buf[pos + 3] != kind:
            raise ValueError('Unexpected column type')
        end = pos + 8 + N * struct.calcsize(fmt)
        if end > len(buf):
            raise ValueError('Truncated vector')
        return [v[0] for v in struct.iter_unpack(fmt, buf[pos + 8:end])]
    pos = cols['ind']
    ids = numeric('ind', 13, '>i')
    end = min((x for x in headers if x > pos), default=NAMES)
    marker = struct.pack('>II', 16, 44)
    levels_found = []
    cursor = pos + 8 + 4 * N
    while True:
        offset = buf.find(marker, cursor, end)
        if offset < 0:
            break
        try:
            levels = _strings(buf, offset + 8, 44)
            if len(set(levels)) == 44 and all(tag in levels for tag in TAGS):
                levels_found.append(levels)
        except (ValueError, UnicodeDecodeError, struct.error):
            pass
        cursor = offset + 1
    if len(levels_found) != 1 or any(x < 1 or x > 44 for x in ids):
        raise ValueError('Unexpected factor levels')
    if buf[cols['label'] + 3] != 16:
        raise ValueError('Unexpected label type')
    labels = _strings(buf, cols['label'] + 8, N)
    starts = numeric('sfromtot', 14, '>d')
    durations = numeric('duration', 14, '>d')
    clocks = numeric('GMTtime', 14, '>d')
    result = {tag: [] for tag in TAGS}
    levels = levels_found[0]
    for code, label, start, duration, clock in zip(ids, labels, starts, durations, clocks):
        tag = levels[code - 1]
        if tag in result and label == 'CODA':
            result[tag].append((start, duration, clock))
    return result


def _has_match(left, right):
    def gaps(xs):
        for i in range(len(xs) - 3):
            g = tuple(xs[i + k + 1] - xs[i + k] for k in range(3))
            if all(Decimal('0.015') <= x <= Decimal('1') for x in g):
                yield g
    a, b = list(gaps(left)), list(gaps(right))
    return any(all(abs(x - y) <= Decimal('0.002') for x, y in zip(p, q))
               for p in a for q in b)


def check(frame_bytes, by_tag):
    """Return aggregate pair and click checks; no source records are returned."""
    codas = _codas(frame_bytes)
    a, b = codas[TAGS[0]], codas[TAGS[1]]
    candidates_b = [[i for i, x in enumerate(a)
                     if math.isfinite(x[2]) and math.isfinite(y[2])
                     and abs(x[2] - y[2]) <= 1.5] for y in b]
    candidates_a = [[j for j, indexes in enumerate(candidates_b) if i in indexes]
                    for i in range(len(a))]
    relative = [(i, j) for j, y in enumerate(b) for i, x in enumerate(a)
                if abs(x[0] - (y[0] + 4230)) <= 1.5]
    pairs = []
    for j, indexes in enumerate(candidates_b):
        if len(indexes) == 1:
            i = indexes[0]
            if (len(candidates_a[i]) == 1 and math.isfinite(a[i][0])
                    and math.isfinite(b[j][0])
                    and (i, j) in relative
                    and sum(p == i or q == j for p, q in relative) == 1):
                pairs.append((a[i], b[j]))
    diffs = [abs(x[1] - y[1]) for x, y in pairs
             if math.isfinite(x[1]) and math.isfinite(y[1]) and x[1] > 0 and y[1] > 0]
    def window(tag, row, padding):
        start, duration, _ = row
        if not (math.isfinite(start) and math.isfinite(duration) and duration >= 0):
            return []
        lo = Decimal(str(start)) - padding
        hi = Decimal(str(start)) + Decimal(str(duration)) + padding
        seq = by_tag[tag]
        return seq[bisect.bisect_left(seq, lo):bisect.bisect_right(seq, hi)]
    hits = [sum(_has_match(window(TAGS[0], x, pad), window(TAGS[1], y, pad))
                for x, y in pairs)
            for pad in (Decimal('0'), Decimal('0.10'), Decimal('0.50'))]
    return {'B': len(b), 'any': sum(bool(x) for x in candidates_b),
            'pairs': len(pairs), 'dur': float(statistics.median(diffs)) if diffs else None,
            'hits': hits}
