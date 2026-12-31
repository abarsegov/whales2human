"""FL206. Score one shared cue on the T-5358 roster. Aggregate output only."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha1
from itertools import combinations
from math import comb
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

READER = "c7a532dbfcb42cb943b13c759e8c67da0e75560b"
INPUTS = "e8146429ed07282571278ea850661239bed9a3e7"
LINKS = "e53c56648399f475e24362a5442157bb6596e90f"


def blob(path, pinned):
    data = path.read_bytes()
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == pinned
    return data


def roster():
    assert __debug__
    src, table, folder, lib, repo = map(Path, sys.argv[1:])
    sys.path.insert(0, str(lib.resolve()))
    import xlrd
    assert xlrd.__version__ == "2.0.2"
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        here = root / "experiments" / "form-switch"
        here.mkdir(parents=True)
        (root / "tools").mkdir()
        (root / "tools" / "coda-pairs.csv").write_bytes(
            subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", LINKS])
        )
        (here / "inputs.sha256").write_bytes(blob(src / "inputs.sha256", INPUTS))
        r = ModuleType("records")
        r.__file__ = str(here / "records.py")
        exec(compile(blob(src / "records.py", READER), r.__file__, "exec"), vars(r))
        rows = r.read(table, folder)
    for row in rows:
        row.base = None  # skips only the separate terminal-gap score after retention
    return r.select(rows)[0], r.select(rows, True)[0]


def reg(r):
    return 2 * max(r.gaps) <= 3 * min(r.gaps)


def form(r):
    return (r.n, reg(r)) if r.n <= 7 else (8, None)


def partition(cases, mode="base"):
    cells = defaultdict(list)
    for c in cases:
        extra = ()
        if mode == "timing":
            extra = (c.z.s - c.x.e < 2, c.x.e - c.x.s < 1)
        if mode == "count":
            extra = (c.z.n,)
        key = c.x.scope, c.x.role, c.x.n, form(c.y), extra
        cells[key].append(c)
    assert all(len({a.date for a in g}) == 1 for g in cells.values())
    return list(cells.values())


def verify(cases, overlap):
    assert Counter(c.panel for c in cases) == {"S19A": 147, "S04": 26}
    for group, expected in [(cases, (173, 50, 34, 8)), (overlap, (355, 77, 51, 10))]:
        changes = [c for c in group if form(c.y) != form(c.z)]
        active = defaultdict(set)
        for cell in partition(group):
            if len({reg(c.x) for c in cell}) < 2 or len({form(c.z) for c in cell}) < 2:
                continue
            for c in cell:
                if form(c.z) != form(c.y) and c.z.n != c.x.n:
                    active[c.x.n, form(c.y), form(c.z)].add(c.date)
        assert max(map(len, active.values())) == 1
        assert (len(group), len(changes), sum(c.z.n != c.x.n for c in changes),
                2 * len(active)) == expected


def law(n, k, m):
    p = Counter({j: comb(k, j) * comb(n - k, m - j)
                 for j in range(max(0, k + m - n), min(k, m) + 1)})
    assert sum(p.values()) == comb(n, m)
    if comb(n, m) <= 50000:
        brute = Counter(sum(i < k for i in pick) for pick in combinations(range(n), m))
        assert brute == p
    return p


def combine(a, b):
    out = Counter()
    for i, u in a.items():
        for j, v in b.items():
            out[i + j] += u * v
    return out


def stats(p, observed):
    assert p[observed] > 0
    den = sum(p.values())
    alt = sum(w * 4**j for j, w in p.items())
    budget = F(den, 20)
    whole = randomized = 0
    for j in sorted(p, reverse=True):
        take = min(p[j], budget)
        randomized += take * 4**j
        if take == p[j]:
            whole += p[j] * 4**j
        budget -= take
    assert not budget
    return (F(sum(j*w for j, w in p.items()), den),
            F(sum(w for j, w in p.items() if j >= observed), den),
            F(p[max(p)], den), F(randomized, alt), F(whole, alt))


def margin(g):
    return len(g), sum(reg(c.z) for c in g), sum(reg(c.x) for c in g)


def score(label, cases, mode="base"):
    cells = partition(cases, mode)
    active = []
    p = Counter({0: 1})
    mean = 0
    for g in cells:
        n, k, m = margin(g)
        mean += F(k * m, n)
        if 0 < k < n and 0 < m < n:
            active.append(g)
        p = combine(p, law(n, k, m))
    obs = sum(reg(c.x) and reg(c.z) for c in cases)
    mu, tail, least, power, whole = stats(p, obs)
    assert mu == mean
    print(label, len(cases), len(cells), len(active), sum(map(len, active)),
          len({g[0].date for g in active}), len({g[0].cluster for g in active}),
          obs, f"{float(mu):.4f}", f"{float(obs-mu):+.4f}",
          *(f"{float(x):.6f}" for x in (tail, least, power, whole)))
    if label == "both":
        print("active (size, regular Z, regular X) counts", sorted(Counter(map(margin, active)).items()))
        print("exact mean, tail, minimum, power, whole", mu, tail, least, power, whole)
    return obs > mu, tail <= F(1, 20) and power >= F(4, 5)


def disjoint(cases):
    seen = set()
    for c in sorted(cases, key=lambda c: (c.z.tag, c.z.s)):
        rows = {(r.tag, r.i) for r in (c.y, c.x, c.z)}
        if seen.isdisjoint(rows):
            seen.update(rows)
            yield c


def main():
    p = Counter({0: 1})
    for nkm in [(5, 3, 4), (4, 2, 2), (2, 1, 1), (3, 3, 1)]:
        p = combine(p, law(*nkm))
    # x^3 (3 + 2x) (1 + 4x + x^2) (1 + x) scaled by three.
    assert p == {i: 3*v for i, v in enumerate([3, 17, 25, 13, 2], 3)}
    assert stats(p, 4) == (F(49, 10), F(19, 20), F(1, 30), F(576, 1815), F(512, 1815))
    cases, liberal = roster()
    verify(cases, liberal)
    print("parent and enumeration checks passed")
    print("subset N cells active rows dates linked H E excess tail min-tail power whole")
    positive, adequate = score("both", cases)
    checks = [positive]
    for panel in ("S19A", "S04"):
        checks.append(score(panel, [c for c in cases if c.panel == panel])[0])
    for mode in ("timing", "count"):
        checks.append(score(mode, cases, mode)[0])
    checks.append(score("liberal", liberal)[0])
    checks.append(score("disjoint", list(disjoint(cases)))[0])
    clean = [c for c in cases if c.panel == "S04" or not any(
        r.multiple or r.shared for r in (c.y, c.x, c.z))]
    checks.append(score("clean", clean)[0])
    for i, cluster in enumerate(sorted({c.cluster for c in cases}), 1):
        checks.append(score(f"omit{i:02}", [c for c in cases if c.cluster != cluster])[0])
    print("replication gate", adequate and all(checks))


if __name__ == "__main__":
    main()
