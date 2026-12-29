"""Reconstruct only starts, credits and hard breaks, from pinned inputs."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path

T = 10_000_000  # ten seconds in integer microseconds
MARCH = "sw061b"
HASH = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
    "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21",
)


def read(p, i):
    data = Path(p).read_bytes()
    if i >= 2:
        data = data.replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == HASH[i]
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def micros(s):
    x = Decimal(str(s)) * 1_000_000
    assert int(x) == x
    return int(x)


def gaps(r, n):
    return [float(r[f"ICI{i}"] or 0) for i in range(1, n + 1)]


def extras(r, sizes, voices):
    raw = gaps(r, 40)
    end = max(i for i, v in enumerate(raw, 1)
              if v > 0 and sum(raw[:i]) < float(r["Duration"]) + .0001)
    retained = [x for x in raw[:end] if x >= .001]
    assert len(retained) + 1 == sum(sizes)
    for k, size in zip(accumulate(sizes), sizes[1:]):
        t = round(float(r["TsTo"]) + sum(retained[:k]), 6)
        three = (retained[k:k + size - 1] + [0.] * 3)[:3]
        def key(other):
            s, observed = other
            dt = abs(s - t)
            return dt > 1., sum(abs(a-b) > .002 for a,b in zip(three,observed)), dt
        chosen = min(voices[r["Tag"],r["Whale"]], key=key)[0]
        yield micros(t), micros(chosen)


def split(rows, tag):
    counts = Counter(t for t, _, _ in rows)
    chunks, cur, last = [], [], None
    for t, credit, rec in sorted(rows):
        good = (counts[t] == 1 and credit in ("0", "1", "0.0", "1.0")
                and not (tag == "sw106a" and t >= 30625_000000))
        if cur and (not good or rec != last):
            chunks.append(tuple(cur))
            cur = []
        if good:
            cur.append((t, int(float(credit))))
        last = rec
    if cur:
        chunks.append(tuple(cur))
    return chunks


def windows(chunks):
    return [(t, u) for tag, block in chunks if tag == MARCH
            for (t, _), (u, _) in pairwise(block) if T < u-t <= 2*T]


def signature(chunks):
    return [(tag, tuple(a for t, a in block),
             tuple((u-t > T) + (u-t > 2*T) for (t,_),(u,_) in pairwise(block)))
            for tag, block in chunks]


def panels(paths):
    assert len(paths) == 4
    base, s01, edits, dates = [read(p, i) for i,p in enumerate(paths)]
    voices = defaultdict(list)
    for r in s01:
        voices[r["REC"][:6], r["Whale"]].append((float(r["TsTo"]), gaps(r, 3)))
    parts = {int(r["line"]): list(map(int, r["clicks"].split())) for r in edits
             if len(r["clicks"].split()) > 1}
    tags = {r["Tag"] for r in base}
    use = []
    for r in dates:
        a = [v[5:] for v in r["views"].split() if v.startswith("S19A:")]
        if a:
            tag, = [x for x in tags if x.endswith(a[0])]
            use.append(tag)
    assert len(set(use)) == len(use) == 14
    original, later = defaultdict(list), defaultdict(list)
    for line, r in enumerate(base, 2):
        tag = r["Tag"]
        if tag not in use:
            continue
        end = r["Focal"], r["REC"]
        original[tag].append((micros(r["TsTo"]), *end))
        if line in parts:
            for tt in extras(r, parts[line], voices):
                later[tag].append((tt, *end))
    assert sum(map(len, later.values())) == 22
    all_panels = []
    for j in range(3):
        roster, count = [], []
        for tag in use:
            extra = [(times[j-1], a, b) for times, a, b in later[tag]] if j else []
            chunks = split(original[tag] + extra, tag)
            count.append(sum(map(len, chunks)))
            roster.extend((tag, chunk) for chunk in chunks)
        want = ([46,1,95,1266,182,427,329,119,44,47,134,45,52,42] if not j else
                [48,1,95,1278,185,432,329,119,44,47,134,45,52,42])
        sig = signature(roster)
        n = len(roster) + sum(g > 0 for _,_,s in sig for g in s)
        joins = sum(g == 1 for _,_,s in sig for g in s)
        print(("raw","gap","lookup")[j], "starts", sum(count), "blocks", n,
              "joins", joins, "March", len(windows(roster)), "by date", *count)
        assert count == want and (n, joins, len(windows(roster))) == (216,54,32)
        all_panels.append(roster)
    a,b,c = all_panels
    assert signature(b) == signature(c)
    assert windows(a) == windows(b) == windows(c)
    print("Two repaired signatures agree. All 32 endpoint pairs agree across lists.")
    return all_panels


if __name__ == "__main__":
    import sys
    panels(sys.argv[1:])
