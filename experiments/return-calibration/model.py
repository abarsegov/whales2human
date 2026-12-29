"""CAL29. Recompute held-out Brier scores from the grouped table."""
import csv
import hashlib
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

DIGEST = "1afbcf64ec7d98001374321bae7449e256b5d9076b7baec424144b0297c2163b"
CELLS = ("00", "01", "10", "11")
STEP = F(1, 10)


class Group(NamedTuple):
    date: str
    cell: str
    y: int
    tempo: int
    progress: int
    cut: int
    n: int


def data(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Wrong counts.csv or line endings")
    split = {"train": [], "test": []}
    for r in csv.DictReader(raw.decode("utf8").splitlines()):
        split[r["sample"]].append(Group(
            r["tag"], r["young"] + r["sparse"],
            *(int(r[k]) for k in ("early", "tempo", "progress", "after_cut", "n"))))
    train, test = split.values()
    assert {r.date for r in train}.isdisjoint(r.date for r in test)
    assert not any(r.cut for r in test)
    return train, test


def fits(train):
    for name, rows in (("original", train), ("cut", [r for r in train if not r.cut]),
                       ("omit", [r for r in train if r.date != "106a"])):
        p = {}
        for c in CELLS:
            counts = Counter()
            for r in rows:
                if r.cell == c:
                    counts[r.y] += r.n
            p[c] = F(1 + counts[1], 2 + counts.total())
        yield name, rows, p


def samples(test):
    return {"opposite": [r for r in test if r.tempo != r.progress], "all": test}


def weighted(rows, equal_case=False):
    sizes = Counter()
    for r in rows:
        sizes[r.date] += r.n
    pairs = [(r, F(r.n, sizes.total() if equal_case else sizes[r.date] * len(sizes)))
             for r in rows]
    assert sum(w for _, w in pairs) == 1
    return pairs


def clip(p):
    return max(F(0), p - STEP), min(F(1), p + STEP)


def compare(pairs, rule):
    """Direct score difference, progress minus tempo."""
    return sum(w * ((rule[r.cell][r.progress] - r.y)**2
                    - (rule[r.cell][r.tempo] - r.y)**2) for r, w in pairs)


def replay(path):
    train, test = data(path)
    expected = {
        "original": (103, 34, "12/17 3/7 7/24 2/15", "0.10973 0.16153 0.07792", "0.11884 0.14674 0.10866"),
        "cut": (100, 34, "12/17 3/7 21/71 2/13", "0.11208 0.16497 0.07920", "0.12085 0.14930 0.11054"),
        "omit": (95, 33, "12/17 3/7 5/17 2/11", "0.11364 0.16742 0.07986", "0.12161 0.15046 0.11148"),
    }
    print("fit n early | p00 p01 p10 p11")
    print(" test n dates | history tempo progress | difference tempo-wins ties")
    for name, rows, p in fits(train):
        fit = sum(r.n for r in rows), sum(r.n * r.y for r in rows), " ".join(map(str, p.values()))
        assert fit == expected[name][:3]
        print(name, *fit)
        for i, (label, subset) in enumerate(samples(test).items(), 3):
            n, days = sum(r.n for r in subset), len({r.date for r in subset})
            assert (n, days) == ((33, 6) if i == 3 else (82, 8))
            pairs = weighted(subset)
            rule = {c: clip(v) for c, v in p.items()}
            scores = [sum(w * (p[r.cell] - r.y)**2 for r, w in pairs)]
            for cue in ("tempo", "progress"):
                scores.append(sum(w * (rule[r.cell][getattr(r, cue)] - r.y)**2
                                  for r, w in pairs))
            assert " ".join(f"{float(x):.5f}" for x in scores) == expected[name][i]
            diff = compare(pairs, rule)
            assert diff == scores[2] - scores[1]
            wins = sum(r.n for r in subset if compare([(r, 1)], rule) > 0)
            ties = sum(r.n for r in subset if compare([(r, 1)], rule) == 0)
            assert (wins, ties) == (7, n - 33)
            print(" ", label, n, days, *(f"{float(x):.7f}" for x in scores),
                  f"{float(diff):+.7f}", wins, ties)


if __name__ == "__main__":
    replay(sys.argv[1])
