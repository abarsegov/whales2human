"""FL261. One-bit failure localization. Print only aggregate diagnostics."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placement as a

t = a.t
o = a.o


def matches(u, v):
    return all(4*y <= 5*x and 4*x <= 5*y for x, y in zip(u[:2], v[:2]))


def score(rows, m, bit, clock):
    d = np.array([r["date"] for r in rows])
    g = np.array([r[clock]["x"][:21] for r in rows])
    y = np.array([r[clock]["y"] for r in rows])
    out = np.full((len(d), 2), np.nan)
    for date in sorted(set(d)):
        train = d != date
        test = ~train
        w = o.weights(d[train])
        marginal = t.typicality(m, train, d, d)
        for j, x in enumerate((g, np.hstack((g, marginal)))):
            def loss(z):
                forecast = o.parameters(z[train], y[train], w)(z[test])
                return (forecast-y[test])**2
            out[test, j] = loss(x)-loss(np.column_stack((x, bit)))
    assert np.isfinite(out).all()
    return o.weights(d)[:, None]*out


def fmt(v):
    return " ".join("%.9f" % x for x in v)


def compare(p, raw, moved, base, edited, clock):
    def keys(rows):
        return [(r["anchor"], r["prior"], r["target"], r[clock]["y"],
                 r[clock]["issue"]) for r in rows]
    print(clock, "retained", len(base), len(edited), keys(base) == keys(edited))
    if keys(base) != keys(edited):
        return
    matrices = []
    for tab, rows in zip((raw, moved), (base, edited)):
        for r in rows:
            r["bits"] = {"R":r[clock]["x"][21]}
        matrices.append(t.match_matrix(tab, rows))
    bits = [m.diagonal() for m in matrices]
    diff = np.flatnonzero(bits[0] != bits[1])
    answers = {}
    print(clock, "changed bits", len(diff), "input bit G-GR T-TR")
    for other, local in product((0, 1), repeat=2):
        rows = [base, edited][other]
        data = score(rows, matrices[other], bits[local], clock)
        answers[other, local] = data
        total = data.sum(axis=0)
        print(clock, other, local, fmt(total))
        if other == local:
            assert abs(total[1]-t.fit(p, rows, matrices[other], clock)) < 1e-11
    if clock == "V":
        assert len(diff) == 1
        assert round(answers[1, 1].sum(axis=0)[1], 9) == -.008984636
        i = diff[0]
        change = answers[0, 1]-answers[0, 0]
        same = np.array([r["date"] == base[i]["date"] for r in base])
        peers = same & (np.arange(len(base)) != i)
        assert np.all(change[peers] == 0)
        for name, group in [("query", [i]), ("same-date peers", peers),
                            ("other dates", ~same)]:
            print("bit-only delta", name, fmt(change[group].sum(axis=0)))


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def source(source_csv, root, selected):
    original = root/"S01"/"sperm-whale-dialogues.csv"
    assert sha256(original.read_bytes()).hexdigest() == (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    buf = read(source_csv)
    def index(rows):
        out = defaultdict(list)
        for r in rows.values():
            out[r.get("Tag") or r["REC"][:6], Q(r["TsTo"])].append(r)
        return out
    left, right = index(buf), index(read(original))
    metadata = json.loads((root/"hf7.json").read_bytes())
    assert metadata["sha"] == "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
    files = {r["rfilename"]:r["lfs"]["sha256"] for r in metadata["siblings"]
             if r["rfilename"].endswith(".wav")}
    assert set(files) == {str(i)+".wav" for i in range(1, 1502)}
    lengths = []
    for name, digest in files.items():
        file = root/"S07"/name
        assert sha256(file.read_bytes()).hexdigest() == digest
        with wave.open(str(file)) as f:
            lengths.append((f.getframerate(), f.getnframes()))
    print("verified S07 hashes", len(lengths))
    for label, record in zip(("current", "reference"), selected):
        r = buf[record.line]
        key = (r["Tag"], Q(r["TsTo"]))
        assert key[1] == record.onset and left[key]
        print(label, "same tag+onset S19A S01", len(left[key]), len(right[key]))
        if len(left[key]) == len(right[key]) == 1:
            s = right[key][0]
            gaps = tuple(Q(s[k]) for k in ("ICI1", "ICI2"))
            print(label, "same first gaps and role", gaps == record.gaps[:2],
                  Q(s["Whale"]) == Q(r["Whale"]))
        span = Q(r["Duration"])+1
        err = [(abs(span*hz-n), hz) for hz, n in lengths]
        print(label, "duration within 2 samples / 2 ms", sum(delta <= 2 for delta, hz in err),
              sum(500*delta <= hz for delta, hz in err))


def main(reader, source_csv, root):
    assert __debug__
    p, panels = o.load(reader, source_csv)
    table, _ = p.catalogue(source_csv)
    switches = [(u, v) for u, v in a.inputs(table, panels["V"])
                if matches(u.gaps, v.gaps) != matches(a.perturb(u, 2).gaps, v.gaps)]
    assert len(switches) == 1
    u, v = switches[0]
    assert matches(u.gaps, v.gaps)
    limits = (5*v.gaps[0]/4-u.gaps[0], u.gaps[1]-4*v.gaps[1]/5)
    bound = min(limits)
    assert Q(1, 1000) <= bound < Q(2, 1000)
    assert matches(a.perturb(u, 1000*bound).gaps, v.gaps)
    assert not matches(a.perturb(u, 1000*bound+Q(1, 1000000)).gaps, v.gaps)
    print("positive shift, inclusive limit ms", bound*1000, "binding gap", limits.index(bound)+1)
    print("common as anchor / in history", sum(r["anchor"] == u.line for r in panels["F"]),
          sum(u.line in r["prior"] for r in panels["F"]))
    moved = {k:[a.perturb(r, 2) if r.line == u.line else r for r in group]
             for k, group in table.items()}
    rows, _ = p.enumerate_cases(moved)
    for c in "VF":
        compare(p, table, moved, panels[c], [r for r in rows if p.scored(r, c)], c)
    source(source_csv, root, switches[0])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
