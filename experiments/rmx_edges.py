"""Post-score accounting only. Reconcile RMX-01 edges to RMX-02 eligible starts."""
from fractions import Fraction as F
from collections import defaultdict
import sys

import gqa_benchmark as base
from role_mixture import GROUPS
from rmx_forecast import HALF, key, panel


def report(path):
    selected = set(sum(GROUPS.values(), ()))
    rows = defaultdict(list)
    for tag, block in base.read(path):
        n = len(block)
        if n < 2:
            continue
        b = sum(int(v) for t, v in block)
        expected = F(2*b*(n-b), n*(n-1))
        for (t, v), (s, w) in zip(block, block[1:]):
            label = "unknown_date" if tag not in selected else "by_cutoff" if s-t <= HALF else "eligible"
            rows[label].append((int(v), int(w), expected))
    d = panel(path)
    n0, n1, ends = map(int, key(d))
    assert n0+n1 == len(rows["eligible"])
    assert n1 == sum(y for x, y, p in rows["eligible"])
    assert sum(x != y for x, y, p in rows["eligible"]) == int(
        ((d.target != d.credit) & (d.target != 2)).sum())
    combined = sum(rows.values(), [])
    assert len(combined) == 2667 and sum(x != y for x, y, p in combined) == 1278
    print("partition edges observed expected excess under original block margins")
    for name, cases in list(sorted(rows.items()))+[("total", combined)]:
        obs = sum(x != y for x, y, p in cases)
        exp = sum(p for x, y, p in cases)
        print(name, len(cases), obs, "%.6f %.6f" % (exp, obs-exp))
    print("eligible edges plus scored block ends", n0+n1, ends, len(d.tag))
    print("PASS assignment to the original catalogue and forecast denominators")


if __name__ == "__main__":
    report(sys.argv[1])
