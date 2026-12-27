"""Independent enumeration of eligible dual-view cue pairs."""

from collections import defaultdict
from decimal import Decimal


def _attached(tag, start, end, bounds):
    low, high = bounds.get(tag, (None, None))
    return (low is not None and high is not None and low <= start <= end < high
            and not (tag == "091a" and start < 6432 <= end))


def _eligible(mark, marks, bounds):
    if mark.focal != 0 or mark.role < 2 or len(mark.clicks) != 5:
        return None
    if not mark.rec or not mark.bout:
        return None
    history = [m for m in marks if m.focal == 1 and m.clicks
               and mark.start - 30 <= m.start and m.end < mark.start
               and _attached(m.tag, m.start, m.end, bounds)]
    if len(history) < 2:
        return None
    first, second = history[-2:]
    period = second.start - first.start
    if not Decimal("0.10") <= period <= 15:
        return None
    if not _attached(mark.tag, first.start, mark.end, bounds):
        return None
    for other in marks:
        if (other.line != mark.line and other.start <= mark.end
                and mark.start <= other.end
                and not (other.focal == 1 and other.clicks and mark.start < other.start)):
            return None
    phase = int(((mark.start - second.start) % period) * 2 // period)
    return period, phase, first.start


def _endpoint(mark, marks, bounds, history_start):
    later = [m for m in marks if m.start > mark.start]
    if not later:
        return None
    target = later[0]
    if len(later) > 1 and later[1].start == target.start:
        return None
    if not target.clicks or target.focal not in (0, 1) or target.focal != 1:
        return None
    if not _attached(mark.tag, history_start, target.start, bounds):
        return None
    if target.start <= mark.end or target.start > mark.end + 8:
        return None
    return target.line


def verify(blocks, attach, links):
    """Return every qualifying ordered pair before endpoint-based selection."""
    result = {}
    for _, marks in blocks.items():
        strata = defaultdict(list)
        for mark in marks:
            mate = links.get(mark.line)
            if mate is None:
                continue
            state = _eligible(mark, marks, attach)
            if state is None:
                continue
            period, phase, history_start = state
            key = (mark.tag, mark.rec, mark.bout, mark.role, phase,
                   mate.tag, mate.rec, mate.bout)
            strata[key].append((mark, mate, period, history_start))
        for group in strata.values():
            for i, (left, left_mate, left_period, left_history) in enumerate(group):
                for j in range(i + 1, len(group)):
                    right, right_mate, right_period, right_history = group[j]
                    if right.start - left.start > 30:
                        break
                    if (right.start <= left.end
                            or max(left_period, right_period) > Decimal("1.5") * min(left_period, right_period)
                            or right_mate.start <= left_mate.end
                            or not _attached(left_mate.tag, left_mate.start, right_mate.end, attach)):
                        continue
                    a = _endpoint(left, marks, attach, left_history)
                    b = _endpoint(right, marks, attach, right_history)
                    scored = a is not None and b is not None and a != b
                    lag = Decimal(1000) * ((right.end - right_mate.end)
                                           - (left.end - left_mate.end))
                    result[(left.line, right.line)] = (j == i + 1, scored, lag)
    return result
