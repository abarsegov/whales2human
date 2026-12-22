"""cb918c54. Same two arguments as switch_scores.py."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss


def histories(src, rows, ts):
    groups = defaultdict(list)
    for j, r in enumerate(rows):
        groups[r["tag"], r["rec"]].append(j)
    prior = {}
    for group in groups.values():
        active = []
        for j in sorted(group, key=lambda a: (rows[a]["t"], rows[a]["row"])):
            r = rows[j]
            if active and r["t"]-rows[active[-1]]["t"] > src.GAP:
                active = []
            prior[j] = [i for i in active if rows[i]["end"] <= r["t"] and rows[i]["who"] != r["who"]]
            active.append(j)
    for t in ts:
        assert t["par"] == prior[t["k"]][-src.BACK:]
    return [prior[t["k"]] for t in ts]


def variant(P, selected, lookup, z):
    freq = np.bincount(z[selected], minlength=len(P["G"]))/len(selected)
    return P["base"] + P["last"]*np.eye(len(freq))[z[selected[-1]]] + P["follow"]*lookup[z[selected[-1]]] + P["bag"]*freq


def distributions(P, h, lookup, z, check):
    n = len(h)
    k = min(n//2, 8)
    vals = h[-2*k:]
    past = variant(P, vals[:k], lookup, z)
    recent = variant(P, vals[k:], lookup, z)
    freq = np.bincount(z[vals], minlength=len(P["G"]))/len(vals)
    mix = P["base"] + (P["last"]+P["bag"])*freq + P["follow"]*lookup[z[vals]].mean(0)
    if check:
        turns = [(vals[j:]+vals[:j])[-k:] for j in range(2*k)]
        check_mix = np.mean([variant(P, v, lookup, z) for v in turns], axis=0)
        assert np.max(np.abs(check_mix-mix)) < 1e-12
        # Corrupt every token outside the observed partner block, including the target.
        changed = (z+1) % len(freq)
        changed[vals] = z[vals]
        for actual, expected in zip(distributions(P, h, lookup, changed, False), (recent, past, mix)):
            assert np.array_equal(actual, expected)
    return recent, past, mix


def issue(src, rows, visit=None):
    ts = ss.sample(src, rows, True)
    history = histories(src, rows, ts)
    dates = np.array([t["day"] for t in ts])
    use = np.array([t["B"] for t in ts])
    base = np.flatnonzero(use)
    retained = np.array([len(h) >= 2 for h in history])
    diff = np.zeros(len(ts), bool)
    switch = np.zeros(len(ts), bool)
    pred = {key: np.full((len(ts), 2), np.nan) for key in ("own", "full", "recent", "older", "rotated")}
    checked = set()
    for day in sorted(set(dates[use])):
        idx = np.flatnonzero(use & (dates == day))
        train = use & (dates != day)
        tok, V = src.tokens(rows, day, False)
        ref = src.experts(rows, ts, day, tok, V, {})
        pmf, z = ss.all_tokens(src, rows, ts, day, tok, V, idx)
        lookup = np.tile(src.KAPPA * pmf["G"][0], (V, 1))
        for i in np.flatnonzero(train):
            lookup[z[history[i][-1]], z[ts[i]["k"]]] += 1.
        lookup /= lookup.sum(axis=1, keepdims=True)
        for j, name in enumerate(ss.MODELS):
            columns = ("G",)+src.MODELS[name]
            X = np.stack([ref[key] for key in columns], axis=1)
            weights = dict(zip(columns, src.fit(X[train])))
            actual = sum(pmf[key]*w for key, w in weights.items())
            for ii, i in enumerate(idx):
                t = ts[i]
                y, s = z[t["k"]], z[t["own"][-1]]
                switch[i] = y != s
                pred["full" if j else "own"][i] = actual[ii, [y, s]]
                h = history[i]
                if not j or not retained[i]:
                    continue
                k = min(8, len(h)//2)
                diff[i] = z[h[-1]] != z[h[-k-1]]
                P = dict(G=pmf["G"][ii], last=weights["par_rep"], follow=weights["par_next"],
                         bag=weights["par_bag"], base=sum(pmf[c][ii]*w for c, w in weights.items()
                                                         if not c.startswith("par_")))
                out = variant(P, h[-8:], lookup, z)
                assert np.max(abs(actual[ii]-out)) < 1e-10
                pcs = distributions(P, h, lookup, z, (day, k) not in checked)
                if visit is not None:
                    visit(t, h, P, lookup, z, y, s, out, pcs)
                checked.add((day, k))
                for key, p in zip(("recent", "older", "rotated"), pcs):
                    assert abs(p.sum()-1) < 1e-10 and (p > 0).all()
                    pred[key][i] = p[[y, s]]
    print("rotation and hidden-token checks", len(checked))
    print("block size", dict(sorted(Counter(min(8, len(h)//2) for h in history if len(h) >= 2).items())))
    print("day original switches, retained switches, differing switches (each total then changes)")
    for d in sorted(set(dates[use])):
        row = dates == d
        print(d, *[int((row & a & b).sum()) for a in (use, retained, diff) for b in (True, switch)])
    assert np.all(~retained | use)
    return dates[base], switch[base], retained[base], diff[base], {n: v[base] for n, v in pred.items()}


def score(src, rows, full):
    dates, sw, ok, diff, p = issue(src, rows)
    if full:
        assert len(dates) == 2399 and sw.sum() == 776
        original = ss.gains(sw, np.column_stack([p["own"], p["full"]]).T)
        values = ss.summarize("anchor", dates, original, sw, False)
        assert abs(values[0][2]-.18139842) < 1e-7
    print("size all and switches, comparable, different", len(sw), int(sw.sum()), int(ok.sum()),
          int((ok & sw).sum()), int(diff.sum()), int((diff & sw).sum()))
    print("columns joint, binary, conditional contribution, Brier gain")
    summaries = {}
    for name, against, forecast in [("timing", "older", "recent"), ("order", "rotated", "recent"),
                                    ("recent", "own", "recent"), ("older", "own", "older"),
                                    ("rotated", "own", "rotated"), ("original", "own", "full")]:
        if not full and name != "timing":
            continue
        gain = ss.gains(sw[ok], np.column_stack([p[against][ok], p[forecast][ok]]).T)
        assert np.isfinite(gain).all()
        ss.summarize(name+"-all", dates[ok], gain, np.ones(ok.sum(), bool), False)
        summaries[name] = ss.summarize(name+"-switch", dates[ok], gain, sw[ok], name == "timing")
        if name == "timing":
            pick = diff[ok] & sw[ok]
            if sum(n >= 10 for n in Counter(dates[ok][pick]).values()) >= 2:
                ss.summarize("differ-switch", dates[ok], gain, pick, False)
            print("different pooled changes", int(pick.sum()), ss.fmt(gain[pick].mean(0)) if any(pick) else "NA")
    return summaries


def main(code, path):
    src, rows = ss.read(code, path)
    print("all dates")
    tests = score(src, rows, True)
    print("remove 103 before fitting")
    omit = score(src, [r for r in rows if r["day"] != "103"], False)
    m, lo, pos, n, by = tests["timing"]
    v = np.array([a[:, 2].mean() for a in by.values()])
    support = n >= 6 and sum(map(len, by.values())) >= 388
    effect = m[2] >= .05 and lo[2] > 0 and pos[2] >= .7 and v.sum() > v.max()
    rivals = min(tests["order"][0][2], tests["recent"][0][2], omit["timing"][0][2]) > 0
    print("support timing alternatives", bool(support), bool(effect), bool(rivals))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
