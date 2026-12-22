"""Reflection around the immediate pre-coda pitch block. Frozen plan c42fbe06."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import math
from pathlib import Path
from statistics import mean
import sys

HASHES = {
    "joint_quiet_recheck.py": "35390c42db325b9317a77a094da80a435570be5e56b9dfed3f7385d74c5f8b1b",
    "recount_quiet.py": "fd7c131b8db9eef40b94351f3b587e2e763618162232e9cb3fd5afe60f191a4d",
}
APR = "2015091"


def grouped(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[x[key]].append(x)
    return groups


def eq(rows, key, cluster=False):
    def oneday(day):
        if cluster:
            return mean(mean(c[key] for c in part) for part in grouped(day, "id").values())
        return mean(c[key] for c in day)
    return mean(oneday(day) for day in grouped(rows, "day").values())


def measured(a, b, i, j):
    return tuple((a.block(i+d), b.block(j+d)) for d in (-60, -20, 20))


def both(x, ref, f=.8):
    return int(all(t < f*r for t, r in zip(x, ref)))


def evaluate(blocks):
    l, c, r = blocks
    left, right = both(l, c), both(r, c)
    return dict(L=left, R=right, D=right-left, prior=both(c, l),
                strict=right*both(r, l), drift=right*both(c, l, 1),
                sign=both(r, l, 1)-both(l, r, 1))


def compare(api, cue, traces):
    i, j = api.onset(cue["sa"]), api.onset(cue["sb"])
    a, b = traces[cue["ta"]], traces[cue["tb"]]
    assert a.valid(i) and b.valid(j)
    blocks = measured(a, b, i, j)
    x = dict(day=cue["day"], sa=cue["sa"], **evaluate(blocks))
    placebo = []
    for d in api.SHIFTS:
        u, v = i+10*d, j+10*d
        if not (a.valid(u) and b.valid(v)):
            continue
        pre = a.block(u-20), b.block(v-20)
        if all(min(p, q) > 0 and abs(math.log(q/p)) <= api.FACTOR
               for p, q in zip(blocks[1], pre)):
            placebo.append(evaluate(measured(a, b, u, v)))
    if len(placebo) >= api.MIN_MATCH:
        for k in ("R", "L", "D"):
            x["control"+k] = mean(t[k] for t in placebo)
            x["gain"+k] = x[k] - x["control"+k]
        assert abs(x["gainD"] - (x["gainR"]-x["gainL"])) < 1e-12
    for di, dj in product((-1, 0, 1), repeat=2):
        x[di, dj] = evaluate(measured(a, b, i+di, j+dj))["D"]
    assert x["D"] == x[0, 0]
    return x


def counts(part):
    cells = Counter((x["L"], x["R"]) for x in part)
    print(len(part), cells[0, 1], cells[1, 0], cells[1, 1], cells[0, 0],
          *(sum(x[k] for x in part) for k in ("prior", "strict", "drift", "sign")),
          f'{mean(x["D"] for x in part):+.6f}')


def display(label, rows, matched):
    rows = [x.copy() for x in rows]
    print(label, "n Ronly Lonly both neither prior strict alreadyFalling signSum D")
    for day, part in sorted(grouped(rows, "day").items()):
        last, cluster = -math.inf, 0
        for x in sorted(part, key=lambda z: z["sa"]):
            cluster += int(x["sa"]-last > 600)
            x["id"] = (day, cluster)
            last = x["sa"]
        print(day, end=" ")
        counts(part)
        if matched:
            print("shifts", day, "ctlR ctlL gainR gainL gainD",
                  *(f"{eq(part,k):+.6f}" for k in
                    ("controlR", "controlL", "gainR", "gainL", "gainD")))
    trimmed = [x for x in rows if x["day"] != APR]
    for title, subset in (("all", rows), ("noApr1", trimmed)):
        print(title, end=" ")
        counts(subset)
        keys = ["R", "L", "D", "prior", "sign"]
        if matched:
            keys += ["gainR", "gainL", "gainD"]
        print("equal-date", title, *(k+"="+format(eq(subset, k), "+.6f") for k in keys))

    clusters = grouped(trimmed, "id")
    print("clusters gapped by >600s", [(k, len(v)) for k, v in sorted(clusters.items())])
    for key in (["D", "gainD"] if matched else ["D"]):
        remain = []
        for k in clusters:
            kept = [x for x in trimmed if x["id"] != k]
            if len(grouped(kept, "day")) == len(grouped(trimmed, "day")):
                remain.append(eq(kept, key))
        cluster_scores = [mean(x[key] for x in g) for g in clusters.values()]
        print(key, "positive clusters", sum(z > 0 for z in cluster_scores),
              "equal-cluster", f"{eq(trimmed,key,True):+.6f}",
              "unsupported drops", len(clusters)-len(remain), "range",
              f"{min(remain):+.6f} {max(remain):+.6f}")
    if not matched:
        offsets = list(product((-1, 0, 1), repeat=2))
        print("offsets ordered (-1,-1) to (1,1) noApr1",
              *(f"{eq(trimmed,k):+.6f}" for k in offsets))
        print("positive days noApr1",
              sum(eq(day, "D") > 0 for day in grouped(trimmed, "day").values()))


def run(code, csv, folder):
    for filename, expected in HASHES.items():
        assert sha256((code/filename).read_bytes()).hexdigest() == expected
    sys.path.insert(0, str(code.resolve()))
    import joint_quiet_recheck as api
    import recount_quiet as original

    cues, used = api.build_cues(api.read_codas(csv))
    parent = original.select(csv)
    assert len(cues) == len(parent) == 51 and len(used) == 222
    assert {(c["ra"], c["rb"]) for c in cues} == {(r[-2], r[-1]) for r in parent}
    tr = {key: api.Trace(folder, key) for key in api.PRH_SHA}
    rows = [compare(api, c, tr) for c in cues]
    use = [x for x in rows if "gainD" in x]
    assert sum(x["R"] for x in rows) == 17
    assert len(use) == 36 and sum(x["R"] for x in use) == 13
    assert round(eq(use, "gainR"), 4) == .4951
    assert round(eq([x for x in use if x["day"] != APR], "gainR"), 4) == .2426
    print("parent rows, matched denominator and later gains verified")
    display("original", rows, False)
    display("matched", use, True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
