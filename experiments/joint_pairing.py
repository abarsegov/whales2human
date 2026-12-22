"""Local off-diagonal re-pairing, b945d2ae. Keep exact fractions through aggregation."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint_mirror as jm


def joint(rows, side):
    a, b = zip(*(r[side] for r in rows))
    n = len(rows)
    both = sum(x*y for x, y in zip(a, b))
    diagonal = F(both, n)
    chance = F(sum(a)*sum(b), n*n)
    other = F(sum(a)*sum(b)-both, n*(n-1))
    shifts = [F(sum(a[i]*b[(i+d) % n] for i in range(n)), n) for d in range(1, n)]
    assert mean(shifts) == other
    assert diagonal-other == (diagonal-chance)*F(n, n-1)
    return diagonal, chance, other


def unit(key, rows):
    (r, p, q), (l, u, v) = [joint(rows, side) for side in ("R", "L")]
    return dict(id=key, day=key[0], n=len(rows), right=r, prodR=p, altR=q, exR=r-q,
                left=l, prodL=u, altL=v, exL=l-v, raw=r-l, marg=p-u,
                cov=r-p-l+u, diff=r-q-l+v)


def summary(rows, pooled=False, balance=False):
    def one(g, k):
        if balance:
            return mean(x[k] for x in g)
        return sum(x[k]*x["n"] for x in g)/sum(x["n"] for x in g)
    by = jm.grouped(rows, "day")
    v = {k: one(rows, k) if pooled else mean(one(g, k) for g in by.values())
         for k in rows[0] if k not in ("day", "id", "n")}
    assert v["raw"] == v["marg"] + v["cov"]
    assert v["diff"] == v["exR"] - v["exL"]
    return v


def clusters(rows, gap):
    groups = []
    for day, part in sorted(jm.grouped(rows, "day").items()):
        if day == jm.APR:
            continue
        last, idx = None, 0
        for c in sorted(part, key=lambda z: z["sa"]):
            if last is None or c["sa"] - last > gap:
                groups.append(((day, idx), []))
                idx += 1
            groups[-1][1].append(c)
            last = c["sa"]
    return [unit(k, g) for k, g in groups if len(g) > 1]


def decimal(x):
    return f"{float(x):+.6f}"


def present(name, rows, gap):
    units = clusters(rows, gap)
    by = jm.grouped(units, "day")

    def show(key, subset, **opts):
        print(key, sum(u["n"] for u in subset),
              *map(decimal, summary(subset, **opts).values()))

    print(name, "n right prodR altR exR left prodL altL exL raw marg cov diff")
    for u in units:
        show("cluster-%s-%s" % u["id"], [u])
    for d, group in by.items():
        show(d, group)
    show("equal-date", units)
    show("pooled", units, pooled=True)
    show("equal-cluster", units, balance=True)
    for key in ("exR", "diff"):
        values = [summary([x for x in units if x != u])[key] for u in units]
        print(key, "positive dates", sum(summary(g)[key] > 0 for g in by.values()),
              "drop-cluster", decimal(min(values)), decimal(max(values)),
              "loss of dates", sum(len(g) == 1 for g in by.values()))
        print("drops", key, *map(decimal, values))


def run(code, table, folder):
    for filename, digest in jm.HASHES.items():
        assert sha256((code/filename).read_bytes()).hexdigest() == digest
    sys.path.insert(0, str(code.resolve()))
    import joint_quiet_recheck as api
    cues, _ = api.build_cues(api.read_codas(table))
    assert len(cues) == 51
    traces = {tag: api.Trace(folder, tag) for tag in api.PRH_SHA}
    matched = [c for c in cues if "gainD" in jm.compare(api, c, traces)]
    assert len(matched) == 36

    def get(sub, di=0, dj=0):
        result = []
        for cue in sub:
            i, j = api.onset(cue["sa"])+di, api.onset(cue["sb"])+dj
            l, c, r = jm.measured(traces[cue["ta"]], traces[cue["tb"]], i, j)
            result.append(dict(day=cue["day"], sa=cue["sa"],
                               L=tuple(int(x < .8*y) for x, y in zip(l, c)),
                               R=tuple(int(x < .8*y) for x, y in zip(r, c))))
        return result

    rows = get(cues)
    assert sum(all(x["R"]) for x in rows) == 17 and sum(all(x["L"]) for x in rows) == 9
    products = []
    for g in jm.grouped(rows, "day").values():
        a, b = zip(*(x["R"] for x in g))
        products.append(F(sum(a)*sum(b), len(g)**2))
    print("original four-date product", mean(products), decimal(mean(products)))
    assert round(float(mean(products)), 3) == .356
    present("local", rows, 600)
    present("whole-date", rows, float("inf"))
    present("supported", get(matched), 600)
    for di, dj in product((-1, 0, 1), repeat=2):
        agg = summary(clusters(get(cues, di, dj), 600))
        print("offset", di, dj, "exR and diff", decimal(agg["exR"]), decimal(agg["diff"]))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
