"""6bee55b1. Use the two paths from sign_may.py."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sign_may as m


def design(rows, stop):
    events = []
    for i, a in enumerate(rows):
        if a.role != 0 or isinstance(m.predict(rows, i), str):
            continue
        c = m.outcome(rows, i, stop)
        if not isinstance(c, m.Call):
            continue
        h = tuple(r for r in rows[:i] if r.role == 1 and r.valid and r.change and r.times[2] < a.times[0])[-10:]
        assert h[-1] == rows[i-1] and c.change
        events.append((h, c, 1 if a.change > 0 else -1))
    return events


def readings(x, calls):
    signs = {key: {} for key in ("marked", "peaks", "half", "rail", "wide")}
    counts = Counter()
    for c in calls:
        anchor = 1 if c.change > 0 else -1
        peaks = [m.peak(x, t) for t in c.times[:3]]
        alt = c.change + peaks[0][0]-2*peaks[1][0]+peaks[2][0]
        valid = all(p[1] for p in peaks) and alt != 0
        measured = (1 if alt > 0 else -1) if valid else anchor
        counts.update(calls=1, full_scale=int(any(p[2] for p in peaks)), unavailable=int(not valid),
                      flipped=int(anchor != measured))
        signs["marked"][c] = (anchor,)
        signs["peaks"][c] = (measured,)
        changed = sum(k * (120 if p[2] else 30) for k, p in zip((1, 2, 1), peaks))
        for label, error in [("half", 120), ("rail", changed), ("wide", 480)]:
            signs[label][c] = (-1, 1) if abs(c.change) < error else (anchor,)
            counts[label] += int(abs(c.change) < error)
    return signs, counts


def values(event, signs):
    h, c, a = event
    b = signs[h[-1]]
    y = int(signs[c] != b)
    q = (1+sum(signs[r] != b for r in h))/(len(h)+2)
    d = int(b != a)
    return y, q, d, (q-y)**2-(.9*q+.1*d-y)**2


def add(table, key, low, high):
    if key in table:
        p, q = table[key]
        low, high = min(low, p), max(high, q)
    table[key] = low, high


def curve(events, options):
    # Only signs used again can constrain the next optimization step.
    scopes = [(*h, c) for h, c, _ in events]
    states = {(0, ()): (0., 0.)}
    carried = []
    for i, scope in enumerate(scopes):
        fresh = [r for r in scope if r not in carried]
        future = set().union(*scopes[i+1:])
        retain = [r for r in carried+fresh if r in future]
        new = {}
        for (count, old), (lo, hi) in states.items():
            labels = dict(zip(carried, old))
            for assignments in product(*(options[r] for r in fresh)):
                labels.update(zip(fresh, assignments))
                y, _, _, gain = values(events[i], labels)
                key = count+y, tuple(labels[r] for r in retain)
                add(new, key, lo+gain, hi+gain)
        states, carried = new, retain
    assert not carried
    result = {k: v for (k, s), v in states.items()}
    if sum(len(v)>1 for v in options.values()) <= 13:
        brute = {}
        for sample in product(*options.values()):
            signs = dict(zip(options, sample))
            scores = [values(e, signs) for e in events]
            gain = sum(z[3] for z in scores)
            add(brute, sum(z[0] for z in scores), gain, gain)
        assert brute.keys() == result.keys()
        assert all(np.allclose(v, result[k], atol=1e-12, rtol=0) for k, v in brute.items())
    return result


def combine(left, right):
    out = {}
    for i, (a, b) in left.items():
        for j, (c, d) in right.items():
            add(out, i+j, a+c, b+d)
    return out


def run(pin, root):
    data = m.load(pin, root)
    curves = defaultdict(lambda: defaultdict(lambda: {0: (0., 0.)}))
    count, totals = Counter(), defaultdict(Counter)
    for name, (path, rows) in sorted(data.items()):
        day = name[:5]
        x, hz = sf.read(path, dtype="int16")
        events = design(rows, len(x))
        calls = sorted({r for h, c, _ in events for r in (*h, c)}, key=lambda v: v.row)
        modes, numbers = readings(x, calls)
        totals[day].update(numbers)
        count[day] += len(events)
        old, new = [{r: options[r][0] for r in calls} for options in (modes["marked"], modes["peaks"])]
        for e in events:
            y, q, d, _ = values(e, old)
            v, r, u, _ = values(e, new)
            totals[day].update(Y_changed=int(y != v), q_changed=int(q != r), D_changed=int(d != u))
        for label, options in modes.items():
            path_scores = curve(events, options)
            curves[label][day] = combine(curves[label][day], path_scores)
    assert count == {"sw140": 29, "sw143": 21}
    for day in sorted(count):
        print(day, count[day], "turns", dict(totals[day]))
    for label, by_day in curves.items():
        scores = []
        for day, frontier in sorted(by_day.items()):
            daily = {n: (v/count[day], w/count[day]) for n, (v, w) in frontier.items()}
            scores.append(daily)
            print(label, day, "reversals", min(daily), max(daily), "gain %.9f to %.9f" %
                  (min(v[0] for v in daily.values()), max(v[1] for v in daily.values())))
        joint = combine(*scores)
        lower, upper = min(v[0] for v in joint.values())/2, max(v[1] for v in joint.values())/2
        if label == "marked":
            assert list(joint) == [4] and abs(lower + .00696461) < 1e-8 and lower == upper
        possible = any(i+j >= 10 and min(a, b) > 0 and (a+b)/2 >= .005
                       for i, (_, a) in scores[0].items() for j, (_, b) in scores[1].items())
        print(label, "both dates", "max reversals", max(joint),
              "gain %.9f to %.9f" % (lower, upper), "rescue conditions possible", possible)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
