"""8f29a03d. python -I switch_influence.py coda_context.py S19A.csv pr1170 data"""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_role as sr
import switch_may as sm
import switch_scores as ss


def profile(src, rows, tok, w, flip):
    part = [dict(r, who=1-r["who"]) if r["rec"] == sr.A and r["row"] == flip else r
            for r in rows]
    ts = ss.sample(src, part, True)
    use = [i for i, t in enumerate(ts) if t["B"] and part[t["k"]]["rec"] == sr.A]
    pred = sm.recount(part, ts, tok, use, w)
    switches, metadata = [], {}
    for i in use:
        t = ts[i]
        k = t["k"]
        own, par = [[part[j]["row"] for j in t[key]] for key in ("own", "par")]
        lag = round(part[k]["t"]*1e9)-round(part[t["par"][-1]]["end"]*1e9)
        switches.append(tok[k] != tok[t["own"][-1]])
        metadata[part[k]["row"]] = own, par, lag
    sw = np.array(switches)
    y, z = [ss.gains(sw, np.column_stack((pred[k], pred["full"])).T)[:, 2]
            for k in ("count", "own")]
    sums = np.zeros((max(r["row"] for r in rows if r["rec"] == sr.A)+1, 6))
    for j, (k, (_, _, lag)) in enumerate(metadata.items()):
        late = lag >= 250000000
        sums[k] = sw[j], y[j], z[j], late and sw[j], late*y[j], 1
    return sums, metadata


def check(data, key, m, rest):
    # All original criteria, including each separate worksheet omission.
    totals = rest.copy()
    totals[0] += m
    a = totals[:, 1]/totals[:, 0]
    ok = min(totals[:, 0]) >= 10 and min(a) > 0 and a.mean() >= .05
    ok &= totals[:, 1].sum() > 0 and (totals[:, 2]/totals[:, 0]).mean() > 0
    ok &= min(totals[:, 3]) > 0 and (totals[:, 4]/totals[:, 3]).mean() > 0
    for omissions in [(f,) for f in key] + [sm.DISPUTED]:
        t = totals.copy()
        for f in omissions:
            t[int(f.startswith("sw143"))] -= m if f == sr.A else data[f]
        ok &= min(t[:, 0]) >= 1 and (t[:, 1]/t[:, 0]).mean() > 0
    return bool(ok), a[0], totals[0, 0]


def main(*args):
    with redirect_stdout(StringIO()):
        src, rows, tok = sm.load(*args)
    (_, files, gap, sw, _, gain), w = sr.complete(src, rows, tok)
    data = sr.stats(files, gap, sw, gain)
    key = sorted({r["rec"] for r in rows if r["day"] == "may"})
    for f in key:
        data.setdefault(f, np.zeros(6))
    rest = np.stack([sum(data[f] for f in key if f.startswith("sw"+d) and f != sr.A)
                     for d in sm.DATES])
    calls = {r["row"]: r for r in rows if r["rec"] == sr.A}
    base, meta = profile(src, rows, tok, w, 0)
    assert np.max(abs(data[sr.A]-base.sum(0))) < 1e-10
    ok, mean, n = check(data, key, base.sum(0), rest)
    assert not ok and abs(mean+.00599608) < 1e-8 and n == 127
    successes = {}
    for flip in calls:
        change, ctx = profile(src, rows, tok, w, flip)
        passed, revised, count = check(data, key, change.sum(0), rest)
        diff = change-base
        effect = (diff[:, 1]-mean*diff[:, 0])/count
        assert abs(effect.sum()-(revised-mean)) < 1e-11
        assert all(np.max(abs(diff[k])) < 1e-11 for k in calls if calls[k]["t"] < calls[flip]["t"])
        if passed:
            successes[flip] = effect, change, ctx
    assert set(successes) == set(range(44, 55))-{51}
    print("row and date improvement: edited, eligible set, switch status, retained, net; largest driver")
    for flip, (effect, change, _) in successes.items():
        alters = (change[:, 5] != base[:, 5])
        status = (change[:, 0] != base[:, 0]) & ~alters
        after = np.arange(len(base)) != flip
        parts = [effect[flip], effect[alters & after].sum(), effect[status & after].sum(),
                 effect[~(status | alters) & after].sum()]
        assert abs(sum(parts)-effect.sum()) < 1e-11
        print(flip, ss.fmt(parts+[effect.sum()]), np.argmax(effect))
    candidates = []
    for k in calls:
        if any(calls[k]["t"] <= calls[flip]["t"] for flip in successes):
            continue
        shares, passes = [], 0
        for effect, change, _ in successes.values():
            shares.append(effect[k]/effect.sum())
            passes += check(data, key, change.sum(0)-change[k]+base[k], rest)[0]
        candidates.append((min(shares), k, max(shares), passes))
    common = [k for low, k, _, _ in candidates if low > 1e-10]
    any_sign = [k for _, k, _, _ in candidates if
                all(abs(e[k]) > 1e-10 for e, _, _ in successes.values())]
    print("shared later contributions (either sign)", any_sign, "all positive", common)
    print("fewest successes after one reversal", min(v[3] for v in candidates))
    low, k, high, left = max(candidates)
    print("largest minimum share: target low high remaining", k, f"{low:.6f}", f"{high:.6f}", left)
    print("targets meeting both criteria", [q for l, q, _, p in candidates if l >= .5 and p == 0])
    print("contexts: target, own last row, count, partner last row, count, gap sec, change, gain")
    def show(name, d, summaries):
        if k not in d:
            print(name, k, "absent")
            return
        a, b, lag = d[k]
        print(name, k, a[-1], calls[a[-1]]["n"], b[-1], calls[b[-1]]["n"],
              round(lag/1e9, 3), int(summaries[k, 0]), round(float(summaries[k, 1]), 6))

    show("base", meta, base)
    print("target clicks", calls[k]["n"])
    types = Counter()
    for flip, (_, changed, ctx) in successes.items():
        show(flip, ctx, changed)
        if k in meta and k in ctx:
            before, after = meta[k], ctx[k]
            types[tuple("last" if before[j][-1] != after[j][-1] else
                        "bag" if before[j] != after[j] else "same" for j in (0, 1))] += 1
        else:
            types["eligibility"] += 1
    print("changed own / partner context", dict(types))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
