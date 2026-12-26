"""Small binary arithmetic coder for streams of pulse bits.

The probability argument is an integer count out of :data:`TOTAL`; no
floating point arithmetic is used.  A packet has no header: the decoder must
be told how many symbols to read (as is usual for an arithmetic coded field).
Trailing zero padding is harmless when the requested symbols have been read.
"""

TOTAL = 4096
_MASK = 0xFFFFFFFF
_HALF = 0x80000000
_QUARTER = 0x40000000
_THREE_QUARTER = 0xC0000000


class Encoder:
    """Encode bits and integer fields into one bytes object."""

    def __init__(self):
        self._low = 0
        self._high = _MASK
        self._pending = 0
        self._out = bytearray()
        self._byte = 0
        self._nbyte = 0
        self._finished = False

    def _put(self, bit):
        self._byte = (self._byte << 1) | bit
        self._nbyte += 1
        if self._nbyte == 8:
            self._out.append(self._byte)
            self._byte = self._nbyte = 0

    def _emit(self, bit):
        self._put(bit)
        other = bit ^ 1
        while self._pending:
            self._put(other)
            self._pending -= 1

    def bit(self, p1, value=None):
        """Encode one 0/1 value; ``p1`` is the probability count of one."""
        if self._finished:
            raise ValueError("encoder is finished")
        if not isinstance(p1, int) or not 1 <= p1 < TOTAL:
            raise ValueError("p1 must be an integer from 1 through 4095")
        if value not in (0, 1):
            raise ValueError("value must be 0 or 1")
        span = self._high - self._low + 1
        cut = self._low + (span * (TOTAL - p1) // TOTAL)
        if value:
            self._low = cut
        else:
            self._high = cut - 1
        while True:
            if self._high < _HALF:
                self._emit(0)
            elif self._low >= _HALF:
                self._emit(1)
                self._low -= _HALF
                self._high -= _HALF
            elif self._low >= _QUARTER and self._high < _THREE_QUARTER:
                self._pending += 1
                self._low -= _QUARTER
                self._high -= _QUARTER
            else:
                break
            self._low = (self._low << 1) & _MASK
            self._high = ((self._high << 1) | 1) & _MASK
        return self

    def uint(self, x, n):
        """Encode ``x`` as ``n`` raw equiprobable bits (most significant first)."""
        if not isinstance(n, int) or n < 0:
            raise ValueError("n must be non-negative")
        if n == 0:
            if x != 0:
                raise ValueError("zero-bit field can only encode zero")
            return self
        if not isinstance(x, int) or x < 0 or x >= (1 << n):
            raise ValueError("x does not fit in n bits")
        for shift in range(n - 1, -1, -1):
            self.bit(TOTAL // 2, (x >> shift) & 1)
        return self

    def gamma(self, x):
        """Encode a positive integer using Elias gamma and equiprobable bits."""
        if not isinstance(x, int) or x <= 0:
            raise ValueError("gamma value must be a positive integer")
        width = x.bit_length()
        for _ in range(width - 1):
            self.bit(TOTAL // 2, 0)
        self.uint(x, width)
        return self

    def finish(self):
        """Finish and return the encoded packet, including zero end padding."""
        if not self._finished:
            self._pending += 1
            self._emit(0 if self._low < _QUARTER else 1)
            if self._nbyte:
                self._out.append(self._byte << (8 - self._nbyte))
            self._finished = True
        return bytes(self._out)


class Decoder:
    """Decode a packet produced by :meth:`Encoder.finish`."""

    def __init__(self, packet):
        if not isinstance(packet, (bytes, bytearray, memoryview)):
            raise TypeError("packet must be bytes-like")
        self._data = bytes(packet)
        self._pos = 0
        self._code = 0
        for _ in range(32):
            self._code = (self._code << 1) | self._get()
        self._low = 0
        self._high = _MASK

    def _get(self):
        if self._pos >= len(self._data) * 8:
            return 0
        bit = (self._data[self._pos >> 3] >> (7 - (self._pos & 7))) & 1
        self._pos += 1
        return bit

    def bit(self, p1, value=None):
        """Return the next decoded bit; ``value`` is accepted only for API symmetry."""
        if value is not None:
            raise TypeError("Decoder.bit accepts no value")
        if not isinstance(p1, int) or not 1 <= p1 < TOTAL:
            raise ValueError("p1 must be an integer from 1 through 4095")
        span = self._high - self._low + 1
        cut = self._low + (span * (TOTAL - p1) // TOTAL)
        if self._code < cut:
            value = 0
            self._high = cut - 1
        else:
            value = 1
            self._low = cut
        while True:
            if self._high < _HALF:
                pass
            elif self._low >= _HALF:
                self._low -= _HALF
                self._high -= _HALF
                self._code -= _HALF
            elif self._low >= _QUARTER and self._high < _THREE_QUARTER:
                self._low -= _QUARTER
                self._high -= _QUARTER
                self._code -= _QUARTER
            else:
                break
            self._low = (self._low << 1) & _MASK
            self._high = ((self._high << 1) | 1) & _MASK
            self._code = ((self._code << 1) | self._get()) & _MASK
        return value

    def uint(self, n):
        """Decode ``n`` raw equiprobable bits as an integer."""
        if not isinstance(n, int) or n < 0:
            raise ValueError("n must be non-negative")
        result = 0
        for _ in range(n):
            result = (result << 1) | self.bit(TOTAL // 2)
        return result

    def gamma(self):
        """Decode one Elias-gamma positive integer."""
        zeros = 0
        while self.bit(TOTAL // 2) == 0:
            zeros += 1
        return (1 << zeros) | self.uint(zeros)


if __name__ == "__main__":
    import random

    for p in (1, 2, 2048, 4094, 4095):
        rng = random.Random(p)
        seq = [rng.randrange(2) for _ in range(10000)]
        enc = Encoder()
        for b in seq:
            enc.bit(p, b)
        dec = Decoder(enc.finish())
        assert [dec.bit(p) for _ in seq] == seq

    values = [1, 2, 3, 4, 7, 8, 31, 32, 255, 256, 65535, 1 << 31]
    enc = Encoder()
    enc.uint(0, 0)
    for value in values:
        enc.gamma(value)
    for n in range(17):
        enc.uint((1 << n) - 1 if n else 0, n)
    packet = enc.finish()
    dec = Decoder(packet)
    assert dec.uint(0) == 0
    assert [dec.gamma() for _ in values] == values
    assert [dec.uint(n) for n in range(17)] == [(1 << n) - 1 if n else 0 for n in range(17)]
    assert len(Encoder().finish()) == 1
    print("pulse_bits self-tests: OK")
