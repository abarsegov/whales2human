"""Recount the main contrasts via held-day substitutions in the pinned source."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def rebuild(rows, targets):
    # Scan back to the 30-second gap using all onsets, then select completed marks.
    recs = defaultdict(list)
    for i, r in enumerate(rows):
        recs[r["tag"], r["rec"]].append(i)
    out = []
    for t in targets:
        x = rows[t["k"]]
        before = sorted((j for j in recs[x["tag"], x["rec"]] if rows[j]["t"] < x["t"]),
                        key=lambda j: (rows[j]["t"], rows[j]["row"]), reverse=True)
        prev, partner = x["t"], []
        for j in before:
            r = rows[j]
            if prev-r["t"] > 30:
                break
            prev = r["t"]
            if r["end"] <= x["t"] and r["who"] != x["who"]:
                partner.append(j)
        assert t["par"] == partner[:8][::-1]
        out.append(partner[::-1])
    return out


def main(code, path):
    assert sha256(code.read_bytes()).hexdigest() == "363fe2d7c76656285e742ffc8e792bbfc767290d04ac3ebd5ec791ff25ee01a0"
    sys.path.insert(0, str(code.resolve().parent))
    import coda_context as s
    assert Path(s.__file__).resolve() == code.resolve()
    rows, _, _ = s.load(path)
    T = s.targets(rows)
    pool = rebuild(rows, T)
    for t in T:
        t["B"] = bool(t["par"])
        t["fut"] = [t["own"][-1]]
    days = np.array([t["day"] for t in T])
    use = np.array([t["B"] for t in T])
    output = defaultdict(list)
    for held in sorted(set(days)):
        tok, V = s.tokens(rows, held, False)
        ref = s.experts(rows, T, held, tok, V, {})
        train = use & (days != held)
        test = np.flatnonzero(use & (days == held))
        names = {m: ("G",)+s.MODELS[m] for m in ("own8", "own8+partner")}
        weights = {m: s.fit(np.stack([ref[c][train] for c in cols], 1)) for m, cols in names.items()}
        switches = np.array([tok[T[i]["k"]] != tok[T[i]["own"][-1]] for i in test])
        both = np.array([len(pool[i]) >= 2 for i in test])
        values = {}
        for option in ("full", "recent", "earlier", "swap"):
            for repeat in (False, True):
                R, labels, U = rows.copy(), tok.copy(), [dict(t) for t in T]
                for i in test:
                    t, v = U[i], pool[i]
                    if repeat:
                        # New index prevents changing any later feature through reuse of the target.
                        R.append(rows[t["k"]])
                        labels.append(tok[t["own"][-1]])
                        t["k"] = len(R)-1
                    k = min(len(v)//2, 8)
                    if k > 0:
                        if option == "recent":
                            t["par"] = v[-k:]
                        if option == "earlier":
                            t["par"] = v[-2*k:-k]
                        if option == "swap":
                            t["par"] = v[-8:-2]+[v[-1], v[-2]]
                P = s.experts(R, U, held, labels, V, {})
                assert all(np.allclose(P[c][train], ref[c][train]) for c in names["own8+partner"])
                for m, cols in names.items():
                    key = "own" if m == "own8" else option
                    values[key, repeat] = np.stack([P[c][test] for c in cols], 1) @ weights[m]
        for a, b, ok in (("own", "full", np.ones(len(test), bool)), ("earlier", "recent", both),
                         ("swap", "full", both)):
            joint = np.log2(values[b, False]/values[a, False])
            binary = np.log2(np.where(switches, (1-values[b, True])/(1-values[a, True]),
                                       values[b, True]/values[a, True]))
            assert np.max(abs((joint-binary)[~switches]), initial=0.) < 1e-9
            pick = switches & ok
            output[a].append((sum(ok), sum(pick), joint[ok].mean(), binary[ok].mean(),
                              (joint-binary)[pick].mean() if pick.any() else np.nan))

    for a, expected in [("own", (.0422387, -.0043917, .1813984)),
                        ("earlier", (.0371813, .0010037, .1472976)),
                        ("swap", (.0030076, .0016539, .0064699))]:
        v = np.array(output[a])
        totals = (v[v[:, 0] >= 10, 2].mean(), v[v[:, 0] >= 10, 3].mean(), v[v[:, 1] >= 10, 4].mean())
        print(a, "n, changes, joint, binary, destination on changes", int(v[:, 0].sum()),
              int(v[:, 1].sum()), *(f"{x:+.8f}" for x in totals))
        assert max(abs(x-y) for x, y in zip(totals, expected)) < 1e-7


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
