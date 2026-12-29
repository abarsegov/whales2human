"""Reproduce both published feasibility counts before evaluating the new rule."""
import sys
from collections import Counter
from inputs import data, off, pressure, screen


def reference(bundle):
    paths, dates, rows, _ = bundle
    out = [Counter(), Counter()]
    for tag in sorted(rows):
        stream = sorted(rows[tag], key=lambda x: (x.start, x.end))
        rec = pressure(paths[tag])
        for isolate, counts in zip((True, False), out):
            last = -float("inf")
            for x in stream:
                if not x.other:
                    continue
                counts["raw"] += 1
                t = x.end
                if off(tag, t):
                    counts["off"] += 1
                    continue
                if isolate and any(t - 30 < y.end < t or t < y.start <= t + 30 for y in stream):
                    counts["near"] += 1
                    continue
                if t - last < 60:
                    counts["spacing"] += 1
                    continue
                last = t
                counts["kept"] += 1
                counts[screen(rec, t, future=True)[0]] += 1
        del rec
    print("verified S19A, 22 S06, #4592. Tag views", len(rows), "dates", len(set(dates.values())))
    for label, c in zip(("isolated", "unrestricted"), out):
        print(label, " ".join(f"{k}={c[k]}" for k in
              "raw off near spacing kept band moved uncovered pass".split()))
    assert out[0] == Counter(raw=2353, off=34, near=2316, kept=3, band=3)
    assert out[1] == Counter(raw=2353, off=34, spacing=2081, kept=238, band=98,
                             moved=120, uncovered=1, **{"pass": 19})


if __name__ == "__main__":
    reference(data(sys.argv[1:]))
