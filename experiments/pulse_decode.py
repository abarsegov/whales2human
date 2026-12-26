"""Decoder for the pulse transport wire format."""

from pulse_bits import Decoder
from pulse_model import Model


_TOTAL_BITS = 4096
_BIN_MS = 32
_MAX_GAMMA_ZEROS = 63
_MAX_COUNT = 1_000_000


def _gamma(reader):
    """Read gamma while bounding malformed zero padding."""
    zeros = 0
    while reader.bit(_TOTAL_BITS // 2) == 0:
        zeros += 1
        if zeros > _MAX_GAMMA_ZEROS:
            raise ValueError("malformed gamma field")
    return (1 << zeros) | reader.uint(zeros)


def decode(packet, mode):
    """Decode *packet* into ``(time_ms, channel)`` points.

    The model is advanced only for bins present on the wire; bins skipped by
    the run-length field are deliberately not observed.
    """
    reader = Decoder(packet)
    inst = Model(mode)
    tick = 0
    empty_run = 0
    seen_bin = False
    require_occupied = False
    out = []

    # A finite guard is needed because Decoder supplies zero padding forever.
    # Valid packets have a bounded number of coded bins; this leaves ample
    # room for strongly skewed arithmetic probabilities while rejecting an
    # otherwise endless malformed stream.
    max_bins = max(1024, len(bytes(packet)) * 8 * 64 + 1024)
    coded_bins = 0
    while coded_bins < max_bins:
        coded_bins += 1
        probabilities = inst.probabilities(tick)
        occupied = [reader.bit(probabilities[0]), reader.bit(probabilities[1])]
        values = [[], []]
        for channel in (0, 1):
            if not occupied[channel]:
                continue
            count = _gamma(reader)
            if count > _MAX_COUNT:
                raise ValueError("invalid pulse count")
            values[channel] = [reader.uint(5) for _ in range(count)]
            if values[channel] != sorted(values[channel]):
                raise ValueError("backwards pulse offsets")

        points = sorted(
            ((tick * _BIN_MS + offset, channel)
             for channel, offsets in enumerate(values)
             for offset in offsets),
            key=lambda point: (point[0], point[1]),
        )
        if not points:
            if not seen_bin:
                raise ValueError("packet must start with an occupied bin")
            if require_occupied:
                raise ValueError("run-length skip was not followed by an occupied bin")
            empty_run += 1
        else:
            seen_bin = True
            empty_run = 0
            require_occupied = False
            out.extend(points)

        inst.observe(tick, points)

        if points:
            if reader.bit(_TOTAL_BITS // 2):
                return out
        elif empty_run == 32:
            skip_plus_one = _gamma(reader)
            # The ordinary increment below has already moved to the first
            # skipped bin, so only skip_plus_one - 1 more bins are added.
            tick += skip_plus_one - 1
            empty_run = 0
            require_occupied = True

        tick += 1
    raise ValueError("packet has no terminating end marker")
