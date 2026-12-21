"""Frozen S19A -> S04 transfer. Use the five file/directory arguments in the report."""
from fractions import Fraction
from pathlib import Path
import hashlib
import runpy
import sys

import numpy as np

origin = runpy.run_path(str(Path(__file__).with_name("turn_origin.py")))
matrix, exclusive, Model = (origin[k] for k in ("matrix", "exclusive", "Model"))


def lock(inputs):
    r, at, days = matrix(*origin["input465"](*inputs))
    x = np.c_[exclusive(r[:, :3]), r[:, 6:8]]
    used = np.ones(len(at), bool)
    full, base = Model(x, at).fit(used), Model(x[:, 1:], at).fit(used)
    assert np.isclose(np.exp(full[0]), 0.7643251, atol=1e-7, rtol=0)
    print("S19A fixed before loading May", full, base, flush=True)
    return full, base


def may(source, root):
    for path, digest in [
        (source, "e754343554e4cd3cc13e84160576e4add53bf1dec24658a822b53e5997ac240f"),
        (source.with_name("inputs.sha256"), "1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b")]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Wrong pinned input " + path.name)
    m = runpy.run_path(str(source))
    sheets = m["load_s04"](root)
    assert len(sheets) == 30 and sum(s["screen_only"] for s in sheets) == 3
    prep, acc = m["prepare"](sheets)
    ivs, why, ctx = m["build"](prep)
    print("S04 exclusions and retentions", sorted(why.items()))
    other, own = {}, {}
    for stem, c in ctx.items():
        calls, _ = m["cov_rows"](c["sheet"])
        other[stem] = [(r["first"], r["last"]) for r in calls]
        assert sorted(e for _, e in other[stem]) == c["oth"]
        own[stem] = c["own"]
    cluster = {(stem, r["line"]): (stem, k) for stem, c in ctx.items()
               for k, (_, _, rows) in enumerate(c["clusters"]) for r in rows}
    for v in ivs:
        v["cluster"] = cluster[v["stem"], v["line"]]

    def risk(ivs, local=False):
        rs = m["risk_sets"](ivs)
        if not local:
            return rs
        return [(i, [j for j in js if ivs[j]["cluster"] == ivs[i]["cluster"]], e)
                for i, js, e in rs]

    api = dict(U=Fraction(1), quarter=Fraction(1, 4), risk_sets=risk,
               covariates=m["covariates"])
    api["series"] = {stem: [r["times"] for r in m["cov_rows"](c["sheet"])[0]]
                     for stem, c in ctx.items()}
    return m, api, ivs, other, own


def test(label, data, full, base, exclude=(), local=False):
    m, api, ivs, other, own = data
    ivs = [v for v in ivs if v["stem"] not in exclude and v["tag"] not in exclude]
    r, at, dates = matrix(api, ivs, other, own, local)
    signals = exclusive(r[:, :3])
    assert np.array_equal(signals.sum(1), r[:, 9])
    x = np.c_[signals, r[:, 6:8]]
    spec = Model(x, at)
    plain = Model(x[:, 1:], at)
    all_rows = np.ones(len(at), bool)
    exp = np.add.reduceat(signals, at, axis=0)/spec.size[:, None]
    pooled = Model(np.c_[r[:, 9], x[:, 3:]], at)
    print(label, "intervals, starts, rows", len(ivs), len(at), len(r))
    if label == "all":
        hr = np.exp(pooled.fit(all_rows)[0])
        print("baseline", signals[at].sum(), exp.sum(), hr)
        assert (len(ivs), len(at), signals[at].sum()) == (244, 234, 31)
        assert round(exp.sum(), 2) == 39.77 and round(hr, 3) == 0.676
    g = spec.logp(full) - plain.logp(base)
    print("mean gain", g.mean(), "equal dates", np.mean([g[dates == d].mean()
                                                         for d in np.unique(dates)]))
    varying = np.maximum.reduceat(signals[:, 0], at) != np.minimum.reduceat(signals[:, 0], at)
    print("F/B/P", signals[at].sum(0), exp.sum(0), "mixed all/events",
          (r[:, :3].sum(1)>1).sum(), (r[at, :3].sum(1)>1).sum())
    for d in np.unique(dates):
        mask = dates == d
        print("date", d, "n", mask.sum(), "vary", varying[mask].sum(),
              "O", signals[at][mask].sum(0), "E", exp[mask].sum(0), "gain", g[mask].mean())
        if label == "all":
            # Descriptive only. The loss comparison above always uses locked fits.
            b = Model(x[:, 3:], at).fit(mask)
            v = np.exp(x[:, 3:] @ b)
            expected = np.add.reduceat(signals * v[:, None], at, axis=0) / np.add.reduceat(v, at)[:, None]
            print("date-adjusted scores", (signals[at] - expected)[mask].sum(0),
                  "date-specific F HR", np.exp(spec.fit(mask)[0]))


if __name__ == "__main__":
    np.set_printoptions(precision=8, suppress=True)
    args = list(map(Path, sys.argv[1:]))
    locked = lock(args[:3])
    data = may(*args[3:])
    test("all", data, *locked)
    test("omit sw140b", data, *locked, exclude=("sw140b",))
    test("omit uncertain", data, *locked, exclude=data[0]["UNCERTAIN"])
    test("same cluster", data, *locked, local=True)
