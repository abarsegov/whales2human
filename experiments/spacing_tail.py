"""N91. A reference sensitivity calculation on the R66 equal-pair counts."""
from fractions import Fraction
from pathlib import Path
import runpy

import numpy as np


def audit():
    reader = runpy.run_path(str(Path(__file__).with_name("spacing_neighbors.py")))
    rows = reader["read"]()
    hist = reader["tables"](rows, balanced=False)[0].sum(axis=1)
    assert np.all(hist == hist.astype(int))
    near, days, same = hist.astype(int).tolist()
    assert tuple(map(sum, (near, days, same))) == (7298, 249295, 452)
    print("gap upper edges in microseconds", *reader["CUTS"], "end")
    for label, counts in zip(("near", "days", "same"), (near, days, same)):
        print(label, *counts, "total", sum(counts))

    def below(a, k):
        return Fraction(sum(a[:k]), sum(a))

    def fit(k, last):
        s = same[:last] + [0]*(len(same)-last)
        r = (below(near, k)-below(days, k))/(below(s, k)-below(days, k))
        chosen = r * (1-below(s, 3))/(1-below(near, 3))
        p = reader["rates"](np.array([near, days, s], dtype=float))
        v = reader["estimate"](p, k)
        assert max(abs(float(q)-z) for q, z in zip((r, chosen), v)) < 1e-11
        # A fitted cumulative proportion alone need not work in each bin.
        feasible = all(0 <= r <= 1 and r*Fraction(w, sum(s)) <= Fraction(n, sum(near))
                       for w, n in zip(s, near))
        print("%4d %7s %3d/%3d %10.5f %10.5f %s" %
              (reader["CUTS"][k-1], {8:"all", 4:"<300", 5:"<600"}[last],
               sum(s[3:]), sum(s), 100*r, 100*chosen, feasible))
    print("fit-us  S-kept S-tail/N  overall-% selected-% nonnegative-residual")
    for k in range(1, 8):
        fit(k, 8)
    for last in (4, 5):
        for k in (1, 3):
            fit(k, last)
    print("Exact fractions and array estimates agree to 1e-11.")


if __name__ == "__main__":
    audit()
