"""Post-replay stress test, using the release's own pairing, echo and scoring code."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np


def score(g, files, label):
    import runs_needed as runs
    groups = runs.pairs(files)
    cells = np.concatenate([r[0] for r in groups])
    runs.rng = np.random.default_rng(2)
    turned = sum(runs.turned(q, g.REPS) for q in groups)
    print(label, "score", f"{cells.sum()/abs(cells).sum():+.8f}",
          "turns reaching", int(np.sum(turned >= cells.sum()-1e-9)), "of", g.REPS)
    g.score(files)


def run(base):
    sys.path.insert(0, str(base.resolve()))
    import shared_clicks as s
    import together as g
    g.box.use(641)
    files = g.read(base/"tracks-2024.csv.gz")
    times, status = defaultdict(lambda: defaultdict(list)), {}
    for place in s.PLACES:
        for table in sorted((base/"gate").glob(f"clicks-{place}-*.csv.gz")):
            for r in s.get(table.name):
                key = g.name(place, r["stretch"])
                i = int(r["track"])
                assert status.setdefault((key, i), r["what"]) == r["what"]
                times[key][i].append(float(r["second"]))
    any_order, both_tracks, conflicting = set(), set(), set()
    total = scored = hits = diff = different_scored = 0
    for key, lists in times.items():
        keep = [i for i in lists if status[key, i] == "kept"]
        assert len(keep) == len(files.get(key, []))
        series = {i:s.once(np.array(v)) for i,v in lists.items()}
        for i, a in series.items():
            for j in range(i):
                b = series[j]
                total += 1
                left, right = g.echo(a,b), g.echo(b,a)
                hits += left
                admitted = False
                if i in keep and j in keep:
                    w = [files[key][keep.index(z)] for z in (i,j)]
                    admitted = bool(len(g.far.pairs({key:w})[1]))
                    scored += admitted
                if left or right:
                    # Original removes the shorter track, or j on ties.
                    lost = i if len(a) < len(b) else j
                    for z in (i,j):
                        if z in keep:
                            both_tracks.add((key, keep.index(z)))
                            if left != right:
                                conflicting.add((key, keep.index(z)))
                            if z == lost:
                                any_order.add((key, keep.index(z)))
                if left != right:
                    diff += 1
                    different_scored += admitted
                    print("Asymmetry", key[0], i, j, status[key,i], status[key,j],
                          "scored", admitted, "clicks", len(a), len(b))
                    for order, u, v, flag in [("original",a,b,left), ("reverse",b,a,right)]:
                        m = s.one_delay(u,v)
                        assert s.repeats(m) == flag
                        print(order, flag, "shares@delay", *(f"{x:.6f}@{t:+.5f}" for x,t in m))
    print("All released within-stretch comparisons, hits in original order, asymmetries", total, hits, diff)
    print("Scored pairs, asymmetries", scored, different_scored)
    print("Additional original survivors removed by either-order and both-track checks", len(any_order), len(both_tracks))
    # The final bound drops both members of all flagged pairs, including
    # the surviving partner of a track originally rejected.
    for label, omit in (("published",set()), ("either-order",any_order), ("discordant-members",conflicting),
                        ("both-members",both_tracks)):
        subset = {k:[x for i,x in enumerate(w) if (k,i) not in omit] for k,w in files.items()}
        score(g, {k:v for k,v in subset.items() if v}, label)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(Path(sys.argv[1]))
