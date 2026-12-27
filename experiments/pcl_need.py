"""Conditional limits on the extent of the possible repeat contribution."""
import csv
import gzip
import hashlib
import heapq
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace_leverage as P


DIGESTS = [
    "137a1b0b339c674f8a7733fdbbc9bed81bed6d13d67d86acf0f1a1e3d503bc17",
    "02727e59ee93cc24017cbf80cf587b04a7a8585e10cfbf26eacf935684ee15b3",
    "2168cf13e9c3354770f3b3ce8df8482ceef891e0de8589cfe9d0670cf52534c7",
    "ab022a2e51dcbcec93368ad62f5534de7c08957a7bc21ea6b362eaf198f4fa92",
]


def main(path):
    t = P.Trains(path)
    with gzip.open(path, "rt", encoding="utf8") as stream:
        files = [r["file"] for r in csv.DictReader(stream)]
    cls = t.cls(t.near)
    near = np.bincount(cls)
    far = t.hist(t.window(120, 720)).sum(0)
    use = t.gap(t.near) >= .15
    assert np.array_equal(use, cls >= 2)
    u, d = t.terms(t.A())
    A = u.sum()/d.sum()
    signal = np.zeros(len(cls))
    signal[use] = u
    print("A", P.f(A, 9), "pairs", len(d))
    for ix, (name, proxy) in enumerate(zip(P.REFS, t.refs)):
        _, q = P.fractions(near, far, t.hist(proxy).sum(0))
        quota = np.floor(near*q).astype(int)
        select = np.zeros(len(d), bool)
        check = []
        for k in range(2, 5):
            indices = np.flatnonzero(cls[use] == k)
            take = int(quota[k])
            top = indices[np.argsort(-d[indices])[:take]]
            select[top] = True
            check.extend(heapq.nlargest(take, d[indices].tolist()))
        H = d[select].sum()/d.sum()
        assert abs(H - math.fsum(check)/math.fsum(d)) < 1e-12
        print(name, "repeats", select.sum(), "maximum_d_share necessary_repeat",
              P.f([H, A/H], 9))
        for cap in (.38, .67):
            bound = min(A, (A-H*cap)/(1-H))
            assert abs(H*cap + (1-H)*bound - A) < 1e-12
            print("if_at_most", cap, "remaining_at_least", P.f(max(-1, bound), 9))
        for j, (goal, trial) in enumerate([("blind", 0), ("pace", 14)]):
            labels, gap = P.partition(t, files, t.near, cls, signal, quota, trial, goal)
            digest = hashlib.sha256(labels.astype("<i8").tobytes()).hexdigest()
            assert digest == DIGESTS[2*ix + j] and not gap.any()
            i, j2 = t.A()
            same = labels[i] == labels[j2]
            share = d[same].sum()/d.sum()
            S = u[same].sum()/d[same].sum()
            O = u[~same].sum()/d[~same].sum()
            assert abs(share*S+(1-share)*O-A) < 1e-12
            assert share <= H + 1e-12 and (O > 0 or S >= A/H)
            print(goal, "d_share repeat remaining", P.f([share, S, O], 9))
    print("Sorted and heap totals, four partition digests and ratio identities agree.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
