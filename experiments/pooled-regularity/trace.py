"""FL255. Follow one additional contrast through both repair operations."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anchor
import direction
import pool
import repair


def edge(a, b):
    return repair.key(a), repair.key(b)


def normalized(law):
    size = sum(law.values())
    return {k: Fraction(v, size) for k, v in law.items() if v}


def profile(cases):
    values = {}
    for a, b in anchor.edges(cases):
        z = anchor.change(b.z, a.z)
        values[edge(a, b)] = tuple(z*anchor.change(u, v) for u, v in
                                   [(b.x, a.x), (b.y, a.y), (b.y, a.z)])
    rows, law = direction.cases_to_edges(cases, null=True)
    assert Counter(v[2:] for v in rows) == Counter(values.values())
    return values, normalized(law)


def without(cases, removed):
    joint = Counter({0: 1})
    for cell in pool.partition(cases):
        g = sorted(cell, key=lambda c: c.z.s)
        signs = tuple(0 if a.z.e >= b.z.s or edge(a, b) == removed else anchor.change(b.z, a.z)
                      for a, b in pairwise(g))
        if signs:
            joint = pool.combine(joint, direction.reference(tuple(anchor.ratio(c.x) for c in g), signs))
    return normalized(joint)


def merge(x, y, lines, cut_parent):
    # For a split include the appended pieces, ordered as in mend.py.
    header, core = x[0], []
    n = min(len(x), len(y))
    assert header == y[0] and (len(y) == n or len(y)-n == len(cut_parent))
    for i in range(1, n):
        core.append((y if i+1 in lines else x)[i])
    new = [s for s, parent in zip(y[n:], cut_parent) if parent in lines]
    return [header]+core+new


def reread(tmp, text):
    src, table, may, lib, repo = map(Path, sys.argv[1:])
    new = tmp/"hybrid.csv"
    data = ("\n".join(text)+"\n").encode()
    new.write_bytes(data)
    here = tmp/"experiments"/"form-switch"
    pins = pool.blob(src/"inputs.sha256", pool.INPUTS)
    old = sha256(table.read_bytes()).hexdigest().encode()
    assert pins.count(old) == 1
    (here/"inputs.sha256").write_bytes(pins.replace(old, sha256(data).hexdigest().encode()))
    r = ModuleType("records")
    r.__file__ = str(here/"records.py")
    exec(compile(pool.blob(src/"records.py", pool.READER), r.__file__, "exec"), vars(r))
    rows = r.read(new, may)
    for row in rows:
        row.base = None
    return r.select(rows)[0]


def may_profile(cases):
    return {repair.key(c): repair.signature(c) for c in cases if c.panel == "S04"}


def main(tmp):
    cases, relaxed = pool.roster()
    pool.verify(cases, relaxed)
    ref = may_profile(cases)
    groups = [cases]
    data = [Path(sys.argv[2]).read_text(encoding="utf8").splitlines()]
    for version in ("clicks", "both"):
        group, _ = repair.repaired(tmp, version)
        groups.append(group)
        data.append((tmp/"variant.csv").read_text(encoding="utf8").splitlines())
    profiles = [profile(c) for c in groups]
    (old, base), (partial, first), (full, final) = profiles
    assert list(map(len, (old, partial, full))) == [63, 64, 63]
    assert old.keys() == full.keys() and old.keys() < partial.keys()
    added, = partial.keys()-old.keys()
    print("extra signed X Y carry", *partial[added])
    print("common scores changed partial/full",
          sum(old[k] != partial[k] for k in old), sum(old[k] != full[k] for k in old))
    print("same exact law original vs both", base == final)
    print("same law with added contrast masked in partial", base == without(groups[1], added))
    positions = [(f"{t}.{role}", line) for t, key in zip("ab", added)
                 for role, (_, line) in zip("YXZ", key[1:])]
    assert all(k[0] == "S19A" for k in added)
    with (tmp/"rows.csv").open(encoding="utf-8-sig", newline="") as handle:
        listed = {int(r["line"]): len(r["clicks"].split()) for r in csv.DictReader(handle)}
    parents = [i for i, parts in sorted(listed.items()) for _ in range(parts-1)]
    assert len(data[2])-len(data[0]) == len(parents) == 27
    print("stage row positions intervention n extra X-carry*2 matches-from matches-to")
    for stage in (1, 2):
        x, y = data[stage-1:stage+1]
        source, target = profiles[stage-1:stage+1]
        all_changes = {i for i, (s, t) in enumerate(zip(x, y), 1) if s != t}
        if stage == 2:
            all_changes.update(parents)
        assert merge(x, y, set(), parents) == x
        assert merge(x, y, all_changes, parents) == y
        for lines, expected in [(x, source), (y, target)]:
            endpoint = reread(tmp, lines)
            assert may_profile(endpoint) == ref and profile(endpoint) == expected
        possible = sorted({i for name, i in positions if i in all_changes})
        print("stage", stage, "directly affected source lines", len(possible))
        for line in possible:
            names = ",".join(name for name, i in positions if i == line)
            for action, members in [("alone", {line}), ("revert", all_changes-{line})]:
                group = reread(tmp, merge(x, y, members, parents))
                assert may_profile(group) == ref
                result = profile(group)
                values = result[0]
                print(stage, line if line in listed else "unlisted", names, action, len(values),
                      added in values, sum(x-c for x, _, c in values.values()),
                      result == source, result == target)


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        main(Path(directory))
