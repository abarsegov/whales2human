"""Restrict the repeated #1033 comparison to the level band in the PR summary."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_alarms as a


def exact(pp, group):
    strata = sorted(set(getattr(p, group) for p in pp))
    counts = []
    for s in strata:
        part = [p for p in pp if getattr(p, group) == s]
        counts.append((sum(p.a.level_db < p.b.level_db for p in part), len(part)))
    k = len(counts)
    freq = Counter({(0, 0): 1})
    for _ in strata:
        after = Counter()
        for (a0, n0), num in freq.items():
            for yes, total in counts:
                after[a0+yes, n0+total] += num
        freq = after
    assert sum(freq.values()) == k**k
    assert sum(n*m for (_, n), m in freq.items()) == k**k*len(pp)
    assert sum(x*m for (x, _), m in freq.items()) == k**k*sum(p.dl_db > 0 for p in pp)
    dist = Counter()
    for (yes, total), num in freq.items():
        dist[Fraction(yes, total)] += num
    bounds = []
    running = 0
    for val, num in sorted(dist.items()):
        running += num
        while len(bounds) < 2 and 40*running >= (1, 39)[len(bounds)]*k**k:
            bounds.append(float(val))
    return k, bounds


def run(root, r):
    links = a.audit(root, r)
    _, pairs = a.roster(root, r)
    for p in pairs:
        p.coarse = links[p.stem]
    for ceiling in (float("inf"), 18.):
        main, ctrl = ([p for p in pairs if p.window == w and 6 <= abs(p.dl_db) <= ceiling]
                      for w in ("join", "ctrl"))
        assert (len(main), len(ctrl)) == ((69, 207) if ceiling == 18 else (71, 223))
        for group in ("cluster", "date_cl", "coarse"):
            stats = r.cluster_inference(main, ctrl, cluster_attr=group)
            k, interval = exact(main, group)
            assert k == stats["active_clusters"]
            for x, col in [(main, "n_ql"), (ctrl, "ctrl_ql")]:
                assert sum(p.a.level_db < p.b.level_db for p in x) == stats[col]
            low, high = stats["ci_p"]
            supported = len(main) >= 30 and k >= 5
            print(ceiling, group, "K", k, "main ctrl", stats["n_ql"], len(main),
                  stats["ctrl_ql"], len(ctrl), "p delta CI exact LOCO", *(round(float(x), 6)
                  for x in (stats["p_ql"], stats["delta_p"], low, high, *interval, *stats["loco_p_range"])),
                  "plan", supported and max(high, interval[1]) < .60, "summary",
                  supported and stats["p_ql"] < .55 and max(high, interval[1]) <= .58,
                  "original", stats["verdict"], flush=True)


if __name__ == "__main__":
    src, root, tag = map(Path, sys.argv[1:])
    r, _ = a.modules(src, tag)
    run(root, r)
