"""Streaming availability check for recognition at the first or third click."""
from bisect import bisect_right, insort
from collections import defaultdict
from decimal import Decimal

ONE = Decimal('1')
TIE = Decimal('.010')
MATCH = Decimal('.002')
QUARTER = Decimal('.25')


def _copy(a, b, now):
    x = [t for t in a.clicks if t <= now]
    y = [t for t in b.clicks if t <= now]
    if sum(any(abs(p - q) <= MATCH for q in y) for p in x) >= 2:
        return True
    return len(x) == len(y) >= 3 and all(
        abs((x[i + 1] - x[i]) - (y[i + 1] - y[i])) <= MATCH
        for i in range(len(x) - 1)
    )


def check(codas, clock, click, delay):
    """Return eligible opener/target pairs and their cue, outcome and probability.

    Recognition events are processed at each decision time; target onsets are
    evaluated independently of whether the target has yet been recognised.
    """
    if click not in (1, 3) or delay < 0:
        raise ValueError('click must be 1 or 3 and delay must be nonnegative')
    recordings = defaultdict(list)
    for c in codas:
        recordings[c.rec].append(c)
    result = {}
    for rows in recordings.values():
        rows.sort(key=lambda c: (c.t, c.line))
        starts = [c.t for c in rows]
        releases = sorted(rows, key=lambda c: (c.clicks[click - 1] + delay, c.line))
        release_index = 0
        visible = []
        own = defaultdict(list)
        released = set()
        for w in (c for c in rows if c.focal == 1):
            now = w.t + ONE
            while release_index < len(releases):
                c = releases[release_index]
                if c.clicks[click - 1] + delay > now:
                    break
                insort(visible, (c.t, c.line, c))
                insort(own[c.voice], (c.t, c.line, c))
                released.add(c.line)
                release_index += 1
            if w.line not in released:
                continue
            seen = [item[2] for item in visible]
            if not any(c.focal == 0 and w.t - 15 <= c.t <= w.t - TIE for c in seen):
                continue
            if any(c.focal == 0 and abs(c.t - w.t) < TIE for c in seen):
                continue
            joined = [c for c in seen if c.focal == 0 and w.t + TIE <= c.t <= now]
            real = [c for c in joined if not _copy(c, w, now)]
            if joined and not real:
                continue
            cue = int(bool(real))
            target_index = bisect_right(starts, now)
            nxt = rows[target_index] if target_index < len(rows) and rows[target_index].t <= now + 15 else None
            if nxt is None:
                result[(w.line, None)] = (cue, None, None)
                continue
            rates = [0.01, 0.01 + clock.newcomer]
            for history in own.values():
                last = history[-1][2]
                if now - last.t > 30:
                    continue
                prev = float(last.t - history[-2][2].t) if len(history) > 1 else None
                index = min(120, int((nxt.t - last.t) / QUARTER))
                cls = 1 - last.focal
                rates[cls] += clock.curve(cls, prev, None)[index]
            result[(w.line, nxt.line)] = (cue, 1 - nxt.focal, rates[1] / sum(rates))
    return result
