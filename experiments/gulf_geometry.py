"""Conditional range audit on the fixed, previously examined table. No score or direction."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from range_check import minimum

SHA = '6820c3f0ce14d4a1d49f2955c927fb591631889a3eb1f2bdc7e4483a710a0d8b'
SITES = {'AEON2-507', 'AEON2ECS-507', 'AE22023-705', 'AEON4-504', 'AEON4JOB-929'}
INF = math.inf


@dataclass(frozen=True)
class Track:
    row: int
    site: str
    name: str
    h: float
    sec: float
    bearing: float
    point: float
    interval: tuple
    sure: bool

    def cap(self):
        low, high = self.interval
        return low, self.point if high == INF else high


def read(path):
    raw = Path(path).read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('Only the known 26 December table is eligible')
    tracks = []
    keys = set()
    for i, r in enumerate(csv.DictReader(raw.decode().splitlines()), 2):
        if r['recorder'] not in SITES or not (r['turn_deg_min'] and r['bearing'] and r['distance']):
            continue
        d = float(r['distance'])
        if not d:
            continue
        k = r['recorder'], r['recording'], r['whale']
        assert k not in keys
        keys.add(k)
        stamp = datetime.strptime(k[1], '%Y%m%dT%H%M%SZ')
        seconds = (stamp - datetime(2020, 1, 1)).total_seconds()
        mid = (float(r['from']) + float(r['to'])) / 2
        h = (seconds - stamp.second) / 3600 + mid / 60
        bounds = float(r['low'] or d), float(r['high'] or INF)
        assert 0 < bounds[0] <= d <= bounds[1]
        tracks.append(Track(i, k[0], k[1], h, seconds + 60*mid, float(r['bearing']),
                            d, bounds, r['sure'] == 'yes'))
    return tracks


def gap(t, u):
    return abs((t.bearing - u.bearing + 180) % 360 - 180)


def candidates(tracks, precise=False):
    groups = defaultdict(list)
    time = (lambda t: t.sec) if precise else (lambda t: t.h)
    unit = 3600 if precise else 1
    for t in tracks:
        groups[t.site].append(t)
    for group in groups.values():
        items = sorted(group, key=time)
        for a, b in combinations(items, 2):
            if (time(a)+.2*unit <= time(b) < time(a)+1.5*unit and
                    a.name != b.name and gap(a, b) >= 12):
                yield (a, b), (time(b) - time(a)) * 7200 / unit


def grid(a, b):
    x = np.linspace(*a.cap(), 41)[:, None]
    y = np.linspace(*b.cap(), 41)
    z = x*x + y*y - 2*x*y*np.cos(np.deg2rad(gap(a, b)))
    return math.sqrt(max(0., z.min()))


def exact(a, b, angle):
    # At an optimum at least one radius is at its lower limit, by uniform contraction.
    c = math.cos(math.radians(angle))
    def project(x, bounds):
        return min(bounds[1], max(bounds[0], x*c))
    def value(x, y):
        return math.hypot(x-y, 2*math.sqrt(x*y)*math.sin(math.radians(angle/2))), x, y
    return min(value(a[0], project(a[0], b)), value(project(b[0], a), b[0]))


def compare(pairs):
    accepted = {}
    max_gap = 0.
    moved = Counter()
    wide = Counter()
    for (a, b), reach in pairs.items():
        theta = gap(a, b)
        old = grid(a, b)
        cap = exact(a.cap(), b.cap(), theta)[0]
        real, x, y = exact(a.interval, b.interval, theta)
        assert old + 1e-6 >= cap >= real - 1e-6
        for l, r, val in [(a.cap(), b.cap(), cap), (a.interval, b.interval, real)]:
            assert abs(minimum(l, r, theta) - val) <= 1e-5
        max_gap = max(max_gap, old-cap)
        if old <= reach:
            continue
        accepted[a, b] = reach
        wide['missing high'] += int(INF in (a.interval[1], b.interval[1]))
        wide['cap affected minimum'] += int(cap > real + 1e-6)
        if real <= reach:
            why = 'grid' if cap <= reach else 'missing high'
            moved[why] += 1
            if moved[why] <= 2:
                print(why, a.row, b.row, 'grid cap exact reach radii', *np.round([old, cap, real, reach, x, y], 3))
    print('candidate count, max grid excess m', len(pairs), round(max_gap, 6))
    print('within selection', dict(wide), 'lost to grid / missing high', moved['grid'], moved['missing high'])
    return accepted


def basic():
    tracks = read(sys.argv[1])
    pairs = dict(candidates(tracks))
    chosen = {p: limit for p, limit in pairs.items() if grid(*p) > limit}
    gate = (len(tracks), len(chosen), len({t for p in chosen for t in p}),
            len({a.name[:8] for a, b in chosen}))
    print('tracks selected tracks-in-pairs dates', *gate)
    if gate != (2117, 925, 797, 67):
        raise ValueError('stop, parent mismatch')
    assert compare(pairs) == chosen
    return tracks, pairs, chosen


def possible(a, b, reach, angle):
    """Closed interval of radii on a allowed to meet b. None if infeasible."""
    c = math.cos(math.radians(angle))
    allowed = b.interval

    def ok(x):
        return exact((x, x), allowed, angle)[0] <= reach

    peak = max(0., c * allowed[0])
    if not ok(peak):
        return None
    roots = []
    for outside in [0., 10*reach + 1]:  # at least 12 degrees; x <= reach / sin(12 deg)
        if ok(outside):
            assert outside == 0
            roots.append(0.)
            continue
        inside = peak
        for _ in range(64):
            mid = .5 * (inside + outside)
            if ok(mid):
                inside = mid
            else:
                outside = mid
        roots.append(inside)
    return tuple(roots)


def factor(a, zone):
    if zone is None:
        return INF
    lo, hi = zone
    return max(1., a.interval[0] / hi, lo / a.interval[1])


def sensitivities(chosen):
    valid = {}
    flags = Counter()
    feasible = defaultdict(list)
    margins = []
    for (a, b), limit in chosen.items():
        theta = gap(a, b)
        dist = exact(a.interval, b.interval, theta)[0]
        if dist <= limit:
            print('not excluded by reported ranges, lines', a.row, b.row)
            continue
        valid[a, b] = limit
        flags['uniform factor 0.9'] += int(.9 * dist <= limit)
        flags['gap narrowed 1 degree'] += int(exact(a.interval, b.interval, theta-1)[0] <= limit)
        flags['stamp reach only'] += int(dist <= abs(b.sec - a.sec) * 2)
        for u, v in [(a, b), (b, a)]:
            zone = possible(u, v, limit, theta)
            if zone is not None:
                feasible[u.row].append(zone)
                margins.append((factor(u, zone), u.row, v.row, u, v, limit, zone))
    print('after exact bounds', len(valid), 'additional losses individually', dict(flags))
    for name, subset in [
            ('all remaining', list(valid)),
            ('both sure', [(a, b) for a, b in valid if a.sure and b.sure]),
            ('both estimates <=4600', [(a, b) for a, b in valid if max(a.point, b.point) <= 4600])]:
        print(name, len(subset), 'factor, either side / both alternatives independently')
        for f in (1.1, 1.2, INF):
            lost = []
            for a, b in subset:
                outcomes = []
                for u, v in [(a, b), (b, a)]:
                    expanded = u.interval[0]/f, u.interval[1]*f
                    m = exact(expanded, v.interval, gap(a, b))[0]
                    ok = m <= valid[a, b]
                    if name == 'all remaining':
                        zone = possible(u, v, valid[a, b], gap(a, b))
                        assert ok == (zone is not None and factor(u, zone) <= f)
                    outcomes.append(ok)
                lost.append(sum(outcomes))
            print(f, sum(x > 0 for x in lost), sum(x == 2 for x in lost))
    # A single replacement radius per track. A maximum occurs at a left endpoint.
    count, row, x = min((-sum(l <= p <= h for l, h in zones), k, p)
                        for k, zones in feasible.items() for p, _ in zones)
    print('one common bad radius, number compatible / line / m', -count, row, round(x, 6))
    high = min(h for l, h in feasible[row] if l <= x <= h)
    witness = (x + high) / 2
    assert witness > 0 and sum(l <= witness <= h for l, h in feasible[row]) == -count
    print('same maximum, positive radius m', round(witness, 6))
    f, _, _, u, v, limit, zone = min(margins)
    x = min(max(u.point, zone[0]), zone[1])
    dist, _, y = exact((x, x), v.interval, gap(u, v))
    assert dist <= limit + 1e-6
    print('smallest factor, affected line / other line, original interval, witness radii and reach',
          round(f, 9), u.row, v.row, u.interval, round(x, 6), round(y, 6), round(limit, 6))


def stamps(tracks, pairs, chosen):
    alt = dict(candidates(tracks, True))
    def membership(data, fixed):
        return {(a, b) for (a, b), r in data.items() if
                (exact(a.interval, b.interval, gap(a, b))[0] if fixed else grid(a, b)) > r}
    print('stamp seconds, candidates removed added', len(pairs.keys()-alt.keys()), len(alt.keys()-pairs.keys()))
    for fixed in [False, True]:
        base = membership(pairs, fixed)
        if not fixed:
            assert base == set(chosen)
        other = membership(alt, fixed)
        print('exact', fixed, 'counts, lost via support/reach, gained via support/reach',
              len(base), len(other), len(base-alt.keys()), len((base-other) & alt.keys()),
              len(other-pairs.keys()), len((other-base) & pairs.keys()))


def example():
    # A finite grid may overstate the continuous minimum even with all bounds supplied.
    a = Track(0, '', '', 0, 0, 0, 9000, (9000., 9000.), False)
    b = Track(1, '', '', 0, 0, 30, 8000, (1000., 41000.), False)
    d = exact(a.interval, b.interval, 30)[0]
    assert d < 4502 < grid(a, b)
    print('synthetic 30 degrees, grid / exact / reach', round(grid(a, b), 3), round(d, 3), 4502)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation enabled')
    tracks, pairs, chosen = basic()
    sensitivities(chosen)
    stamps(tracks, pairs, chosen)
    example()
