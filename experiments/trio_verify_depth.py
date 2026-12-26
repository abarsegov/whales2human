"""Enumerate ambiguous outcome runs, independently scoring the two boundaries."""
from itertools import product
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trio_error import Audit, M


def enumerate_runs(a, model, r):
    # Each certain link works for every pair of admissible endpoints.
    # It splits the chain, leaving a few runs for exhaustive search.
    score = np.zeros((12, 2))
    longest = 0
    for ids in a.chains:
        bounds = []
        for i, col in [(i, 0) for i in ids] + [(ids[-1], 1)]:
            fixed = model == "mixed" and np.isfinite(a.c[i, col])
            depth = a.c[i, col] if fixed else a.z[i, col]
            gap = abs(round((a.b[i,col]-depth)*M))
            change = 0 if fixed else (1+(model == "both"))*r*10000
            bounds.append((max(0, gap-change), gap+change))
        start = None
        for j in range(len(ids)+1):
            if j < len(ids):
                left, right = bounds[j:j+2]
                if left[0] >= right[1]+10*M:
                    y = 1
                elif left[1] < right[0]+10*M:
                    y = 0
                else:
                    if start is None:
                        start = j
                    continue
                score += a.obj[ids[j], y, :, None]
            if start is None:
                continue
            longest = max(longest, j-start)
            options = []
            for path in product((0, 1), repeat=j-start):
                # A reachable interval is either closed or open on the left.
                # Only its infimum matters for the strict non-closure inequality.
                lower, upper = bounds[start]
                for i, bit in enumerate(path, start):
                    l, h = bounds[i+1]
                    if bit:
                        lower, upper = l, min(h, upper-10*M)
                        if lower > upper:
                            break
                    else:
                        cut = lower-10*M
                        if h <= cut:
                            break
                        lower, upper = max(cut, l), h
                else:
                    options.append(sum(a.obj[ids[i], bit] for i, bit in enumerate(path, start)))
            score += np.column_stack([np.min(options, axis=0), np.max(options, axis=0)])
            start = None
    score = score.reshape(3, 4, 2)
    for row, mask in zip(score, a.sub):
        row[2:] /= mask.sum()
    return score, longest


if __name__ == "__main__":
    from argparse import Namespace
    csv, source, pdf = map(Path, sys.argv[1:])
    audit = Audit(Namespace(csv=csv, source=source, pdf=pdf))
    for model, extra in (("mixed", []), ("plot", [818, 819]), ("both", [409, 410, 741, 742])):
        largest, count = 0, 0
        for r in [0, 110, 200, 1000]+extra:
            v, n = enumerate_runs(audit, model, r)
            assert np.allclose(v, audit.score(model, r), atol=1e-12, rtol=0)
            largest = max(largest, n)
            count += 1
        print(model, "matching radii", count, "longest ambiguous run", largest)
