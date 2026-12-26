"""Prefix-trained binary arithmetic codec for integer marked point streams."""

class _Bits:
    def __init__(self, data=None):
        self.data = bytearray() if data is None else data
        self.pos = 0
    def put(self, b):
        if self.pos % 8 == 0:
            self.data.append(0)
        self.data[-1] |= b << (7 - self.pos % 8)
        self.pos += 1
    def get(self):
        i = self.pos
        self.pos += 1
        return (self.data[i // 8] >> (7 - i % 8)) & 1 if i // 8 < len(self.data) else 0


class _Coder:
    def __init__(self, data=None):
        self.bits = _Bits(data)
        self.reading = data is not None
        self.lo, self.hi, self.pending = 0, 0xffffffff, 0
        self.value = 0
        self.models = {}
        if self.reading:
            for _ in range(32):
                self.value = (self.value << 1) | self.bits.get()
    def emit(self, b):
        self.bits.put(b)
        for _ in range(self.pending):
            self.bits.put(1 - b)
        self.pending = 0
    def bit(self, key, b=0):
        counts = self.models.get(key)
        if counts is None:
            counts = self.models[key] = [1, 1]
        a, z = counts
        mid = self.lo + ((self.hi - self.lo + 1) * a // (a + z)) - 1
        if self.reading:
            b = int(self.value > mid)
        if b:
            self.lo = mid + 1
        else:
            self.hi = mid
        counts[b] += 1
        if counts[0] + counts[1] >= 256:
            counts[:] = [(v + 1) // 2 for v in counts]
        while True:
            if self.hi < 0x80000000:
                if not self.reading:
                    self.emit(0)
            elif self.lo >= 0x80000000:
                if not self.reading:
                    self.emit(1)
                self.lo -= 0x80000000
                self.hi -= 0x80000000
                self.value -= 0x80000000
            elif self.lo >= 0x40000000 and self.hi < 0xc0000000:
                self.pending += 1
                self.lo -= 0x40000000
                self.hi -= 0x40000000
                self.value -= 0x40000000
            else:
                break
            self.lo <<= 1
            self.hi = (self.hi << 1) | 1
            if self.reading:
                self.value = (self.value << 1) | self.bits.get()
        return b
    def finish(self):
        self.pending += 1
        self.emit(int(self.lo >= 0x40000000))
        return bytes(self.bits.data)


def _fold(x, p):
    if x > 2 * p:
        return x
    return 2 * (x - p) if x >= p else 2 * (p - x) - 1


def _unfold(x, p):
    if x > 2 * p:
        return x
    return p - (x + 1) // 2 if x & 1 else p + x // 2


class _Stream:
    def __init__(self, coder):
        self.c = coder
        self.history = 0
        self.previous = 0
        self.last = [0] * 4
        self.gain = [0] * 4
        self.log = [0] * 4
    def event(self, gap=0, mark=0):
        c = self.c
        mark = c.bit(('m', self.history), mark)
        pair = ((self.history & 1) << 1) | mark
        p = self.last[pair] if self.gain[pair] > 0 else 0
        x = _fold(gap, p)
        length = x.bit_length()
        node = 1
        # Six binary decisions describe a length, sharing local rate contexts.
        for j in range(5, -1, -1):
            b = c.bit(('l', pair, min(self.log[pair] // 3, 5), node), (length >> j) & 1)
            node = (node << 1) | b
        length = node - 64
        prefix = 1
        for j in range(length - 2, -1, -1):
            # Learn exact short integer distributions; pool fine low bits.
            depth = length - 2 - j
            ctx = prefix if depth < 9 else 0
            b = c.bit(('v', pair, length, j, ctx), (x >> j) & 1)
            prefix = (prefix << 1) | b
        x = prefix if length else 0
        gap = _unfold(x, p)
        alternative = _fold(gap, self.last[pair])
        reward = gap.bit_length() - alternative.bit_length()
        self.gain[pair] = (self.gain[pair] * 31) // 32 + reward * 16
        self.last[pair] = gap
        self.log[pair] = length
        self.history = ((self.history << 1) | mark) & 15
        return gap, mark


def encode(events):
    c = _Coder()
    s = _Stream(c)
    t, count = 0, 0
    for time, mark in events:
        if time < t or time < 0 or time > (1 << 40) or mark not in (0, 1):
            raise ValueError('invalid event')
        s.event(time - t, mark)
        t = time
        count += 1
    header = bytearray()
    n = count
    while n >= 128:
        header.append((n & 127) | 128)
        n >>= 7
    header.append(n)
    return bytes(header) + (c.finish() if count else b'')


def decode(packet):
    count = shift = pos = 0
    while True:
        b = packet[pos]
        pos += 1
        count |= (b & 127) << shift
        if b < 128:
            break
        shift += 7
    if not count:
        return []
    s = _Stream(_Coder(packet[pos:]))
    out = []
    time = 0
    for _ in range(count):
        gap, mark = s.event()
        time += gap
        out.append((time, mark))
    return out
