"""DPL verification. Reconstruct each decision using a clipped event prefix only."""
import math
import sys
from collections import Counter
from decimal import Decimal as D, getcontext
from fractions import Fraction as F

import numpy as np

import dpl_check
from deadline_depth import load, sources, folds


def positive(s):
    if not s.strip():
        return None
    x = D(s)
    return x if x.is_finite() and x > 0 else None


def check(base, folder):
    getcontext().prec = 45
    rows, _ = load(base, folder)
    test = set(folds(rows, [np.isfinite(r.targets[0]) for r in rows]))
    census = Counter()
    for tag, calls, raw, rate, bounds in sources(base, folder):
        fs = D(rate)
        on, stop, skip, faults = bounds
        scheduled, starts, end = [], [], -1
        for i, start, who, first, second in calls:
            if who not in ("0.0", "1.0"):
                continue
            u = D(start)
            starts.append((u, i, who))
            g = positive(first)
            if who == "0.0" and g and g <= D(".6"):
                scheduled.append((u+g+g, i, u, g, second))
        seen = {r.line: r for r in rows if r.tag == tag}
        for t, i, u, g, second in sorted(scheduled):
            lo, j = int((u-4)*fs), int(t*fs)
            if t < on+30 or t > stop or t >= skip or lo <= end:
                continue
            if D(lo)/fs < on or j >= len(raw):
                continue
            if any(F(lo)/F(rate) <= b and F(j)/F(rate) >= a for a, b in faults):
                continue
            segment = raw[lo:j+1]
            if not np.isfinite(segment).all():
                continue
            end = int((u+D("4.5"))*fs)
            row = seen.pop(i)
            assert row.issue == F(t) and row.gap == F(g)
            # Only the listed starts up to the current clock and the current
            # row's already released third mark can be presented to the rule.
            prefix = [(x, r) for x, k, r in starts if x <= t and k != i]
            x = [float(segment[-1])]
            for a, b in ((u-4, u-2), (u-2, u), (t-2, t)):
                v, acc = dpl_check.curve(segment[int(a*fs)-lo:int(b*fs)-lo+1], float(fs))
                x.extend([v, abs(v), acc, math.log1p(abs(acc)/.01)])
            x.extend([math.log(float(g)), math.log(float(g))**2])
            for role in ("0.0", "1.0"):
                for width in (2, 10, 60):
                    x.append(math.log1p(sum(w == role and t-s < width for s, w in prefix)))
            assert np.max(np.abs(np.array(x)-row.features)) < 1e-8
            third = positive(second)
            visible = [u+g+third] if third and u+g+third <= t else []
            assert row.bit == bool(visible)
            assert row.early == bool(visible and visible[0] <= t-D(".010"))
            # Classify delayed versus unavailable only after validating the forecast.
            state = "unreadable" if not third else ("later" if third > g else ("on" if third == g else "before"))
            census["all", state] += 1
            if row.day in test:
                census["test", state] += 1
        assert not seen
    for bucket in ("all", "test"):
        print(bucket, "before exactly_on later unreadable",
              *(census[bucket, state] for state in ("before", "on", "later", "unreadable")))
    print("PASS direct decimal admission, all 21 features from clipped pressure and starts, both timers")


if __name__ == "__main__":
    assert __debug__
    check(*sys.argv[1:])
