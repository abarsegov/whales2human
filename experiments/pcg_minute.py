"""Trace the one order-dependent decision. No new screen is selected here."""
import csv
import gzip
from pathlib import Path
import sys

import numpy as np


def hits(p, q, s):
    # Same lower-endpoint convention and first maximizing slope as one_delay.
    dp, dq = np.where(abs(q[None,:]-p[:,None]) < 8)
    best, edge, distinct = 0, 0, 0
    for rate in np.arange(-5, 6)*.0003:
        d = q[dq]-p[dp]-rate*(p[dp]-s)
        offsets = np.sort(d)
        sizes = offsets.searchsorted(offsets+.02)-np.arange(len(d))
        if len(d) and sizes.max() > best:
            best = int(sizes.max())
            start = offsets[sizes.argmax()]
            peers = q[dq[(d >= start) & (d < start+.02)]]
            assert len(peers) == best
            edge = int(((peers < s) | (peers >= s+60)).sum())
            distinct = len(set(peers))
    return best, edge, distinct


def trace(base):
    sys.path.insert(0, str(base.resolve()))
    import shared_clicks as author
    raw = {2:[], 1:[]}
    with gzip.open(base/"gate/clicks-BACNH-08.csv.gz", "rt", newline="") as fp:
        for row in csv.DictReader(fp):
            i = int(row["track"])
            if row["stretch"] == "20240821T020000" and i in raw:
                assert row["what"] == "kept"
                raw[i].append(float(row["second"]))
    a, b = (author.once(np.array(raw[i])) for i in (2,1))
    print("BACNH 20240821T020000. Order, minute start (s), sizes, denominator, matches, padded matches, distinct partners, unpadded maximum")
    for label, x, y in (("2-1",a,b),("1-2",b,a)):
        rows = []
        for s in np.arange(max(x[0],y[0]), min(x[-1],y[-1]), 60.):
            p = x[(x >= s) & (x < s+60)]
            q = y[(y >= s) & (y < s+60)]
            n = min(len(p),len(q))
            if n < 12:
                continue
            full = y[(y >= s-8) & (y < s+68)]
            m, edge, unique = hits(p, full, s)
            narrow = hits(p, q, s)[0]
            print(label, f"{s:.3f}", len(p), len(q), n, m, edge, unique, narrow)
            rows.append(m/n)
        assert np.array_equal(rows, author.one_delay(x,y)[:,0])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    trace(Path(sys.argv[1]))
