"""Audit the PR 4250 summaries and stress-test echo flags under missing labels."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecm_verify

SHIFTS = ("moved_30", "moved_45", "moved_m30", "moved_m45")
DIGEST = {
    "bahamas": "8026c84a2c185971c29cf0ecbf013d73124945ef6adcb9d81d19d246253291b8",
    "collections": "a975a28dbab61ff7bd7a4e5247afba95463b8db837a707d1d2a8df735b762325",
}


class Peak(NamedTuple):
    receiver: str
    position: int
    prev_direct: bool
    label: str
    flag: bool
    shifted: tuple


def table(folder, name):
    raw = (folder / (name + ".csv")).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != DIGEST[name]:
        raise ValueError("different input: " + name)
    return list(DictReader(StringIO(raw.decode("utf8"))))


def positions(cell):
    indices = [int(x) for x in cell.split()]
    assert len(set(indices)) == len(indices) and set(indices) <= {2, 3, 4}
    return set(indices)


def expand(rows):
    # Each row is a four-peak group at a receiver. Never collapse equal-looking rows.
    for r in rows:
        labels = [r["origin_" + str(i)] for i in range(1, 5)]
        assert set(labels) <= {"direct", "echo", "unknown"}
        candidates = positions(r["candidate_clicks"])
        real = positions(r["flagged"])
        controls = [positions(r[s]) for s in SHIFTS]
        assert real.union(*controls) <= candidates
        for i in sorted(candidates):
            yield Peak(r["hydrophone"], i, labels[i-2] == "direct",
                       labels[i-1], i in real, tuple(i in a for a in controls))


def tally(peaks):
    c = Counter(p.label for p in peaks)
    return c["echo"], c["direct"], c["unknown"]


def recount(folder, rows, peaks):
    print("groups", len(rows), "receivers", len(set(p.receiver for p in peaks)))
    print("arm n echo direct unknown")
    real = [p for p in peaks if p.flag]
    pooled = [p for p in peaks for bit in p.shifted if bit]
    shift_union = [p for p in peaks if any(p.shifted)]
    for key, group in [("candidates", peaks), ("real", real),
                       ("shift_pool", pooled), ("shift_union", shift_union)]:
        print(key, len(group), *tally(group))
    for j, name in enumerate(SHIFTS):
        z = [p for p in peaks if p.shifted[j]]
        print(name, len(z), *tally(z))
    assert len(rows) == 2502 and tally(real) == (71, 16, 118)
    assert tally(pooled) == (8, 53, 64) and tally(peaks)[0] == 283
    e, d, u = tally(real)
    n = len(real)
    print("precision limits", F(e, n), F(e+u, n))
    print("unknown echoes needed for >50%, >=80%", n//2+1-e, (4*n+4)//5-e, "of", u)
    data = table(folder, "collections")
    assert len({r["collection"] for r in data}) == len(data) == 24
    print("collections calls flagged shifted_mean")
    print(len(data), sum(int(r["calls"]) for r in data), sum(int(r["flagged"]) for r in data),
          float(sum(F(r["by_chance"]) for r in data)))


def arm(peaks, j=None):
    return [(p.label, p.flag, any(p.shifted) if j is None else p.shifted[j])
            for p in peaks if p.flag or (any(p.shifted) if j is None else p.shifted[j])]


def summary(rows, idx):
    c = Counter(row[0] for row in rows if row[idx])
    return sum(c.values()), c["echo"], c["direct"], c["unknown"]


def limits(rows):
    a, b = summary(rows, 1), summary(rows, 2)
    if not a[0] or not b[0]:
        return None
    base = F(a[1], a[0]) - F(b[1], b[0])
    weights = sorted(F(int(real), a[0]) - F(int(shift), b[0])
                     for label, real, shift in rows if label == "unknown")
    low = base + sum(w for w in weights if w < 0)
    high = base + sum(w for w in weights if w > 0)
    assert (low, high) == ecm_verify.bounds(rows)
    delta, tip = base, 0 if base <= 0 else None
    for n, w in enumerate(weights, 1):
        delta += w
        if delta <= 0 and tip is None:
            tip = n
    assert (low <= 0) == (tip is not None)
    return low, high, tip


def pp(x):
    return f"{100*float(x):+.3f}"


def show(name, rows):
    a, b = summary(rows, 1), summary(rows, 2)
    overlap = sum(r and c for _, r, c in rows)
    endpoints = limits(rows)
    known = (pp(F(a[1], a[1]+a[2]) - F(b[1], b[1]+b[2]))
             if a[1]+a[2] and b[1]+b[2] else "NA")
    vals = [pp(endpoints[0]), pp(endpoints[1]), endpoints[2]] if endpoints else ["NA"]*3
    print(name, *a, *b, overlap, known, *vals)
    return endpoints


def header():
    print("panel real(n E D U) moved(n E D U) both known_pp low_pp high_pp tip")


def next_peak(peaks):
    rows = arm(peaks)
    print("direct-preceded n E D U", len(peaks), *tally(peaks))
    header()
    show("next", rows)
    for idx, tag in enumerate(("real", "moved"), 1):
        n, e, d, u = summary(rows, idx)
        print(tag, "known precision", e, "of", e+d, "assigned recall", e, "of", tally(peaks)[0])
    print("shared E D U", *tally(p for p in peaks if p.flag and any(p.shifted)))


def standardize(peaks):
    strata = defaultdict(list)
    for p in peaks:
        strata[p.receiver, p.position].append(p)
    reals = controls = common = 0
    weighted_low = weighted_high = F(0)
    for group in strata.values():
        rows = arm(group)
        result = limits(rows)
        if result is None:
            continue
        mass = summary(rows, 1)[0]
        reals += mass
        controls += summary(rows, 2)[0]
        common += 1
        weighted_low += mass*result[0]
        weighted_high += mass*result[1]
    print("common receiver x position strata", common, "of", len(strata),
          "real", reals, "moved", controls)
    if reals:
        print("standardized bounds pp", pp(weighted_low/reals), pp(weighted_high/reals))


def stress(peaks):
    selected = [p for p in peaks if p.prev_direct]
    header()
    answers = [limits(arm(selected))]
    for h in sorted({p.receiver for p in peaks}):
        answers.append(show("omit_" + h, arm([p for p in selected if p.receiver != h])))
    for j, key in enumerate(SHIFTS):
        show(key, arm(selected, j))
    show("all_positions", arm(peaks))
    standardize(selected)
    print("unflagged E D U", *tally(p for p in selected if not p.flag))
    if any(a is None for a in answers):
        print("missing arm: gate inconclusive")
    else:
        worst = min(a[0] for a in answers)
        print("worst minimum pp", pp(worst), "robust", worst > 0, "practical", worst > F(1,10))


def main():
    mode, folder = sys.argv[1:]
    rows = table(Path(folder), "bahamas")
    peaks = list(expand(rows))
    if mode == "recount":
        recount(Path(folder), rows, peaks)
    elif mode == "next":
        next_peak([p for p in peaks if p.prev_direct])
    elif mode == "stress":
        stress(peaks)
    else:
        raise ValueError("use recount, next or stress")


if __name__ == "__main__":
    main()
