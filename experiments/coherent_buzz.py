"""COH. Exact overlap support on T-3839's selected windows. No new forecasting."""
from collections import Counter, defaultdict
from hashlib import sha1
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
PARENT = ROOT / "paired-buzz-clustering"
raw_source = (PARENT / "score.py").read_bytes()
assert sha1(b"blob %d\0" % len(raw_source)+raw_source).hexdigest() == "d105abef201581e25e7387db3211b62265da0e3d"
sys.path[:0] = [str(ROOT), str(PARENT)]
import score
from coh_verify import verify

WORDS = set(product((0, 1), repeat=6))
LISTS = (("repaired", {}, (815,719,101)), ("original", {"original": True}, (779,684,94)),
         ("omit", {"omit": True}, (715,623,80)))


def cue(word):
    return sum(i*j for i, j in zip(word, word[1:]))


def summary(word):
    ages = [i for i, value in enumerate(reversed(word)) if value]
    return len(ages), min(ages, default=6), sum(ages)


def inputs(path, options, expected):
    raw = score.load(path, ROOT/"buzz-key"/"reference.csv", **options)
    cases, _ = score.select(raw)
    tags = {a for pair in score.PAIRS for a in pair}
    timeline, position, seen = {}, {}, defaultdict(set)
    for tag in tags:
        track = score.tag_rows(raw, tag)
        timeline[tag] = track["BUZZ_pres"]
        position[tag] = {r: i for i, r in enumerate(track["row"])}
        assert len(position[tag]) == len(timeline[tag])
    events, receiving = defaultdict(list), defaultdict(list)
    for r in cases:
        a, b = r["a"], r["b"]
        first = position[a][r["arow"]]-5
        own = position[b][r["brow"]]-6
        assert first >= 0 and own >= 0
        word = tuple(map(int, timeline[a][first:first+6]))
        back = tuple(map(int, timeline[b][own:own+6]))
        k, age, lag = summary(word)
        assert k == r["k"] and age == r["age"] and cue(word) == r["cue"]
        assert abs(lag/k-r["x"][-5]) < 1.e-12 and word[-1] == r["x"][-7]
        assert (sum(back), back[-1]) == tuple(r["own"][6:8])
        key = (a, b, k, age, lag)
        for group in (key, key[:-1]):
            seen[group].add(cue(word))
        events[a].append((first, key, cue(word), word))
        receiving[b].append((own, back))
    flat = [key for es in events.values() for _, key, _, _ in es]
    counts = len(flat), sum(len(seen[x[:-1]])>1 for x in flat), sum(len(seen[x])>1 for x in flat)
    assert counts == expected, counts
    assert all(len({e[1][:2] for e in es}) == 1 for es in events.values())
    movable = {k for k in flat if len(seen[k]) > 1}
    return events, receiving, movable, counts


def domains(events, receiving):
    d, actual = defaultdict(lambda: WORDS.copy()), {}
    for start, key, _, w in events:
        d[start].intersection_update({x for x in WORDS if summary(x) == key[2:]})
        actual[start] = w
    for start, w in receiving:
        d[start].intersection_update({x for x in WORDS if (sum(x),x[-1]) == (sum(w),w[-1])})
        assert actual.setdefault(start, w) == w
    assert all(actual[i] in pool for i, pool in d.items())
    return dict(d), actual


def forward(d):
    kept = {}
    for i in sorted(d):
        if not kept or i-last >= 6:
            kept[i] = set(d[i])
        else:
            tails = {w[i-last:] for w in kept[last]}
            kept[i] = {w for w in d[i] if w[:6-(i-last)] in tails}
        last = i
    return kept


def reachable(d):
    f = forward(d)
    reverse = forward({-i:{w[::-1] for w in pool} for i, pool in d.items()})
    result = {i:{w for w in f[i] if w[::-1] in reverse[-i]} for i in d}
    assert result == verify(d)
    return result


def reduce_tag(es, own):
    d, true = domains(es, own)
    joint = reachable(d)
    assert all(w in joint[i] for i, w in true.items())
    return joint


def overlap(events, receiving, movable):
    for reverse in (False, True):
        changed, local = 0, 0
        for tag, es in sorted(events.items()):
            joint = reduce_tag(es, receiving[tag] if reverse else [])
            for i, key, x, _ in es:
                can = any(cue(w) != x for w in joint[i])
                changed += can
                local += can and key in movable
        print("sender+receiver" if reverse else "sender", "any changed", changed,
              "among lag-matched movable", local)

def traded(joint, es):
    # Same last word and remaining histogram imply identical possible futures.
    # Each bit in the mask records a row changed by at least one reachable path.
    wanted = Counter((g, a) for _, g, a, _ in es)
    index = {k: j for j, k in enumerate(wanted)}
    starts = defaultdict(list)
    for j, (i, g, a, _) in enumerate(es):
        starts[i].append((j, g, a))
    prev = {((), tuple(wanted.values())): 0}
    last = -6
    for i, pool in sorted(joint.items()):
        step = i-last
        new = {}
        for (w, capacity), possible in prev.items():
            for u in pool:
                if step < 6 and w[step:] != u[:6-step]:
                    continue
                x = cue(u)
                cap, mask = list(capacity), possible
                for j, g, a in starts[i]:
                    loc = index.get((g, x))
                    if loc is None or cap[loc] <= 0:
                        break
                    cap[loc] -= 1
                    if x != a:
                        mask |= 1 << j
                else:
                    key = (u, tuple(cap))
                    new[key] = new.get(key, 0) | mask
                    if len(new) > 50000:
                        raise OverflowError("Stop at frontier cap")
        assert new
        prev, last = new, i
    changed = 0
    for (_, cap), mask in prev.items():
        assert not any(cap)
        changed |= mask
    return changed


def check_small():
    a, b = next((a, b) for a in sorted(WORDS) for b in sorted(WORDS)
                if summary(a) == summary(b) and cue(a) != cue(b))
    g = ("A", "B", *summary(a))
    examples = []
    for distance in range(1, 8):
        stream = a + (0,)*max(distance-6,0) + b[max(0,6-distance):]
        events = [(i, ("A", "B", *summary(w)), cue(w), w)
                  for i in (0, distance) for w in [stream[i:i+6]]]
        examples.append((distance, events, []))
    examples.append((6, [(0,g,cue(a),a),(6,g,cue(b),b)], [(1, a[1:]+b[:1])]))
    masks = []
    for offset, es, own in examples:
        d, _ = domains(es, own)
        answer = 0
        actual = Counter((g, x) for i, g, x, w in es)
        for seq in product((0, 1), repeat=6+offset):
            if any(seq[i:i+6] not in p for i, p in d.items()):
                continue
            if Counter((g, cue(seq[i:i+6])) for i, g, _, _ in es) == actual:
                for j, (i, _, x, _) in enumerate(es):
                    if x != cue(seq[i:i+6]):
                        answer |= 1 << j
        assert traded(reachable(d), es) == answer
        masks.append(answer)
    assert 0 in masks and 3 in masks
    print("Histogram reachability agrees with exhaustive fixtures")

def histogram(events, receiving, movable):
    total, groups, directions = 0, set(), 0
    for tag, es in sorted(events.items()):
        feasible = reduce_tag(es, receiving[tag])
        mask = traded(feasible, es)
        directions += int(mask != 0)
        for j, (_, group, _, _) in enumerate(es):
            if mask & (1 << j):
                assert group in movable
                total += 1
                groups.add(group)
    print("arbitrary histogram-preserving changes: rows", total, "groups", len(groups),
          "directions", directions)


def main(mode, path):
    if mode == "trade":
        check_small()
    for name, opts, expected in LISTS:
        print(name)
        events, reverse, movable, counts = inputs(path, opts, expected)
        if mode == "anchor":
            print("scored, movable, lag-matched movable", *counts, "strata with variation", len(movable))
        elif mode == "overlap":
            overlap(events, reverse, movable)
        elif mode == "trade":
            histogram(events, reverse, movable)
        else:
            raise ValueError("Choose anchor, overlap or trade")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
