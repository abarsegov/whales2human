"""a4c75b2f. python -I switch_blind.py coda_context.py S19A.csv"""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_scores as ss
import switch_factor as sf
from switch_age import age


def verify_donors(rows, ts, tok, held, V, train, check, w, conditional, global_only):
    """Scalar replay of both partner terms using token strings."""
    freq = Counter(t for r, t in zip(rows, tok) if r["day"] != held)
    total = sum(freq.values())
    lut = defaultdict(Counter)
    donors = []
    for i in train:
        t = ts[i]
        a = [tok[j] for j in t["par"]]
        lut[a[-1]][tok[t["k"]]] += 1
        donors.append((tok[t["own"][-1]], a))
    error = 0.
    for j in check:
        t = ts[j]
        old = tok[t["own"][-1]]
        for k in (t["k"], t["own"][-1]):
            y = tok[k]
            g = (freq[y]+.5)/(total+.5*V)
            every = selected = count = 0
            for x, bag in donors:
                c = lut[bag[-1]]
                p = (w[0]*(bag[-1] == y) + w[1]*(c[y]+5*g)/(sum(c.values())+5)
                     + w[2]*bag.count(y)/len(bag))
                every += p
                if x == old:
                    count += 1
                    selected += p
            marginal = every/len(donors)
            partial = (selected+5*marginal)/(count+5)
            error = max(error, abs(marginal-global_only[j, k]), abs(partial-conditional[j, k]))
    return error


def forecast(src, rows):
    all_ts = ss.sample(src, rows, True)
    ts = [t for t in all_ts if t["B"]]
    kept = np.flatnonzero([t["B"] for t in all_ts])
    day, sw, pred, err = ss.forecast(src, rows, all_ts, False)
    past = np.array([age(rows, t)[0] for t in ts])
    rec = np.array([rows[t["k"]]["tag"]+"/"+rows[t["k"]]["rec"] for t in ts])
    assert (len(ts), sw.sum(), past.sum(), len(set(day[past]))) == (2399, 776, 105, 9)
    conditional, marginal = np.zeros_like(pred[2:]), np.zeros_like(pred[2:])
    support = np.zeros(len(ts), int)
    for held in sorted(set(day)):
        train, test = np.flatnonzero(day != held), np.flatnonzero(day == held)
        tok, V = src.tokens(rows, held, False)
        ref = src.experts(rows, all_ts, held, tok, V, {})
        keys = ("G",) + src.MODELS["own8+partner"]
        design = np.column_stack([ref[k][kept] for k in keys])
        w = src.fit(design[train])
        pmf, z = ss.all_tokens(src, rows, all_ts, held, tok, V, kept)
        old = z[[t["own"][-1] for t in ts]]
        actual = z[[t["k"] for t in ts]]
        own = sum(w[j]*pmf[k][test] for j, k in enumerate(keys[:4]))
        partner = sum(w[j]*pmf[k] for j, k in enumerate(keys) if j >= 4)
        global_only = partner[train].mean(0)
        counts = np.bincount(old[train], minlength=V)
        cells = np.zeros((V, V))
        np.add.at(cells, old[train], partner[train])
        cells = (cells+5*global_only)/(counts[:, None]+5)
        support[test] = counts[old[test]]
        regular = own + partner[test]
        blind = own + cells[old[test]]
        plain = own + global_only
        for mat in (regular, blind, plain):
            assert abs(mat.sum(1)-1).max() < 1e-11 and np.min(mat) > 0
        for j, col in enumerate((actual[test], old[test])):
            pos = np.arange(len(test)), col
            err = max(err, abs(regular[pos]-pred[2+j, test]).max())
            conditional[j, test] = blind[pos]
            marginal[j, test] = plain[pos]
        check = test[past[test]]
        one, two = {}, {}
        for i in check:
            for k in (ts[i]["k"], ts[i]["own"][-1]):
                one[i, k] = cells[old[i], z[k]]
                two[i, k] = global_only[z[k]]
        err = max(err, verify_donors(rows, ts, tok, held, V, train, check, w[4:], one, two))
    print("max probability discrepancy", f"{err:.3g}", "expired cases", past.sum())
    assert err < 1e-10
    own, full = pred[:2], pred[2:]
    gain = np.stack([ss.gains(sw, np.vstack((a, b)))[:, :3] for a, b in
                     [(conditional, full), (own, conditional), (own, full), (marginal, full)]], axis=1)
    assert np.isfinite(gain).all() and abs(gain[:, 0]+gain[:, 1]-gain[:, 2]).max() < 1e-10
    return day, rec, sw, past, gain, support


def main(*args):
    src, rows = ss.read(*args)
    day, rec, sw, past, gain, support = forecast(src, rows)
    print("columns full-conditional conditional-own full-own full-global")
    for name, mask in [("expired", past), ("recent", ~past), ("all", np.ones(len(day), bool))]:
        print(name, "number with no exact own-token donor", sum(support[mask] == 0),
              "median donors", float(np.median(support[mask])))
        a, lo, _ = sf.report(name+" joint", day, mask, gain[:, :, 0], minimum=1, detail=name == "expired")
        sf.report(name+" binary", day, mask, gain[:, :, 1], minimum=1)
        sf.report(name+" contribution", day, mask, gain[:, :, 2], minimum=1)
        out = sf.report(name+" per change", day, mask & sw, gain[:, :, 2])
        if name == "all":
            assert abs(a[:, 2].mean()-.0422387) < 1e-7 and abs(out[0][:, 2].mean()-.1813984) < 1e-7
        if name == "expired":
            omit = []
            for r in sorted(set(rec[mask])):
                sel = mask & (rec != r)
                omit.append(np.mean([gain[sel & (day == d), 0, 0].mean() for d in sorted(set(day[sel]))]))
            checks = [a[:, 0].mean() >= .03, lo[0] > 0, (a[:, 0] > 0).mean() >= .7,
                      gain[mask, 0, 0].mean() > 0, min(omit) > 0, a[:, 3].mean() > 0]
            print("drop one file range", min(omit), max(omit))
            print("mean lower signs pooled file_min global", *checks, "pass", all(checks))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
