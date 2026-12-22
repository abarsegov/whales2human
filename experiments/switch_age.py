"""cf8432ea. python -I switch_age.py coda_context.py S19A.csv pr1170 data"""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss
import switch_factor as sf
import switch_may as sm

NS = 10**9


def age(rows, t):
    now = round(rows[t["k"]]["t"]*NS)
    ends = [round(rows[k]["end"]*NS) for k in t["par"]]
    d = now-ends[-1]
    assert d >= 0 and now >= max(ends)
    return d > 30*NS, now-max(ends) > 30*NS


def paired(src, rows, ts, day, old, fallback):
    cases = defaultdict(list)
    own_gap = np.zeros(len(day))
    onset = np.array([rows[t["k"]]["t"] for t in ts])
    ids = np.array([rows[t["k"]]["row"] for t in ts])
    tokens = {d: src.tokens(rows, d, False)[0] for d in sorted(set(day))}
    for j, t in enumerate(ts):
        k, p, a = t["k"], t["own"][-1], t["par"][-1]
        r = rows[k]
        own_gap[j] = np.log1p(r["t"]-rows[p]["end"])
        v = tokens[day[j]]
        cases[day[j], r["rec"], r["who"], v[p] == v[a]].append(j)
    pairs = []
    for group in cases.values():
        fresh = {i for i in group if not old[i]}
        for i in sorted((i for i in group if old[i]), key=lambda i: (onset[i], ids[i])):
            if not fresh:
                break
            j = min(fresh, key=lambda j: (abs(own_gap[i]-own_gap[j]), abs(onset[i]-onset[j]), ids[j]))
            fresh.remove(j)
            pairs.append((i, j))
    print("matched", len(pairs), "/", sum(old))
    if not pairs:
        return False
    a, b = np.array(pairs).T
    assert len(set(b)) == len(b) and not old[b].any() and old[a].all() and np.all(day[a] == day[b])
    x = np.column_stack((fallback[a], fallback[b], fallback[a]-fallback[b]))
    print("matched: own advantage on expired, fresh, difference")
    report, _, _ = sf.report("paired", day[a], np.ones(len(a), bool), x, minimum=1, detail=True)
    return 2*len(pairs) >= old.sum() and report[:, 2].mean() > 0


def primary(src, rows):
    all_ts = ss.sample(src, rows, True)
    day, sw, pred, err = ss.forecast(src, rows, all_ts, False)
    ts = [t for t in all_ts if t["B"]]
    assert len(ts) == 2399 and sw.sum() == 776 and len(set(day)) == 14
    assert np.array_equal(day, [t["day"] for t in ts])
    files = np.array([rows[t["k"]]["tag"]+"/"+rows[t["k"]]["rec"] for t in ts])
    expired, alternate = np.array([age(rows, t) for t in ts]).T
    print("S19A total expired disagreement by last end", len(ts), expired.sum(), (expired != alternate).sum())
    print("expired files", len(set(files[expired])), "of", len(set(files)), "max prob error", err)
    original = ss.gains(sw, pred)[:, :3]
    switched = np.where(expired[None, :], pred[:2], pred[2:])
    change = ss.gains(sw, np.vstack((pred[2:], switched)))[:, :3]
    net = ss.gains(sw, np.vstack((pred[:2], switched)))[:, :3]
    assert abs(change+original-net).max() < 1e-10
    assert np.all(change[~expired] == 0)
    all_ = np.ones(len(day), bool)
    dates = sorted(set(day))
    for d in dates:
        keep = day == d
        print("counts total/old/switch/old-switch", d, sum(keep), sum(keep & expired),
              sum(keep & sw), sum(keep & expired & sw))
    print("joint, binary, conditional contribution per return")
    orig, _, _ = sf.report("original vs own", day, all_, original)
    assert abs(orig[:, 0].mean()-.0422387) < 1e-7
    cm, _, _ = sf.report("original conditional per change", day, sw, original[:, 2:])
    assert abs(cm.mean()-.1813984) < 1e-7
    a, lo, _ = sf.report("expiry vs original", day, all_, change, detail=True)
    sf.report("expiry vs own", day, all_, net)
    sf.report("expiry vs original conditional per change", day, sw, change[:, 2:])
    if expired.any():
        sf.report("expired only", day, expired, change, minimum=1)
    drop = []
    for f in sorted(set(files)):
        kept = files != f
        drop.append(np.mean([change[kept & (day == d), 0].mean() for d in dates if np.any(kept & (day == d))]))
    affected = len(set(day[expired]))
    print("drop one file minimum maximum", min(drop), max(drop), "affected dates", affected)
    checks = [a[:, 0].mean() >= .005, lo[0] > 0, affected >= 5 and sum(a[:, 0] > 0) >= .7*affected,
              change[:, 0].mean() > 0, min(drop) > 0]
    print("primary mean lower signs pooled file min", *checks, "pass", all(checks))
    print("specificity pass", paired(src, rows, ts, day, expired, -original[:, 0]))


def transfer(src, rows, tok):
    with redirect_stdout(StringIO()):
        dates, files, gap, sw, _, gains = sm.predict(src, rows, tok)
    assert (len(sw), sw.sum()) == (408, 172)
    ts = [t for t in ss.sample(src, rows, True) if t["B"] and t["day"] == "may"]
    assert np.array_equal(files, [rows[t["k"]]["rec"] for t in ts])
    expired, alt = np.array([age(rows, t) for t in ts]).T
    assert np.array_equal(expired, gap > 30*NS)
    print("May age disagreements", sum(alt != expired))
    original = gains[:, 1, :]
    delta = -original*expired[:, None]
    for label, use in (("outside disputed", ~np.isin(files, sm.DISPUTED)), ("all", np.ones(len(sw), bool))):
        passed = True
        for d in sm.DATES:
            mask = use & (dates == d)
            old = mask & expired
            print("May", label, d, "n old old-switch", mask.sum(), old.sum(), sum(old & sw),
                  "gain", ss.fmt(delta[mask].mean(0)), "net vs own", ss.fmt((delta+original)[mask].mean(0)))
            passed &= old.any() and delta[mask, 0].mean() > 0
        print("both dates affected and better", bool(passed))


if __name__ == "__main__":
    code, table, parent, data = map(Path, sys.argv[1:])
    with redirect_stdout(StringIO()):
        src, rows, tok = sm.load(code, table, parent, data)
    primary(src, [r for r in rows if r["day"] != "may"])
    transfer(src, rows, tok)
