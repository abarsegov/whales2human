"""FL215. Catalogue forecast geometry conditional on T-4531's case roster."""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha1
from math import fsum, log, prod
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

SOURCE = "d2ab22a1089916ff05261a6b4e1ac9bb1df2a4ea"
VIEW = "e53c56648399f475e24362a5442157bb6596e90f"


def load():
    code, table = map(Path, sys.argv[1:])
    data = code.read_bytes()
    assert sha1(b"blob %d\0" % len(data)+data).hexdigest() == SOURCE
    model = ModuleType("reference")
    model.__file__ = str(code.resolve())
    exec(compile(data, model.__file__, "exec"), vars(model))
    model.self_test()
    with TemporaryDirectory() as tmp:
        model.LINKS = Path(tmp)/"coda-pairs.csv"
        model.LINKS.write_bytes(subprocess.check_output(["git", "cat-file", "blob", VIEW]))
        rows, linked = model.rows_from(table)
    cells, drops = model.screen(rows, linked)
    cases, _ = model.score_cases(cells)
    assert len(rows) == 8719 and len(rows)-sum(drops.values()) == 1500
    assert len(cases) == 38 and len({c["date"] for c in cases}) == 22
    assert sum(c["labels"] for c in cases) == 81 and sum(c["unseen"] for c in cases) == 9
    return cases


def bounds(ratios, m, u):
    # One known coordinate can appear only once. Unseen may repeat.
    known, unseen = ratios[:-1], ratios[-1]
    assert 0 <= u <= m and 0 <= m-u <= len(known) and min(ratios) > 0
    ordered = sorted(known, reverse=True)
    extended = sorted(known + [unseen]*m, reverse=True)
    k = m-u
    fixed = tuple(prod(v[:k])*unseen**u for v in [ordered, ordered[::-1]])
    free = tuple(prod(v[:m]) for v in [extended, extended[::-1]])
    # Independent dynamic programming by number of distinct known forms.
    dp = {0: (F(1), F(1))}
    for r in known:
        for n in sorted(dp, reverse=True):
            if n >= m:
                continue
            high, low = dp[n]
            a, b = dp.get(n+1, (high*r, low*r))
            dp[n+1] = max(a, high*r), min(b, low*r)
    best = {n: (a*unseen**(m-n), b*unseen**(m-n)) for n, (a, b) in dp.items()}
    assert best[k] == fixed
    assert free == (max(a for a, b in best.values()), min(b for a, b in best.values()))
    return (max(ratios)**m, min(ratios)**m), free, fixed


def weights(cases):
    days = Counter(c["date"] for c in cases)
    return [F(1, len(days)*days[c["date"]]) for c in cases]


def stats(c):
    p, q = c["named"], c["common"]
    assert sum(p) == sum(q) == 1 and min(p+q) > 0
    ratios = [x/y for x, y in zip(p, q)]
    m, u = c["labels"], c["unseen"]
    intervals = bounds(ratios, m, u)
    vocab = c["vocabulary"]
    actual = prod(ratios[vocab.index(v) if v in vocab else -1] for v in c["target_forms"])
    for hi, lo in intervals:
        assert lo <= actual <= hi
    assert intervals[0][0] >= intervals[1][0] >= intervals[2][0]
    gain = log(actual)/m
    assert abs(gain-(c["losses"]["common"]-c["losses"]["named"])) < 1e-12
    kp = fsum(x*log(r) for x, r in zip(p, ratios))
    kq = fsum(x*log(r) for x, r in zip(q, ratios))
    tv = sum(abs(x-y) for x, y in zip(p, q))/2
    assert min(kp, -kq)+1e-13 >= 2*tv**2
    return (gain, *(log(v)/m for interval in intervals for v in interval), kp, kq, tv)


def report(name, cases):
    w = weights(cases)
    assert sum(w) == 1
    columns = zip(*(stats(c) for c in cases))
    values = [fsum(x*y for x, y in zip(col, w)) for col in columns]
    print(name, len(cases), len({c["date"] for c in cases}),
          *(f"{x:+.8f}" for x in values))
    return values


def main():
    assert bounds([F(3), F(1), F(2)], 3, 1)[1:] == ((12, 4), (6, 6))
    assert bounds([F(3), F(1), F(2)], 2, 2)[-1] == (4, 4)
    cases = load()
    w = weights(cases)
    losses = [fsum(a*c["losses"][k] for a, c in zip(w, cases))
              for k in ["named", "common", "shifted", "focal"]]
    assert [round(v, 6) for v in losses] == [1.614863, 1.614016, 1.633701, 1.605167]
    print("input, screening, scores, distinct-label and subset checks passed")
    print("named shared reassigned focal", *(f"{v:.6f}" for v in losses))
    print("sample N days gain single-hi lo distinct-hi lo fixed-hi lo E_named E_shared TV")
    result = report("all", cases)
    print("upper below .02, single / distinct / fixed", *(result[i] < .02 for i in [1, 3, 5]))
    for i, year in enumerate(sorted({c["date"].year for c in cases}), 1):
        report("omit-year-"+str(i), [c for c in cases if c["date"].year != year])


if __name__ == "__main__":
    main()
