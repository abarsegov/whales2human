"""FL243. Whole-wearer folds and removal of any linked, doubtful or off-tag mark."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import shrink

BAD = ("7138223b62b4a8869ad4e5764afc3c8036bdc17a",
       "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
SHARED = ("ba595c1890613f6619598b8293ba375d1e04f14f",
          "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2")
DEP = ("ae798904cb481f66eba65af4ebf4f6c482e9cdde",
       "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")


def read(spec):
    return score.table(score.blob(spec[0]), spec[1])


def identities(raw):
    ids, starts = defaultdict(set), defaultdict(list)
    for i, r in raw.items():
        if r["Focal"] != "1.0":
            continue
        v = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        d = datetime.strptime(v, "%d-%m-%Y").date().isoformat()
        assert r["IDN"].strip()
        ids[d].add(r["IDN"].strip())
        starts[d, r["Tag"]].append((float(r["TsTo"]), i))
    labels = {d: d for d in ids}
    for x, y in combinations(sorted(ids), 2):
        if ids[x] & ids[y]:
            a, b = sorted([labels[x], labels[y]])
            labels = {k: a if v == b else v for k, v in labels.items()}
    for d in ids:
        component = {d}
        while True:
            known = set.union(*(ids[k] for k in component))
            new = {e for e, people in ids.items() if known & people}
            if component == new:
                break
            component = new
        assert component == {k for k in ids if labels[k] == labels[d]}
        assert all(not (ids[e] & known) for e in ids if e not in component)
    print("focal ids dates components", len(set.union(*ids.values())), len(ids), len(set(labels.values())))
    return labels, starts


def restrict(raw, groups, starts):
    def lines(spec):
        return {int(r[k]) for r in read(spec) if r["table"] == "S19A"
                for k in ("line", "other_line")}
    linked = lines((score.PAIR, score.PKEY))
    disputed = lines(SHARED) | {int(r["line"]) for r in read(BAD)}
    dep = {("20"+r["tag"][2:4], "sw"+r["tag"][5:]):
           (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in read(DEP)}

    def check(c):
        seq = c.p, c.a, c.t
        a, tag = c.session
        if tag == "sw133b" or (a[:4], tag) not in dep:
            return "tag"
        on, off = dep[a[:4], tag]
        if any(not on <= u.t < u.end < off for u in seq):
            return "attachment"
        if any(u.idx in linked for u in seq):
            return "linked"
        if any(u.idx in disputed for u in seq):
            return "disputed"
        if any(u.wearer != (int(raw[u.idx]["Whale"]) == 1)
               or int(raw[u.idx]["Whale"]) < 1 for u in seq):
            return "role"
        rec = {raw[u.idx]["REC"].strip() for u in seq}
        if len(rec) != 1 or "" in rec:
            return "recording"
        if {i for t, i in starts[c.session] if c.p.t <= t <= c.t.t} != {c.p.idx, c.t.idx}:
            return "adjacency"
        return "keep"

    losses, valid = Counter(), defaultdict(list)
    for key, seq in groups.items():
        for c in seq:
            reason = check(c)
            losses[reason] += 1
            if reason == "keep":
                valid[key].append(c)
    print("first criterion", sorted(losses.items()))
    return dict(valid)


def held(groups, labels):
    denom = Counter()
    for (day, _), v in groups.items():
        denom[day] += len(v)
    for lab in sorted({labels[d] for d in denom}):
        training = [v for (day, tag), v in groups.items() if labels[day] != lab]
        fits = score.fit(training)
        cold = [mean(score.residual(c, b) for seq in training for c in seq) for b in fits]
        for (day, _), seq in groups.items():
            if labels[day] != lab:
                continue
            weight = Q(1, len(denom)*denom[day])
            y = [c.xyz[2] for c in seq]
            replay = [score.forecast(seq, b, t, y) for b, t in zip(fits, cold)]
            for j, c in enumerate(seq):
                r = [score.residual(c, b) for b in fits]
                h = [mean(score.residual(p, b) for p in seq[:j]) if j else t
                     for b, t in zip(fits, cold)]
                for i in (0, 1):
                    pred, available = replay[i][j]
                    assert available == j and r[i]-h[i] == y[j]-pred
                yield day, j, weight, r, h, cold


def report(name, groups, labels):
    rows = list(held(groups, labels))
    blocks = shrink.aggregate(rows)
    daily = shrink.direct(rows, Q(0), Q(1))
    base, full = shrink.check(rows, blocks, Q(0), Q(1))
    print(name, "returns dates components", len(rows), len(daily), len({labels[d] for d in daily}))
    diff = {k: b-f for k, (b, f) in daily.items()}
    drops = [mean(v for d, v in diff.items() if labels[d] != k) for k in {labels[d] for d in daily}]
    assert mean(diff.values()) == base-full
    print(name, "own full gain fraction omit_min omit_max",
          score.fmt([base, full, base-full, (base-full)/base, min(drops), max(drops)]))
    if name == "parent":
        assert abs(base-full+.02237623) < 5.1e-9
        return
    (gain, t, a), high, size = shrink.search(blocks)
    b, f = shrink.check(rows, blocks, t, a)
    assert (b-f)/b == gain and gain <= high <= gain+Q(1, 10000)
    print(name, "cells", size, "fraction bounds", score.fmt([gain, high]),
          "k", shrink.kstr(t), "a", score.fmt([a]))


def main(path):
    raw = dict(enumerate(score.table(Path(path).read_bytes(), score.PIN), 2))
    groups = score.roster(path)
    labels, starts = identities(raw)
    report("parent", groups, {k: k for k in labels})
    report("whole", groups, labels)
    report("subset", restrict(raw, groups, starts), labels)


if __name__ == "__main__":
    main(sys.argv[1])
