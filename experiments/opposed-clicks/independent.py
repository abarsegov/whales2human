"""Independent FL39 clock-envelope verifier; times are exact UTC tenths.

The envelope is enumerated at every relevant discontinuity and at one
midpoint per open cell. Doubled coordinates represent these points exactly.
This module reads no files and computes no outcome scores.
"""
from bisect import bisect_left, bisect_right
from datetime import datetime, timezone
from math import isfinite


def _number(row, field):
    try:
        value = float(row[field])
        return value if isfinite(value) else None
    except (KeyError, TypeError, ValueError):
        return None


def _eligible(row):
    if row is None or row.get('usable') not in ('yes', 'care'):
        return False
    depth, pitch, heading = (_number(row, name) for name in
                             ('least_depth_m', 'pitch_deg', 'heading_deg'))
    return (depth is not None and depth > 100 and pitch is not None
            and abs(pitch) <= 60 and heading is not None)


def _delta(heading, reference):
    return (heading - reference + 180) % 360 - 180


def _opposes(first, second):
    return (15 <= abs(first) <= 150 and 15 <= abs(second) <= 150
            and first * second < 0)


def audit(rows, group):
    """Return nominal, possible, always, stable, recipient, both.

    Keys are directed (A, B, t); anchor values remain on A's original clock.
    Empty/missing/nonfinite numeric fields fail eligibility. The caller must
    provide starts separated by at least one minute within each A stream.
    """
    date, voters, others, clock, guard = group
    if not isinstance(guard, int) or guard < 0:
        raise ValueError('guard must be nonnegative integer tenths')
    begin = int(datetime.fromisoformat(date + 'T' + clock)
                .replace(tzinfo=timezone.utc).timestamp()) * 10
    tags = tuple(dict.fromkeys((*voters, *others)))
    environmental = [(t, r) for tag in tags for t, r in rows[tag].items()]
    stops = [t for t, r in environmental if r.get('session') != 'Baseline']
    stop = min(stops) if stops else None
    sonar = sorted(set(t for t, r in environmental if r.get('sonar') == 'yes'))

    def environment(left, right, shift2):
        left2, right2 = 2 * left + shift2, 2 * right + shift2
        if left2 < 2 * begin or (stop is not None and right2 > 2 * stop):
            return False
        return not any(left2 < 2 * (s + 36600) and right2 > 2 * s
                       for s in sonar)

    starts = {tag: sorted(rows[tag]) for tag in voters}
    histories = {}
    for tag in voters:
        times = starts[tag]
        if any(y - x < 600 for x, y in zip(times, times[1:])):
            raise ValueError('A row starts must be at least 600 tenths apart')
        histories[tag] = {
            a: all(_eligible(rows[tag].get(a - lag))
                   for lag in (1800, 1200, 600, 0))
            for a in times
        }

    def select(tag, t, shift2, guarded=0):
        # a + 600 + s <= t - guarded < a + 1200 + s.
        cutoff2 = 2 * (t - guarded - 600) - shift2
        position = bisect_right(starts[tag], cutoff2 // 2) - 1
        if position < 0:
            return None
        a = starts[tag][position]
        if not 2 * (t - guarded - a - 1200) < shift2:
            return None
        if not histories[tag][a] or not environment(a - 1800, a + 600, shift2):
            return None
        return a

    nominal, possible, stable = {}, {}, {}
    always, recipient, both = set(), set(), set()
    for b in voters:
        for t in starts[b]:
            if not all(_eligible(rows[b].get(t - lag))
                       for lag in (2400, 1800, 1200, 600, 0)):
                continue
            if not environment(t - 2400, t + 600, 0):
                continue
            reference = _number(rows[b][t - 600], 'heading_deg') % 360
            own = _delta(_number(rows[b][t - 2400], 'heading_deg') % 360,
                         reference)
            for a_tag in voters:
                if a_tag == b:
                    continue
                key = (a_tag, b, t)
                recipient.add(key)

                def opposing(anchor):
                    return _opposes(_delta(_number(rows[a_tag][anchor],
                                                    'heading_deg') % 360,
                                           reference), own)

                anchor = select(a_tag, t, 0, guard)
                if anchor is not None and opposing(anchor):
                    nominal[key] = anchor
                times = starts[a_tag]
                lo = bisect_left(times, t - guard - 1200)
                hi = bisect_right(times, t + guard - 600)
                cuts = {-guard, guard}
                for a in times[lo:hi]:
                    # Selection and environmental membership have no other
                    # discontinuities. Intrinsic eligibility stays fixed.
                    boundaries = [t - a - 1200, t - a - 600,
                                  begin - (a - 1800)]
                    if stop is not None:
                        boundaries.append(stop - (a + 600))
                    for s in sonar:
                        boundaries.extend((s - (a + 600),
                                           s + 36600 - (a - 1800)))
                    cuts.update(x for x in boundaries if -guard <= x <= guard)
                cuts = sorted(cuts)
                probes = [2 * x for x in cuts]
                probes.extend(x + y for x, y in zip(cuts, cuts[1:]))
                anchors = set()
                every = True
                for shift2 in probes:
                    anchor = select(a_tag, t, shift2)
                    if anchor is not None:
                        both.add(key)
                    if anchor is None or not opposing(anchor):
                        every = False
                    else:
                        anchors.add(anchor)
                if anchors:
                    possible[key] = anchors
                if every:
                    always.add(key)
                    if len(anchors) == 1:
                        stable[key] = next(iter(anchors))
    return nominal, possible, always, stable, recipient, both


def _self_test():
    def row(heading=0, **updates):
        result = dict(least_depth_m='101', pitch_deg='60', heading_deg=str(heading),
                      usable='care', session='Baseline', sonar='no')
        result.update(updates)
        return result

    assert _delta(360, 0) == 0 and _delta(180, 0) == -180
    assert _opposes(15, -150) and not _opposes(14.999, -20)
    assert not _eligible(row(least_depth_m='100'))
    assert not _eligible(row(pitch_deg=''))
    assert not _eligible(row(heading_deg='nan'))
    data = {'A': {t: row(40) for t in range(0, 5401, 600)},
            'B': {t: row(0) for t in range(0, 5401, 600)}, 'X': {}}
    data['B'][0] = row(-40)
    group = ('1970-01-01', ('A', 'B'), ('X',), '00:00:00', 130)
    key = ('A', 'B', 2400)
    nominal, possible, always, stable, recipient, both = audit(data, group)
    assert key in recipient and key in both
    assert key not in nominal  # Guard selects incomplete earlier history.
    assert possible[key] == {1800} and key not in always and key not in stable
    # With zero uncertainty the left boundary and stable anchor are included.
    zero = audit(data, (*group[:-1], 0))
    assert zero[0][key] == 1800 and zero[3][key] == 1800 and key in zero[2]
    # An extra tag controls environmental stop; exact end contact is allowed.
    data['X'][3000] = row(session='Exposure')
    assert key in audit(data, (*group[:-1], 0))[4]
    data['X'] = {2999: row(session='Exposure')}
    assert key not in audit(data, group)[4]
    data['X'] = {3000: row(sonar='yes')}
    assert key in audit(data, (*group[:-1], 0))[4]
    data['X'] = {2999: row(sonar='yes')}
    assert key not in audit(data, group)[4]
    # No fallback to a previous eligible A minute after a selected failure.
    data['X'] = {}
    data['A'][1800] = row(usable='no')
    assert key not in audit(data, (*group[:-1], 0))[1]
    # Every-shift opposition can retain a key while its anchor changes.
    data = {'A': {t: row(40) for t in range(0, 9001, 600)},
            'B': {t: row(0) for t in range(0, 9001, 600)}, 'X': {}}
    data['B'][3600] = row(-40)
    key = ('A', 'B', 6000)
    wide = audit(data, (*group[:-1], 1500))
    assert key in wide[2] and key not in wide[3]
    # Independent uniform half-tenth scan checks discontinuity enumeration.
    anchors = set()
    for shift2 in range(-3000, 3001):
        selected = [a for a in data['A']
                    if 2 * (6000 - a - 1200) < shift2 <= 2 * (6000 - a - 600)]
        assert len(selected) == 1
        anchors.add(selected[0])
    assert wide[1][key] == anchors
    # Stop preceding the declared begin still closes the experiment.
    data['X'] = {-1: row(session='Exposure')}
    assert not audit(data, group)[4]
    print('fl39-check: synthetic self-test passed')


if __name__ == '__main__':
    _self_test()
