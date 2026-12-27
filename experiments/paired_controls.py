"""Paired contrasts from the T-3887 coding, without changing its annotations."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent / "heard-or-not"
HASH = {"frame": "532a96ec869be639c0771c6a20c7f7d962c7d9d77880918ddcaa85b9c5b290c8",
        "codes": "2b511e7cb66ef54c114f7bf1133cc30f93b41ad9f7e41977aa227b14025fae47",
        "added": "b7aa0a8e89685bfd3a6702265dbc4fc12f7643a5474388cdeccb0bcd5c7ee492"}


def table(name):
    data = ROOT / (name + ".csv")
    assert sha256(data.read_bytes()).hexdigest() == HASH[name]
    with data.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def number(s):
    return Decimal(s.replace(",", "").replace("−", "-").strip().rstrip("%"))


def halfvotes(row):
    gap = number(row["real"]) - number(row["control"])
    if row["better"] == "lower":
        gap = -gap
    return 1 + int(gap > 0) - int(gap < 0)


def load(corrected, show=False):
    frame, codes, added = map(table, HASH)
    pages = {r["page"]: r for r in frame}
    assert len(pages) == len(frame) == 288
    assert len({r["owner"] for r in frame}) == 65
    assert len(codes) == 351 and len(added) == 48
    rows = {}
    for batch in (codes, added) if corrected else (codes,):
        keys = [(r["page"], r["type"]) for r in batch]
        assert len(set(keys)) == len(keys)
        for key, r in zip(keys, batch):
            if batch is added:
                rows.pop((key[0], "nothing"), None)
            rows[key] = r
    assert {key[0] for key in rows} == set(pages)
    sides = {"displaced": {}, "unheard": {}}
    blanks = set()
    for (page, kind), row in rows.items():
        if kind == "nothing":
            blanks.add(page)
        if kind in sides and row["sub"] != "all" and row["better"] in ("lower", "higher"):
            sides[kind][page] = dict(row, h=halfvotes(row))
    x, y = sides.values()
    assert blanks.isdisjoint(set(x) | set(y))
    expect = [(136, 110, 2, 60), (46, 59, 1, 36)] if corrected else [(127, 104, 2, 59), (27, 48, 1, 32)]
    if show:
        print("corrected" if corrected else "first", "pages", len(pages), "rows", len(rows),
              "nothing", len(blanks))
    for (kind, data), expected in zip(sides.items(), expect):
        counts = Counter(r["h"] for r in data.values())
        stats = counts[2], counts[0], counts[1], len({pages[p]["owner"] for p in data})
        assert stats == expected
        if show:
            print(kind, "win loss tie owners", *stats)
    common = []
    for p in sorted(x.keys() & y.keys()):
        left, right = x[p], y[p]
        same = (left["better"] == right["better"] and number(left["real"]) == number(right["real"]))
        common.append(dict(page=p, owner=pages[p]["owner"], rec=pages[p]["recordings"],
                           sub=right["sub"], same=same, d=left["h"]-right["h"],
                           x=left["h"], y=right["h"]))
    trans = Counter((r["x"], r["y"]) for r in common)
    hh = tuple(trans[k] for k in ((2, 2), (2, 0), (0, 2), (0, 0)))
    assert hh == ((26, 24, 15, 30) if corrected else (15, 16, 6, 26))
    assert len(common) == sum(hh)
    if show:
        print("paired", len(common), "owners", len(groups(common)))
        print("both displaced_only unheard_only neither", *hh)
        print("win to loss pct", f"{100*hh[1]/sum(hh[:2]):.4f}",
              "loss to win pct", f"{100*hh[2]/sum(hh[2:]):.4f}")
        print("paired difference pp", f"{estimate(common):+.6f}")
    return common, len(blanks)


def groups(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["owner"]].append(r["d"])
    return [(sum(by[k]), len(by[k])) for k in sorted(by)]


def estimate(rows):
    return 50*sum(r["d"] for r in rows)/len(rows)


if __name__ == "__main__" and sys.argv[1] == "transitions":
    for corrected in (False, True):
        load(corrected, show=True)


def flips(differences):
    hist = Counter({0: 1})
    for delta in differences:
        output = Counter()
        for s, n in hist.items():
            output[s+delta] += n
            output[s-delta] += n
        hist = output
    assert sum(hist.values()) == 2**len(differences)
    assert all(n == hist[-key] for key, n in hist.items())
    return hist


def interval(x):
    x = sorted(x)
    assert len(x) == 20000
    return f"[{x[250]:+.6f}, {x[-251]:+.6f}]"


def uncertainty(data):
    ag = groups(data)
    rng = random.Random(3887)
    m = len(ag)
    a, b = [], []
    for _ in range(20000):
        pairs = rng.choices(ag, k=m)
        a.append(50*sum(d for d, _ in pairs)/sum(n for _, n in pairs))
        b.append(50*fsum(d/n for d, n in pairs)/m)
    print("page weight", f"{estimate(data):+.6f}", interval(a))
    print("owner weight", f"{50*fsum(d/n for d, n in ag)/m:+.6f}", interval(b))
    deltas = [d for d, _ in ag]
    print("owner positive zero negative", *(sum(flag for flag in item) for item in
          ([d > 0 for d in deltas], [d == 0 for d in deltas], [d < 0 for d in deltas])))
    observed = sum(deltas)
    hist = flips(deltas)
    print("reversals at least observed", sum(count for x, count in hist.items() if x >= observed),
          "of", sum(hist.values()), "tied", hist[observed])
    print("owner net half-votes", sorted(deltas))


if __name__ == "__main__" and sys.argv[1] == "owners":
    demo = [0, -3, -1, 2, 2, 0, 4, -2]
    assert flips(demo) == Counter(sum(v*s for v, s in zip(demo, sign))
                                  for sign in product((-1, 1), repeat=len(demo)))
    print("brute force fixture passed, draws=20000 seed=3887 central=97.5%")
    for mode in (False, True):
        print("corrected" if mode else "first")
        uncertainty(load(mode)[0])


def subset(name, cases):
    if not cases:
        print(name, "empty")
        return
    print(name, "pages", len(cases), "owners", len(groups(cases)), "D_only U_only",
          sum(r["d"] > 0 for r in cases), sum(r["d"] < 0 for r in cases),
          f"{estimate(cases):+.6f}")


def challenges():
    data, missing = load(True)
    gaps = [estimate([r for r in data if r["owner"] != o]) for o in sorted({r["owner"] for r in data})]
    print(f"omit owner pp {min(gaps):+.6f} to {max(gaps):+.6f}")
    for c in sorted({r["rec"] for r in data}):
        subset("without recording category " + c, [r for r in data if r["rec"] != c])
    for c in sorted({r["sub"] for r in data}):
        subset("unheard " + c, [r for r in data if r["sub"] == c])
    subset("same real value and direction", [r for r in data if r["same"]])
    subset("other pairs", [r for r in data if not r["same"]])
    net2 = sum(r["d"] for r in data)
    assert net2 > 0 and net2 % 2 == 0
    net = net2 // 2
    n = len(data)
    print("missing pairs considered", missing)
    print("if all added pp", *(f"{100*(net+s*missing)/(n+missing):+.6f}" for s in (-1, 1)))
    print("added reverse-only to tie or reverse", net, net+1)
    print("existing positive pairs flipped to reach <=0 or <0", (net+1)//2, net//2+1)
    print("if all unpaired differences set to zero pp", f"{100*net/len(table('frame')):+.6f}")


if __name__ == "__main__" and sys.argv[1] == "challenges":
    challenges()
