"""Read selected Norway event labels from the uncompressed R XDR frame.

This is a narrow decoder for the archived frame, not a general RData parser.
The caller supplies the complete byte block beginning at offset 527381899.
"""
import re
import struct

_N = 53567
_WIDTH = 17
_NAMES = 534988669 - 527381899
_KEYS = ("182a", "182b", "186a", "186b")


def _strings(data, pos, count):
    values = []
    for _ in range(count):
        if pos + 8 > len(data):
            raise ValueError("Truncated XDR string header")
        flags, size = struct.unpack_from(">Ii", data, pos)
        if flags & 255 != 9 or not -1 <= size < 65536:
            raise ValueError("Invalid XDR character string")
        pos += 8
        if size == -1:
            values.append(None)
            continue
        if pos + size > len(data):
            raise ValueError("Truncated XDR string")
        values.append(data[pos:pos + size].decode("utf-8"))
        pos += size
    return values


def decode(data):
    """Return {deployment suffix: [(label, sfromtot, duration, GMTtime), ...]}.

    Input must be bytes of the uncompressed archive block beginning at absolute
    offset 527381899 and extending at least 1024 bytes past 534988661. Rows
    remain in frame order. Raises ValueError on unexpected structure or missing
    values rather than silently substituting labels or deployment IDs.
    """
    if not isinstance(data, bytes):
        raise TypeError("data must be bytes")
    if len(data) < _NAMES + 8 or struct.unpack_from(">II", data) != (0x313, _WIDTH):
        raise ValueError("Wrong or truncated XDR frame")
    names = _strings(data, _NAMES, _WIDTH)
    if len(set(names)) != _WIDTH:
        raise ValueError("Duplicate frame column names")
    headers = [m.start() for m in re.finditer(
        rb"\x00..[\x0a\x0d\x0e\x10]" + re.escape(struct.pack(">I", _N)),
        data[:_NAMES], re.S)]
    if len(headers) != _WIDTH:
        raise ValueError("Unexpected frame vector headers")
    positions = dict(zip(names, headers))
    required = ("ind", "label", "sfromtot", "duration", "GMTtime")
    if not set(required) <= positions.keys():
        raise ValueError("Missing required column")

    def vector(name, kind, fmt):
        pos = positions[name]
        if data[pos + 3] != kind:
            raise ValueError("Unexpected type for " + name)
        size = struct.calcsize(fmt)
        end = pos + 8 + _N * size
        if end > len(data):
            raise ValueError("Truncated vector " + name)
        return [v[0] for v in struct.iter_unpack(fmt, data[pos + 8:end])]

    ind_pos = positions["ind"]
    ids = vector("ind", 13, ">i")
    # Factor levels are the 44-element character vector in ind's attributes.
    after_ind = ind_pos + 8 + 4 * _N
    next_header = min((p for p in headers if p > ind_pos), default=_NAMES)
    marker = struct.pack(">II", 16, 44)
    candidates = []
    cursor = after_ind
    while True:
        pos = data.find(marker, cursor, next_header)
        if pos < 0:
            break
        try:
            levels = _strings(data, pos + 8, 44)
            if len(set(levels)) == 44 and all("sw17_" + k in levels for k in _KEYS):
                candidates.append(levels)
        except (ValueError, UnicodeDecodeError):
            pass
        cursor = pos + 1
    if len(candidates) != 1 or any(i < 1 or i > 44 for i in ids):
        raise ValueError("Unexpected ind factor levels or codes")
    levels = candidates[0]
    label_pos = positions["label"]
    if data[label_pos + 3] != 16:
        raise ValueError("Unexpected label type")
    labels = _strings(data, label_pos + 8, _N)
    starts = vector("sfromtot", 14, ">d")
    durations = vector("duration", 14, ">d")
    times = vector("GMTtime", 14, ">d")
    result = {key: [] for key in _KEYS}
    for code, label, start, duration, time in zip(ids, labels, starts, durations, times):
        deployment = levels[code - 1]
        if deployment.startswith("sw17_") and deployment[5:] in result:
            if label is None:
                raise ValueError("Missing label in selected deployment")
            result[deployment[5:]].append((label, start, duration, time))
    return result
