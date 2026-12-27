"""CD241-01 | Python 3.10+. Both original sources stay outside the repository."""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
import gzip
from hashlib import sha256
from itertools import pairwise
from math import isfinite
from pathlib import Path
from statistics import median
import struct
import sys

BASE = 527381899
N = 53567
OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
FRAME = "ec8ca1a8694499f1774fea1157c35da7d5da3fee1d73f2852486fbf3e4b2ce6f"
CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
KEPT = "9db5d9456a31c00e1b3f6cea5fc39fbfc7a797ae90ee5af9f9b15c0913dee6c4"
A, B = TAGS = ("sw19_241a", "sw19_241b")


def require(ok, name):
    if not ok:
        raise ValueError(name)


def frame(path):
    # S2648R layout as in experiments/click-imprint/intervals.py.
    h = sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    with gzip.open(path, "rb") as f:
        if h.hexdigest() == OSF:
            f.seek(BASE)
        raw = f.read(534988661 - BASE + 1024)
    require(sha256(raw).hexdigest() == FRAME, "OSF table checksum")
    return raw


def strings(data, offset, n):
    require(struct.unpack_from(">I", data, offset + 4)[0] == n, "character vector")
    p = offset + 8
    for _ in range(n):
        flag, length = struct.unpack_from(">Ii", data, p)
        require(flag % 256 == 9 and -1 <= length < 65536, "XDR string")
        p += 8
        end = p + max(length, 0)
        yield data[p:end].decode("ascii")
        p = end


def read_tags(raw):
    def vector(address, kind):
        p = address - BASE
        require(struct.unpack_from(">I", raw, p + 4)[0] == N, "XDR vector size")
        return struct.unpack_from(f">{N}{kind}", raw, p + 8)
    require(list(strings(raw, 534988661 - BASE, 17))[:5] ==
            ["ind", "sfromtot", "GMTtime", "duration", "label"], "layout")
    loc = raw.index(struct.pack(">II", 16, 44), 16 + 4 * N, 527596981 - BASE)
    tags = list(strings(raw, loc, 44))
    require(tuple(tags[28:30]) == TAGS, "deployment order")
    ids = vector(527381907, "i")
    t, stamp, dur = (vector(addr, "d") for addr in (527596981, 528025525, 528454145))
    labels = strings(raw, 528882689 - BASE, N)
    events = {tag: [] for tag in TAGS}
    for i, label in enumerate(labels):
        if ids[i] in (29, 30):
            events[tags[ids[i] - 1]].append((t[i], stamp[i], dur[i], label))
    for tag, origin in zip(TAGS, (1567067566.040627, 1567071796.0406263)):
        offsets = [s - t for t, s, _, _ in events[tag]]
        q = median(offsets)
        require(abs(q - origin) < 1 and max(abs(x - q) for x in offsets) < 1, "clock")
        events[tag].sort()
    return events


def times(path):
    # A local time-only cache can replace the full S429C input if its digest agrees.
    with path.open("rb") as f:
        small = f.read(2) == b"\x1f\x8b"
    if small:
        with gzip.open(path, "rb") as f:
            data = f.read()
    else:
        h = sha256()
        keep = []
        with path.open("rb") as f:
            h.update(f.readline())
            for row in f:
                h.update(row)
                if b"241" in row:
                    _, t, tag, _ = row.replace(b'"', b'').split()
                    if tag in (b"sw19_241a", b"sw19_241b"):
                        keep.append(tag + b" " + t + b"\n")
        require(h.hexdigest() == CLALL, "S429C checksum")
        data = b"".join(keep)
    require(sha256(data).hexdigest() == KEPT, "S429C subset")
    tags = {tag: set() for tag in TAGS}
    for row in data.decode("ascii").splitlines():
        tag, tick = row.split()
        tags[tag].add(D(tick))
    return {k: sorted(v) for k, v in tags.items()}


def matching(a, b, clock):
    links = [(i, j) for i, x in enumerate(a) for j, y in enumerate(b)
             if abs(x[clock] - y[clock] - (4230 if clock == 0 else 0)) <= 1.5]
    ca, cb = (Counter(p[k] for p in links) for k in (0, 1))
    unique = {(i, j) for i, j in links if ca[i] == cb[j] == 1}
    print(("relative", "GMT")[clock], "A B any_B absent_B ambiguous_B mutual",
          len(a), len(b), len(cb), len(b) - len(cb), len(cb) - len(unique), len(unique))
    return unique, len(cb)


def cut(ts, t, d, pad):
    if not isfinite(d) or d < 0:
        return []
    x = D(str(t))
    return ts[bisect_left(ts, x - pad):bisect_right(ts, x + D(str(d)) + pad)]


def patterns(ts):
    gaps = [b - a for a, b in pairwise(ts)]
    return [g for g in zip(gaps, gaps[1:], gaps[2:])
            if min(g) >= D(".015") and max(g) <= 1]


def matches(a, b):
    return any(max(abs(x - y) for x, y in zip(g, h)) <= D(".002")
               for g in a for h in b)


def rotations(n):
    return [[(i, (i + k) % n) for i in range(n)] for k in range(n)]


def duration_ranks(pairs):
    return [median(abs(pairs[i][0] - pairs[j][1]) for i, j in ix)
            for ix in rotations(len(pairs))]


def describe(pairs):
    durations = [(x[2], y[2]) for x, y in pairs if all(isfinite(r[2]) and r[2] > 0 for r in (x, y))]
    near = sum(abs(x[1] + x[2] - y[1] - y[2]) <= 1.5 for x, y in pairs
               if all(isfinite(r[2]) and r[2] > 0 for r in (x, y)))
    print("positive duration pairs", len(durations), "ends within 1.5s", near)
    if len(durations) < 3:
        print("Insufficient positive durations for deletion comparisons")
        return None
    scores = duration_ranks(durations)
    print("median duration difference (s), actual then shifted", *(f"{x:.5f}" for x in scores))
    # Worst rank includes ties ahead of the observed value.
    rank = lambda s: sum(x <= s[0] for x in s)
    ranks = [rank(duration_ranks(durations[:j] + durations[j + 1:])) for j in range(len(durations))]
    print("ties with actual", scores[1:].count(scores[0]), "rank", rank(scores),
          "of", len(scores), "worst delete-one rank", max(ranks), "of", len(scores) - 1)
    return scores[0]


def count_pairs(pairs, by_tag, pad):
    windows = [[cut(by_tag[tag], pair[j][0], pair[j][2], pad)
                for j, tag in enumerate(TAGS)] for pair in pairs]
    both = sum(min(map(len, w)) >= 4 for w in windows)
    print("pad", pad, "both>=4", both)
    for j, tag in enumerate(TAGS):
        print(tag, "0 1 2-3 >=4", *(sum(lo <= len(x[j]) < hi for x in windows)
              for lo, hi in ((0, 1), (1, 2), (2, 4), (4, float("inf")))))
    if not windows:
        return 0
    forms = [(patterns(a), patterns(b)) for a, b in windows]
    values = [sum(matches(forms[i][0], forms[j][1]) for i, j in ix)
              for ix in rotations(len(windows))]
    print("hits, paired then rotations", *values)
    print("paired %d/%d shifted %d/%d" % (values[0], len(windows), sum(values[1:]),
                                           len(windows) * (len(windows) - 1)))
    print("pulse gate", "pass" if both >= 5 and values[0] > max(values[1:]) else "fail")
    return values[0]


def main(events_path, time_path):
    import coda_pair_check
    block = frame(events_path)
    events, ts = read_tags(block), times(time_path)
    a, b = ([x for x in events[tag] if x[3] == "CODA"] for tag in TAGS)
    primary, n = matching(a, b, 1)
    relative, _ = matching(a, b, 0)
    pairs = [(a[i], b[j]) for i, j in sorted(primary & relative)]
    print("register", "reproduced" if (len(b), n) == (17, 16) else "different",
          "unique on both", len(pairs), "mutual sets differ by", len(primary ^ relative))
    counts = [count_pairs(pairs, ts, D(x)) for x in ("0", ".10", ".50")]
    dur = describe(pairs)
    for tag in TAGS:
        rc = [len(cut(ts[tag], t, 4, D(0))) for t, _, d, label in events[tag]
              if label == "RC" and isfinite(d) and d >= 4]
        print(tag, "RC first 4s >=4", sum(x >= 4 for x in rc), "of", len(rc))
    check = coda_pair_check.check(block, ts)
    require(check == dict(B=len(b), any=n, pairs=len(pairs), dur=dur, hits=counts), "recount")
    print("Separate XDR and interval comparison agree on paired counts, duration median and hits.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
