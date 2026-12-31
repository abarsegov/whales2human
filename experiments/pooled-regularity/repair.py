"""FL254. Sensitivity of pooled timing comparisons to S19A row repairs."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha1, sha256
from itertools import combinations
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool
import direction
import anchor

MEND = "0a266c4e81bfeea1ca2136a8eadffd144ada5e40"
CUTS = "7138223b62b4a8869ad4e5764afc3c8036bdc17a"


def blob(repo, oid):
    data = subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", oid])
    assert sha1(b"blob %d\0" % len(data)+data).hexdigest() == oid
    return data


def repaired(tmp, variant):
    source, table, may, lib, repo = map(Path, sys.argv[1:])
    script = tmp/"mend.py"
    script.write_bytes(blob(repo, MEND))
    (tmp/"rows.csv").write_bytes(blob(repo, CUTS))
    new = tmp/"variant.csv"
    args = ["--clicks"] if variant == "clicks" else []
    subprocess.run([sys.executable, "-I", "-B", str(script), str(table), str(new), *args],
                   stdout=subprocess.PIPE, check=True)
    with table.open(encoding="utf-8-sig", newline="") as f:
        before = dict(enumerate(csv.DictReader(f), 2))
    with new.open(encoding="utf-8-sig", newline="") as f:
        after = dict(enumerate(csv.DictReader(f), 2))
    assert all(r["Tag"] == after[i]["Tag"] for i, r in before.items())
    changed = {i for i in after if before.get(i) != after[i]}
    print(variant, "modified plus new", len(changed), "appended", len(after)-len(before),
          sha256(new.read_bytes()).hexdigest())
    # Verify the original panel first. Use a temporary manifest replacing
    # exactly one digest with the hash of the derived table just generated.
    here = tmp/"experiments"/"form-switch"
    here.mkdir(parents=True, exist_ok=True)
    (tmp/"tools").mkdir(exist_ok=True)
    (tmp/"tools"/"coda-pairs.csv").write_bytes(blob(repo, pool.LINKS))
    pins = pool.blob(source/"inputs.sha256", pool.INPUTS)
    old = sha256(table.read_bytes()).hexdigest().encode()
    assert pins.count(old) == 1
    (here/"inputs.sha256").write_bytes(pins.replace(old, sha256(new.read_bytes()).hexdigest().encode()))
    r = ModuleType("records")
    r.__file__ = str(here/"records.py")
    exec(compile(pool.blob(source/"records.py", pool.READER), r.__file__, "exec"), vars(r))
    rows = r.read(new, may)
    for row in rows:
        row.base = None
    return r.select(rows)[0], changed


def key(c):
    return (c.panel, *((r.tag, r.i) for r in (c.y, c.x, c.z)))


def signature(c):
    return tuple((r.role, r.n, tuple(r.m)) for r in (c.y, c.x, c.z))


def binary(cases):
    pairs = [pair for g in pool.partition(cases) for pair in combinations(g, 2)]
    xy = sum(pool.reg(a.x) != pool.reg(b.x) and pool.reg(a.z) != pool.reg(b.z) for a, b in pairs)
    print("pairs jointly varying", len(pairs), xy)


def score(label, cases, original):
    print("variant", label, "n S19A S04", len(cases),
          *(sum(c.panel == p for c in cases) for p in ("S19A", "S04")))
    binary(cases)
    series = {key(c): signature(c) for c in cases}
    assert len(series) == len(cases)
    edges, law = direction.cases_to_edges(cases, null=True)
    second = list(anchor.edges(cases))
    comparisons, rebuilt = {}, []
    for a, b in second:
        sign = anchor.change(b.z, a.z)
        cue = [anchor.change(b.x, a.x), anchor.change(b.y, a.y), anchor.change(b.y, a.z)]
        values = tuple(sign*p for p in cue)
        shared = (a.z.tag, a.z.i) == (b.y.tag, b.y.i)
        assert not shared or a.z is b.y and cue[2] == 0
        rebuilt.append((b.cluster, b.panel, *values))
        comparisons[key(a), key(b)] = (signature(a), signature(b), values, shared)
    assert Counter(rebuilt) == Counter(edges) and len(comparisons) == len(edges)
    if original:
        for name, old, new in zip(("triples", "edges"), original, (series, comparisons)):
            common = old.keys() & new.keys()
            print(name, "lost added retained-changed", len(old)-len(common), len(new)-len(common),
                  sum(old[k] != new[k] for k in common))
            assert {k: v for k, v in old.items() if (k if name == "triples" else k[0])[0] == "S04"} == {
                k: v for k, v in new.items() if (k if name == "triples" else k[0])[0] == "S04"}
    t = sum(e[2] for e in edges)
    tail, power = direction.calibration(law, t)
    print("T tail power", t, tail, "%.8f" % float(tail), "%.8f" % float(power))
    x, y, carry = direction.report("primary", edges)
    print("net vs carry credits", (x-carry)*len(edges))
    sel = [e for e, (a, b) in zip(rebuilt, second) if a.z is not b.y]
    direction.report("distinct", sel)
    blocks = defaultdict(list)
    for e in edges:
        blocks[e[0]].append(e)
    balanced = sum(map(direction.accuracy, blocks.values()))/len(blocks)
    print("balanced", "%.8f" % float(balanced))
    checks = [balanced]
    for p in ["S19A", "S04"]:
        checks.append(direction.report(p, [e for e in edges if e[1] == p])[0])
    clean = [c for c in cases if c.panel == "S04" or not any(
        r.multiple or r.shared for r in (c.x, c.y, c.z))]
    for name, part, mode in [("disjoint", list(pool.disjoint(cases)), "base"),
                             ("clean", clean, "base"), ("timing", cases, "timing"),
                             ("count", cases, "count")]:
        checks.append(direction.report(name, direction.cases_to_edges(part, mode)[0])[0])
    for i, k in enumerate(sorted({c.cluster for c in cases})):
        checks.append(direction.report("omit%02d" % i, [e for e in edges if e[0] != k])[0])
    print("replication gate", x >= F(3, 5) and x-max(y, carry) >= F(1, 20)
          and tail <= F(1, 20) and power >= F(4, 5) and min(checks) > F(1, 2))
    if not original:
        assert len(edges) == 63 and x*63 == 39 and y*63 == 29 and carry*63 == F(77, 2)
        assert tail == F(558587164118809038937, 12465611924840644608000)
    return series, comparisons


def main():
    here = Path(__file__).resolve().parent
    for name in ("pool", "direction", "anchor"):
        raw = subprocess.check_output([sys.executable, "-I", "-B", str(here/(name+".py")),
                                      *sys.argv[1:]], text=True)
        assert raw.splitlines() == (here/(name+".txt")).read_text(encoding="utf8").splitlines()
    print("original binary, direction and anchor outputs reproduced")
    print("sample N groups win loss tie X Y carry X>Y Y>X X>carry carry>X")
    cases, liberal = pool.roster()
    pool.verify(cases, liberal)
    original = score("original", cases, None)
    with TemporaryDirectory() as folder:
        for version in ["clicks", "both"]:
            cases, changed = repaired(Path(folder), version)
            score(version, cases, original)
    unmodified = [c for c in cases if c.panel != "S19A" or all(
        r.i not in changed for r in (c.y, c.x, c.z))]
    score("no-changed-rows", unmodified, original)


if __name__ == "__main__":
    main()
