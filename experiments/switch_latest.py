"""60ecdc5a. Same arguments as switch_scores.py."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss
import switch_history as sh


def test(src, rows, original):
    forecasts = defaultdict(list)
    labels = []

    def visit(t, history, P, lookup, z, y, s, full, pieces):
        bag = history[-8:]
        k = min(8, len(history)//2)
        tail = history[-2*k:]
        previous, latest = bag[-2:]
        same = z[latest] == z[previous]
        label = rows[latest]["who"] == rows[previous]["who"]
        own = rows[t["own"][-1]]
        other = rows[latest]
        timing = ("after" if other["t"] > own["end"] else
                  "before" if other["end"] <= own["t"] else "straddle")
        labels.append((t["day"], y != s, same, label, timing))

        def prob(v):
            return sh.variant(P, v, lookup, z)

        exchange = prob(bag[:-2]+[latest, previous])
        if same:
            assert np.array_equal(exchange, full)
        # Average every last position keeping the same counts and bag length.
        mix = np.mean([prob(bag[j:]+bag[:j]) for j in range(len(bag))], axis=0)
        options = {"latest": full, "swap": exchange, "mixture": mix,
                   "odd": prob(tail[1::2]), "even": prob(tail[::2]),
                   "unordered": pieces[2], "recent": pieces[0], "older": pieces[1]}
        assert np.array_equal(prob(bag), full)
        for name, v in options.items():
            assert (v > 0).all() and abs(v.sum()-1) < 1e-10
            forecasts[name].append(v[[y, s]])

    d, changed, mask, _, ref = sh.issue(src, rows, visit)
    dates, sw, same, label, timing = map(np.array, zip(*labels))
    assert len(dates) == int(mask.sum())
    # Visit order follows outer fold, then source order within each fold.
    order = np.argsort(d[mask], kind="stable")
    assert np.array_equal(sw, changed[mask][order])
    assert np.allclose(forecasts["latest"], ref["full"][mask][order], rtol=1e-10)
    if original:
        assert len(sw) == 2251 and sw.sum() == 733
    print("last two tokens and roles, n switches")
    for a in (True, False):
        for b in (True, False):
            keep = (same == a) & (label == b)
            print(bool(a), bool(b), int(keep.sum()), int((keep & sw).sum()))
    print("gain joint, binary, destination contribution, Brier")
    results = {}
    for name, against, prediction in [("adjacent", "swap", "latest"),
                                      ("bag", "mixture", "latest"),
                                      ("alternate", "even", "odd"),
                                      ("alternate-vs-mean", "unordered", "odd"),
                                      ("anchor", "older", "recent")]:
        if not original and name != "adjacent":
            continue
        g = ss.gains(sw, np.column_stack((forecasts[against], forecasts[prediction])).T)
        if name != "anchor":
            ss.summarize(name+"-all", dates, g, np.ones(len(sw), dtype=bool), False)
        results[name] = ss.summarize(name+"-switch", dates, g, sw, name == "adjacent")
        if name == "adjacent":
            assert np.all(g[same] == 0)
            for desc, keep in [("different", ~same), ("same-role", label),
                               ("after", timing == "after"), ("before", timing == "before"),
                               ("straddle", timing == "straddle")]:
                pick = sw & keep
                groups = Counter(dates[pick])
                days = [g[pick & (dates == k)].mean(0) for k, v in groups.items() if v >= 10]
                print(desc, "n switches dates>=10 qualified mean, pooled", int(keep.sum()),
                      int(pick.sum()), len(days), ss.fmt(np.mean(days, axis=0)) if days else "NA",
                      ss.fmt(g[pick].mean(0)) if pick.any() else "NA")
    if original:
        assert abs(results["anchor"][0][2]-.1472976) < 1e-7
    return results


def main(code, path):
    src, rows = ss.read(code, path)
    tests = test(src, rows, True)
    print("remove 103 before fitting")
    omit = test(src, [r for r in rows if r["day"] != "103"], False)
    m, lo, pos, n, by = tests["adjacent"]
    v = np.array([a[:, 2].mean() for a in by.values()])
    assert n == 9 and sum(map(len, by.values())) == 699
    effect = m[2] >= .05 and lo[2] > 0 and pos[2] >= .7 and v.sum() > v.max()
    rivals = min(tests["bag"][0][2], tests["alternate"][0][2], omit["adjacent"][0][2]) > 0
    print("last-position and rival criteria", bool(effect), bool(rivals))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
