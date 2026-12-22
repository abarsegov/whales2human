"""Independent reconstruction of the frozen transfer panel and donor forecasts."""

from collections import Counter, defaultdict
from statistics import median


def verify(calls, train, targets, forecasts):
    days = defaultdict(list)
    for c in calls:
        days[c.day].append(c)
    expected = {}
    for day in days.values():
        tags = Counter(c.tag for c in day if c.role == 1)
        if not tags:
            continue
        tag = min(tags, key=lambda t: (-tags[t], t))
        others = [c for c in day if c.tag != tag]
        chosen = [c for c in day if c.tag == tag]
        excluded = {b.row for b in chosen if b.role == 1 and any(
            len(b.gaps) == len(c.gaps) and all(abs(x-y) < 2000 for x, y in zip(b.gaps, c.gaps))
            for c in others)}
        recs = defaultdict(list)
        for c in chosen:
            recs[c.rec].append(c)
        for rec in recs.values():
            marks = sorted((t, c.row, c) for c in rec for t in c.clicks)
            for b in rec:
                if b.role != 1 or b.row in excluded:
                    continue
                for k, p in enumerate(b.gaps, 2):
                    if not 80_000 <= p <= 400_000:
                        continue
                    t = b.clicks[k-1]
                    window = [(s-t, c) for s, _, c in marks
                              if t-2000 <= s <= t+0.75*p and (s != t or c != b)]
                    if any(c == b for _, c in window):
                        continue
                    if any((x >= 0 and c.role == 1) or (abs(x) <= 2000 and c.role != 1)
                           for x, c in window):
                        continue
                    incoming = [(x, c) for x, c in window if x > 0 and c.role > 1]
                    if len(incoming) != 1 or incoming[0][0] < p/4:
                        continue
                    x, a = incoming[0]
                    activity = sum(t-2_000_000 <= c.clicks[0] < t for c in rec)
                    activity -= int(b.clicks[0] >= t-2_000_000)
                    key = (b.day, b.rec, b.row, k)
                    assert key not in expected
                    expected[key] = (b, a, p, b.gaps[k-3] if k > 2 else 0,
                                     b.gaps[k-1] if k <= len(b.gaps) else None,
                                     x, min(5, activity), not others)
                    break
    seen = set()
    forecastable = set()
    for g in targets:
        key = (g.b.day, g.b.rec, g.b.row, g.k)
        assert key in expected and key not in seen
        seen.add(key)
        b, a, p, previous, y, x, activity, single = expected[key]
        assert (g.b, g.a, g.p, g.previous, g.y, g.x, g.activity, g.single) == (
            b, a, p, previous, y, x, activity, single)
        assert g.b.clicks == b.clicks and g.a.clicks == a.clicks
        donors = sorted((h for h in train.get(g.k, ()) if h.b.day != b.day),
                        key=lambda h: (abs(p-h.p) + 0.5*abs(previous-h.previous)
                                       + 10_000*abs(activity-h.activity), h.b.row))[:15]
        if len(donors) < 5:
            assert g not in forecasts
            continue
        forecastable.add(g)
        bound = lambda value: min(500_000, max(0.75*p+1, value))
        base = bound(median(h.y for h in donors))
        assert g in forecasts
        assert forecasts[g]['history'] == base
        assert forecasts[g]['midpoint'] == bound(base + (2*(x/p)*p-base)/4)
    assert seen == set(expected)
    assert set(forecasts) == forecastable
    return len(targets)
