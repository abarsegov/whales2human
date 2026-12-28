"""How often would split.py find the 45 degrees of 2024 again at Clayoquot Slope, and how often would it find them where there is nothing?

    python3 angle_power.py TABLE.csv.gz

Runs of dates of 2024 drawn again, judged by the rule of plan.md: held if the whole 95% interval of the difference lies above 0, turned round if below.
Nothing: whales near and far are as alike as each other. For that the pairs of whales swap their angles with other pairs, all recordings of two whales together."""
import sys

import numpy as np

import beyond  # noqa: F401  finds ../pacific-boxes
import split
import together as T
from together import far


def main(path, tries=400, reps=1000):
    files = {k: v for k, v in T.read(path).items() if k[1].startswith("CQSH")}
    near, away = (split.half(files, lambda day, a, first=first: (a < 45) == first) for first in (True, False))
    P = []                                                                   # product, near or not, the two whales, run of dates
    for k, (a, b) in enumerate(zip(near, away)):
        for i, (x, y) in enumerate(zip(a[0], b[0])):
            P.append((x + y, x != 0, *sorted((a[1][i], a[2][i])), k))
    P = np.array(P, float)
    run = P[:, 4].astype(int)
    two = np.unique(P[:, 2:], axis=0, return_inverse=True)[1].ravel()
    share = np.array([P[two == t, 1].mean() for t in range(two.max() + 1)])
    rng = np.random.default_rng(1)

    of = [np.flatnonzero(run == k) for k in range(run.max() + 1)]

    def table(rows, at, n, label):
        """sum and sum of sizes of the products, near and farther, for each of n runs of dates"""
        return np.array([np.bincount(at[label == h], f(P[rows[label == h], 0]), n) for h in (True, False) for f in (np.array, abs)])

    def interval(q):
        d = rng.integers(q.shape[1], size=(reps, q.shape[1]))
        with np.errstate(invalid="ignore", divide="ignore"):
            n1, m1, n2, m2 = (q[i][d].sum(1) for i in range(4))
            return np.nanpercentile(n1 / m1 - n2 / m2, [2.5, 97.5])

    n1, m1, n2, m2 = table(np.arange(len(P)), run, run.max() + 1, P[:, 1] > 0).sum(1)
    print(f"2024: {len(P)} pairs, {two.max() + 1} of two whales, {run.max() + 1} runs of dates. Up to 45 degrees {n1 / m1:+.2f}, farther {n2 / m2:+.2f}")
    for n in (16, 32, 48, 64):
        for world in ("as in 2024", "half of 2024", "nothing"):
            got = []
            for _ in range(tries):
                d = rng.integers(len(of), size=n)
                rows, at = np.concatenate([of[k] for k in d]), np.repeat(np.arange(n), [len(of[k]) for k in d])
                name = np.unique(np.c_[at, two[rows]], axis=0, return_inverse=True, return_index=True)
                swapped = rng.permutation(share[two[rows]][name[1]])[name[2].ravel()] > 0.5       # anew in every try, so that nothing is left of 2024
                keep = {"as in 2024": np.ones(n, bool), "half of 2024": rng.random(n) < 0.5, "nothing": np.zeros(n, bool)}[world][at]
                got.append(interval(table(rows, at, n, np.where(keep, P[rows, 1] > 0, swapped))))
            lo, hi = np.array(got).T
            print(f"  {n:2d} runs of dates, {world:12s} held {(lo > 0).mean():4.0%}   turned round {(hi < 0).mean():4.0%}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
