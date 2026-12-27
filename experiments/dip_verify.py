"""Independent scalar pressure check for the fixed DP090-01 contrasts."""

import math


def verify(a, b, t):
    """Return first B crossings and screened residual peaks at fixed phases."""
    def value(x, i):
        if i < 0 or i >= len(x):
            return None
        v = float(x[i])
        return v if math.isfinite(v) else None

    def reference(i, kind):
        offset = 14500 if kind == "whole" else 14497
        x = value(a, i + offset)
        if x is None or kind != "linear":
            return x
        y = value(a, i + offset + 1)
        return None if y is None else x * 0.8 + y * 0.2

    def check(baseline, ticks):
        base_b = value(b, baseline)
        j = None
        run = []
        previous = base_b
        for i in ticks:
            current = value(b, i)
            if current is None:
                return {"j": j, "linear": None, "nearest": None, "whole": None}
            if j is None:
                if previous is not None and previous < 10 <= current:
                    j = i
                    run.append(i)
            elif current >= 10:
                run.append(i)
            previous = current
            if j is not None and current < 10:
                break
        result = {"j": j, "linear": None, "nearest": None, "whole": None}
        if base_b is None or base_b >= 10 or j is None:
            return result
        # The A screen covers the entire bin, including after the B run ends.
        for kind in ("linear", "nearest", "whole"):
            base_a = reference(baseline, kind)
            if base_a is None or base_a >= 10:
                continue
            refs = [reference(i, kind) for i in ticks]
            if any(v is None or v >= 20 for v in refs):
                continue
            peak = None
            for i in run:
                av = reference(i, kind)
                bv = value(b, i)
                residual = bv - max(0.0, av - base_a)
                peak = residual if peak is None else max(peak, residual)
            result[kind] = peak
        return result

    rows = []
    for phase in range(10):
        baseline = (t - 1) * 10 + phase
        ticks = [t * 10 + phase + 10 * k for k in range(10)]
        rows.append(check(baseline, ticks))
    rows.append(check((t - 1) * 10, list(range(t * 10, t * 10 + 100))))
    return rows
