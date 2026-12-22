"""OP-01. See opening-roles.md for inputs, verification and invocation."""
import contextlib
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import io
from itertools import accumulate
from pathlib import Path
import runpy
from statistics import mean
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opening_cases as oc

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CODE = "d31d6af10f4febac823e546e98f8170e8f238a59839caeaa8a4319769fc295b5"


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def verify(original, source, groups):
    # Compare every decision with the pinned author's program. Its S01 reader
    # expects a relative manifest containing the S01 digest.
    if sha256(original.read_bytes()).hexdigest() != CODE:
        raise ValueError("T-1549 code mismatch")
    mod = runpy.run_path(str(original))
    with TemporaryDirectory() as temp, contextlib.chdir(temp):
        Path("experiments").mkdir()
        Path("experiments/inputs.sha256").write_text(S01 + "  S01/sperm-whale-dialogues.csv\n")
        rows = mod["load"]("S01", source)
    bad = mod["breaks"](rows)
    assert len(rows) == 3840 and len(bad) == 696
    for trim, cases in enumerate(groups):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            expected = mod["select"](rows, bad.copy(), trim)
            mod["report"]("S01", trim, expected)
        by_ids = {x["ids"]: x for x in cases}
        assert len(expected) == len(cases) == len(by_ids) == [238, 195][trim]
        for d, loc, cell, a, y, tie, rot in expected:
            x = by_ids[loc[1:]]
            assert (d, loc[0], cell, a, y, tie, rot) == tuple(
                x[k] for k in ("day", "rec", "cell", "a", "y", "tie", "rot"))
        lines = [l.split() for l in buf.getvalue().splitlines() if l.startswith("case ")]
        assert len(lines) == len(cases)
        for line in lines:
            c = by_ids[tuple(map(int, line[5:10]))]
            assert [f"{c[k]:.8f}" for k in "pqr"] == line[15:18]
        print("verified", len(cases), "case definitions and p/q/r to 8 decimals")
    return mod


def summary(cases, label, constant_records):
    by_day = defaultdict(list)
    for x in cases:
        by_day[x["day"]].append([(x[k]-x["y"])**2 for k in "pqr"])
    if not by_day:
        print(label, 0)
        return
    daily = [tuple(map(mean, zip(*losses))) for losses in by_day.values()]
    losses = tuple(map(mean, zip(*daily)))
    vs = [x for x in cases if x["a"] != x["cell"][0]]
    good = sum(not x["tie"] and x["a"] == x["y"] for x in vs)
    tied = sum(x["tie"] for x in vs)
    if label == "full":
        assert [round(t, 5) for t in losses] == [.26461, .25826, .27955]
        assert (len(by_day), sum(x["y"] for x in cases), good, len(vs)) == (12,128,53,104)
    records = {x["rec"] for x in cases}
    flips = [x for x in cases if x["a"] != x["rot"]]
    print(label, "n rec dates", len(cases), len(records), len(daily),
          "opposed correct ties n days up", good, tied, len(vs),
          len({x["day"] for x in vs}), sum(x["a"] for x in vs),
          "flips n rec", len(flips), len({x["rec"] for x in flips}),
          "identity rows", sum(x["rec"] in constant_records for x in cases))
    print("  Brier history plusA rotated", *(f"{v:.6f}" for v in losses),
          "gain vs .5 %.6f" % (.25-losses[1]))
    if len(daily) > 1:
        for j in (0, 2):
            delta = [row[j]-row[1] for row in daily]
            omit = [(sum(delta)-x)/(len(delta)-1) for x in delta]
            print("  gain vs", ["history", "", "rotation"][j], "%.6f omit %.6f %.6f" %
                  (mean(delta), min(omit), max(omit)))


def gaps(row):
    return tuple(oc._ns(row.get(f"ICI{j}") or 0) for j in range(1, int(row["nClicks"])))


def link(base, other, tol):
    candidates = defaultdict(list)
    for j, row in other.items():
        g = gaps(row)
        if g and min(g) > 0:
            candidates[row["Tag"], len(g)].append((oc._ns(row["TsTo"]), g, j))
    edges = []
    for i, row in base.items():
        g, t = gaps(row), oc._ns(row["TsTo"])
        if not g or min(g) <= 0:
            continue
        for s, h, j in candidates[row["REC"][:6], len(g)]:
            if abs(s-t) <= tol and all(abs(a-b) <= tol for a,b in zip(g,h)):
                edges.append((i,j))
    left = Counter(i for i,j in edges)
    right = Counter(j for i,j in edges)
    pairs = {i:j for i,j in edges if left[i] == right[j] == 1}
    focal = {i:int(float(other[j]["Focal"])) for i,j in pairs.items()
             if other[j]["Focal"] and float(other[j]["Focal"]) in (0,1)}
    print("tol ns", tol, "unique", len(pairs), "binary", len(focal),
          "ambiguous S01 rows", len(left)-len(pairs), "unlinked", len(base)-len(left))
    return focal


def unshared(base, other, mod):
    days = {r["REC"][:5] for r in base.values()}
    extra = []
    for i, row in other.items():
        if row["Tag"][:5] in days:
            continue
        marks = tuple(accumulate(gaps(row), initial=oc._ns(row["TsTo"])))
        extra.append(mod["Row"](row["REC"], i, row["Whale"], marks))
    with contextlib.redirect_stdout(io.StringIO()):
        cases = mod["select"](extra, mod["breaks"](extra), False)
    print("additional S19A date codes", dict(Counter(r.record[:5] for r in extra)),
          "candidate cases", dict(Counter(c[0] for c in cases)))


def split(cases, focal):
    sets = defaultdict(list)
    for c in cases:
        pattern = tuple(focal.get(i) for i in c["ids"])
        name = {(0,1,1,0,1): "B-wearer", (1,0,0,1,0): "A-wearer",
                (0,0,0,0,0): "all-other"}.get(pattern, "mixed")
        sets["unresolved" if None in pattern else name].append(c)
    assert sum(map(len, sets.values())) == len(cases)
    return sets


def identities(cases):
    return {x["rec"] for x in cases} - {x["rec"] for x in cases if x["rot"] != x["a"]}


def main(source, retag, original):
    base, other = checked(source, S01), checked(retag, S19)
    groups = [oc.cases(source, trim) for trim in (False, True)]
    mod = verify(original, source, groups)
    for label, cases in zip(["full", "trimmed"], groups):
        summary(cases, label, identities(cases))
    for tol in (100_000, 2_000_000):
        focal = link(base, other, tol)
        for trim, cases in enumerate(groups):
            sets = split(cases, focal)
            print("trim", trim, "class counts", {k:len(v) for k,v in sets.items()})
            for key in ("B-wearer", "A-wearer", "all-other", "mixed", "unresolved"):
                summary(sets[key], key, identities(cases))
    unshared(base, other, mod)


if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
