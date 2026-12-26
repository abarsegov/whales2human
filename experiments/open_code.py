"""OC-01 to OC-05. Deterministic anonymous packet comparison on the DQ input."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from random import Random
from statistics import mean, median
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import north
import south
from pulse_source import series
from pulse_score import block_cost, synthetic

CODE = (north, south)
SRC = [(HERE / f"{m.__name__}.py").read_bytes().replace(b"\r\n", b"\n") for m in CODE]
PRICE = sum(len(zlib.compress(s, 9)) for s in SRC)
SEEDS = range(710, 720)


def packet(model, events):
    raw = model.encode((e for e in events))
    assert isinstance(raw, bytes)
    assert model.decode(raw) == events
    return raw


def contracts():
    examples = [[], [(0, 0)], [(1, 1)], [(2**40, 0)], [(99, 1)]*40,
                [(0, 0)]*6 + [(0, 1)]*7, [(0, 1), (1, 0), (2**40, 1)]]
    rng = Random(1976)
    for _ in range(80):
        step = rng.choice([0, 1, 7, 31, 127, 128, 3000, 2**26])
        n = rng.randrange(1, 220)
        ts = [rng.randrange(step+1) for _ in range(n)]
        examples.append(sorted((t, rng.randrange(2)) for t in ts))
        examples.append([(i*(step+1), i%2) for i in range(n)])
    for m, src in zip(CODE, SRC):
        assert len(src) <= 6000
        samples = [packet(m, e) for e in examples]
        for e, blob in reversed(list(zip(examples, samples))):
            assert packet(m, e) == blob
        print(m.__name__, len(src), "bytes", len(zlib.compress(src, 9)), "compressed",
              len(samples), "roundtrips twice", hashlib.sha256(src).hexdigest())


def compare(model, events):
    # The two 32-bit length slots cancel in the split comparison.
    joint = packet(model, events)
    split = [packet(model, [(t, 0) for t, c in events if c == bit]) for bit in (0, 1)]
    recovered = sorted((t, k) for k, data in enumerate(split)
                       for t, c in model.decode(data))
    assert recovered == events
    return len(joint), sum(map(len, split))-len(joint)


def collect(groups):
    rows = {}
    for b, streams in sorted(groups.items()):
        count = sum(map(len, streams))
        # Values are bytes. Each bin stores series, points, split-joint and B-joint.
        models = []
        baseline = [block_cost([e], "B")//8 - 8 for e in streams]
        header = 4+4*len(streams)
        base = 8*(sum(baseline)+header)
        for codec in CODE:
            buckets = {k: [0, 0, 0, 0] for k in ("single", "both", "tied")}
            length = header
            for events, old in zip(streams, baseline):
                n, split = compare(codec, events)
                ts = [set(t for t, bit in events if bit == c) for c in (0, 1)]
                key = "single" if not all(ts) else "tied" if ts[0] & ts[1] else "both"
                packed = [1, len(events), split, old-n]
                buckets[key] = [u+v for u, v in zip(buckets[key], packed)]
                length += n
            assert sum(v[3] for v in buckets.values()) == base//8-length
            models.append([length, buckets])
        rows[b] = [count, base//8, models]
    return rows


def select(rows):
    # No held-out lengths or held-out sizes enter the selector.
    loss = {b: Fraction(ms[0][0]-ms[1][0], n) for b, (n, _, ms) in rows.items()}
    return {b: int(sum(d for k, d in loss.items() if k != b) > 0) for b in rows}


def subgroup(rows, picked, labels):
    cells = [[ms[picked[b]][1][k] for k in labels] for b, (_, _, ms) in rows.items()]
    sums = [list(map(sum, zip(*c))) for c in cells]
    usable = [8*d/n for _, n, d, _ in sums if n]
    return (*map(sum, zip(*sums)), len(usable), mean(usable) if usable else None)


def summarize(rows, detail=False):
    picked = select(rows)
    total = sum(n for n, _, _ in rows.values())
    delta = []
    gross = 0
    for b, (n, old, ms) in rows.items():
        choice = picked[b]
        new = ms[choice][0]
        gain = old-new-1
        gross += gain
        delta.append(8*gain/n - 8*PRICE/total)
        if detail:
            print(b, n, old, ms[0][0], ms[1][0], CODE[choice].__name__, f"{delta[-1]:+.6f}")
    split = subgroup(rows, picked, ("single", "both", "tied"))[-1]
    return mean(delta), 8*(gross-PRICE), sum(x>0 for x in delta), sum(picked.values()), split


def assess(rows, repeat, detail=False):
    net, bits, wins, ns, split = summarize(rows, detail)
    drops = {b: summarize({k:v for k,v in rows.items() if k != b})[0] for b in rows}
    no_rep = summarize({k:v for k,v in rows.items() if k not in repeat})[0]
    if detail:
        print("charged source bytes", PRICE, "selector bytes", len(rows))
        print("drop each", " ".join(f"{b}={x:+.6f}" for b,x in drops.items()))
        for labels in (("single",), ("both","tied")):
            n, pulses, ds, db, blocks, avg = subgroup(rows, select(rows), labels)
            print(labels, "series points split-joint B-joint bytes, blocks, split bpe",
                  n, pulses, ds, db, blocks, f"{avg:+.6f}")
    return net, bits, wins, ns, split, min(drops.values()), no_rep


def fmt(result):
    return " ".join(f"{x:+.7f}" if isinstance(x, float) else str(x) for x in result)


def study(groups, repeat, tag):
    if tag == "real":
        streams = groups
    else:
        kind, number = tag.split("-")
        assert kind in ("null", "planted") and int(number) in SEEDS
        rng = Random(int(number))
        streams = {b: [synthetic(len(s), rng.randrange(2**48), kind == "planted")
                       for s in group] for b, group in sorted(groups.items())}
    rows = collect(streams)
    ans = assess(rows, repeat, detail=tag=="real")
    print(tag, fmt(ans), flush=True)
    return rows


def bins(cache, tag):
    return json.loads((cache/f"{tag}.json").read_text())


def all_controls(cache, repeat):
    return {kind: [assess(bins(cache, f"{kind}-{i}"), repeat)[4] for i in SEEDS]
            for kind in ("null", "planted")}


def calibrate(dist):
    for k, vals in dist.items():
        print(k, "min median max", fmt((min(vals), median(vals), max(vals))))
    ceiling = max(dist["null"])
    n = sum(v > ceiling for v in dist["planted"])
    passed = n>=8 and median(dist["planted"]) > ceiling
    print("planted above max null", n, "sensitive", passed)
    return ceiling, passed

def robust(cache):
    for labels in (("both","tied"), ("both",)):
        print("include", *labels)
        dist = {"null": [], "planted": []}
        for kind in dist:
            for i in SEEDS:
                rows = bins(cache, f"{kind}-{i}")
                r = subgroup(rows, select(rows), labels)
                print(kind, i, fmt(r))
                dist[kind].append(r[-1])
        ceiling, passed = calibrate(dist)
        rows = bins(cache, "real")
        r = subgroup(rows, select(rows), labels)
        print("real", fmt(r), "exceeds null", r[-1]>ceiling, "control sensitive", passed)


def toy():
    groups = {str(b): [[(0, 0), (0, 1), (3, 1)], [(0, 0), (8+b, 0)],
                       [(0, 0), (90+b, 1)]] for b in range(6)}
    rows = collect(groups)
    for b, choice in select(rows).items():
        losses = [mean(Fraction(ms[k][0], n) for name, (n, _, ms) in rows.items()
                       if name != b) for k in range(2)]
        assert choice == losses.index(min(losses))
        changed = json.loads(json.dumps(rows))
        changed[b][2][0][0] += 1000000
        changed[b][2][1][0] -= 1000000
        assert select(changed)[b] == choice
    assert subgroup(rows, select(rows), ("both",))[0:2] == (6,12)
    assert subgroup(rows, select(rows), ("tied",))[0:2] == (6,18)
    assert subgroup(rows, select(rows), ("single",))[0:2] == (6,12)
    assert sum(n for n, _, _ in rows.values()) == 42
    print("18 toy packets per program, exact joint and split decoding")
    print("6 held-out perturbations invariant, bucket and selector checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["contracts","toy","simulate","controls","real","robust"])
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("cache", type=Path, nargs="?")
    parser.add_argument("part", nargs="?", type=int, default=0)
    parser.add_argument("parts", nargs="?", type=int, default=1)
    args = parser.parse_args()
    if args.stage == "contracts":
        return contracts()
    if args.stage == "toy":
        return toy()
    groups, repeat = series(args.source)
    assert (len(groups), sum(map(len, groups.values())),
            sum(len(e) for g in groups.values() for e in g)) == (13, 147, 16822)
    cache = args.cache
    cache.mkdir(parents=True, exist_ok=True)
    if args.stage == "simulate":
        tags = [f"{kind}-{i}" for kind in ("null", "planted") for i in SEEDS]
        for tag in tags[args.part::args.parts]:
            rows = study(groups, repeat, tag)
            (cache/f"{tag}.json").write_text(json.dumps(rows, sort_keys=True))
        return
    if args.stage == "robust":
        return robust(cache)
    print("net bpe, total net bits, positive blocks, south choices, split-joint bpe,"
          " min deletion bpe, excluded recurring wearers bpe")
    if args.stage == "controls":
        for kind in ("null","planted"):
            for i in SEEDS:
                print(kind, i, fmt(assess(bins(cache, f"{kind}-{i}"), repeat)))
    ceiling, passed = calibrate(all_controls(cache, repeat))
    if args.stage == "real":
        print("block n B-bytes north-bytes south-bytes selected net-bpe")
        rows = study(groups, repeat, "real")
        expected = {a[0]:int(a[3]) for a in (line.split() for line in
                    (HERE/"dq04.txt").read_text().splitlines()) if a and a[0].startswith("201")}
        assert {b: 8*x[1] for b,x in rows.items()} == expected
        assert sum(x[1] for x in rows.values()) == 26642
        (cache/"real.json").write_text(json.dumps(rows, sort_keys=True))
        net, bits, wins, _, split, least, norep = assess(rows, repeat)
        compact = net>0 and bits>0 and wins>=9 and least>0 and norep>0
        print("compact", compact, "exceeds null", split>ceiling,
              "cross-stream lead", compact and passed and split>ceiling)


if __name__ == "__main__":
    main()
