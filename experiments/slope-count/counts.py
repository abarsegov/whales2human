"""FL218. Reconstruct the S01 triples and sum fixed held-out loss differences."""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from math import fsum, isfinite, log
from pathlib import Path
import subprocess
import sys

import numpy as np

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
LINKS = "e53c56648399f475e24362a5442157bb6596e90f"


@dataclass(frozen=True)
class Series:
    line: int
    rec: str
    role: int
    start: float
    end: float
    n: int
    slope: float | None


def parse(line, row):
    gaps = []
    for j in range(1, 29):
        try:
            x = float(row[f"ICI{j}"])
        except ValueError:
            continue
        if isfinite(x) and x > 0:
            gaps.append(x)
    t = float(row["TsTo"])
    m = len(gaps)
    # Integer contrasts centered at zero. Convert to a unit position span.
    v = [2*i-m+1 for i in range(m)]
    slope = None if m < 3 else (2*(m-1)*fsum(i*log(x) for i, x in zip(v, gaps))
                               / sum(i*i for i in v))
    return Series(line, row["REC"], int(row["Whale"]), t, t+sum(gaps), m+1, slope)


def read():
    path = Path(sys.argv[1])
    assert sha256(path.read_bytes()).hexdigest() == S01
    links = subprocess.check_output(["git", "cat-file", "blob", LINKS])
    assert sha256(links).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    copies = {int(r[k]) for r in csv.DictReader(links.decode("utf-8-sig").splitlines())
              if r["table"] == "dialogues" for k in ("line", "other_line")}
    assert copies
    by_rec = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            c = parse(i, row)
            by_rec[c.rec].append(c)
    assert sum(map(len, by_rec.values())) == 3840
    return by_rec, copies


def all_triples(by_rec):
    for key, records in sorted(by_rec.items()):
        records.sort(key=lambda r: (r.start, r.line))
        for i, t in enumerate(records):
            if t.slope is None:
                continue
            history = records[:i]
            p = next((r for r in reversed(history) if r.role == t.role), None)
            if p is None or p.slope is None or not 0 < t.start-p.end <= 30:
                continue
            choices = [r for r in history if r.role != t.role and r.start > p.start
                       and r.end < t.start and t.start-r.end <= 10]
            if choices:
                o = max(choices, key=lambda r: (r.end, r.line))
                if o.slope is not None:
                    yield p, o, t


def group(trip):
    return trip[-1].rec[:5]


def panels():
    data, copies = read()
    raw = list(all_triples(data))
    freq = Counter(map(group, raw))
    parent = [r for r in raw if freq[group(r)] >= 5]
    assert len(parent) == 1415 and len(set(map(group, parent))) == 13
    assert sum(p.n == t.n for p, o, t in parent) == 1151
    faults = copies | {52, 129, 3514}
    clean = [r for r in parent if not any(s.line in faults for s in r)
             and r[0].rec[:6] not in {"sw106a", "sw133a", "sw133b"}]
    strict = [(p, o, t) for p, o, t in clean if (p.role == 1) != (o.role == 1)
              and t.start-o.end >= .5]
    return {"original": parent, "screen": clean, "strict": strict}


def fits(x, target, groups, audit=True):
    prediction = np.empty(len(target))
    betas = []
    for g in sorted(set(groups)):
        train = groups != g
        a, b = x[train], target[train]
        beta = np.linalg.lstsq(a, b, rcond=None)[0]
        if audit:
            other = np.linalg.solve(a.T@a, a.T@b)
            assert max(abs(other-beta)) < 1e-10
        prediction[~train] = x[~train]@beta
        betas.append(beta)
    return prediction, np.array(betas)


def errors(rows):
    groups = np.array(list(map(group, rows)))
    x = np.array([[1., p.slope, o.slope] for p, o, _ in rows])
    y = np.array([t.slope-p.slope for p, o, t in rows])
    e0, e1 = [(y-fits(x[:, :k], y, groups)[0])**2 for k in (2, 3)]
    return groups, e0, e1


def percent(rows):
    _, e0, e1 = errors(rows)
    return 100*(e0-e1).sum()/e0.sum()


def audit(name, rows):
    groups, e0, e1 = errors(rows)
    delta = e0-e1
    share = lambda selected: 100*delta[selected].sum()/delta.sum()
    changed = np.array([p.n != t.n for p, o, t in rows])
    match = np.array([o.n == t.n for p, o, t in rows])
    total = delta.sum()
    same = [row for row in rows if row[0].n == row[2].n]
    sub = percent(same)
    contribution = 0
    for label, which in [("all", np.ones(len(rows), bool)), ("same", ~changed),
                         ("changed", changed), ("to-O", changed & match),
                         ("other", changed & ~match)]:
        gain = delta[which].sum()
        if label in ("same", "changed"):
            contribution += gain
        present = set(groups[which])
        signs = sum(bool(delta[which & (groups == d)].sum() > 0) for d in present)
        print(name, label, int(sum(which)), len(present), signs,
              f"{e0[which].sum():.7f}", f"{gain:+.7f}",
              f"{100*gain/e0.sum():+.5f}", f"{share(which):+.3f}",
              f"{100*gain/e0[which].sum():+.5f}")
    assert abs(contribution-total) < 1e-11
    full = 100*total/e0.sum()
    if name == "original":
        assert round(full, 4) == 3.3362 and round(sub, 4) == 1.0828
        assert round(e0.mean(), 8) == .20890315 and round(e1.mean(), 8) == .20193370
    print(name, "same refit percent", f"{sub:.6f}")
    delete = []
    for g in sorted(set(groups)):
        keep = groups != g
        delete.append(100*delta[keep & changed].sum()/delta[keep].sum())
    print(name, "omit-group net share range", f"{min(delete):+.3f}", f"{max(delete):+.3f}")


def main():
    print("sample subset N groups positive baseline-SSE saving contribution-pp share-% subset-gain-%")
    for name, rows in panels().items():
        audit(name, rows)
    print("parent gains, MSE, normal equations and partitions verified")


if __name__ == "__main__":
    main()
