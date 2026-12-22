"""Test the effect of neighboring annotated clicks on the 51 overlapping audio exclusions."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import exp
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overlap_audio import setup

RULES = {"all20": (20, False), "all50": (50, False), "wear20": (20, True)}


def guarded(row, rows, ms, wearer):
    marks = sorted(t for x in rows if x["line"] != row["line"]
                   and (not wearer or x["focal"] == 1) for t in x["times"])
    d = Fraction(ms, 1000)
    times = row["times"]
    keep = tuple(k for k, t in enumerate(times)
                 if bisect_left(marks, t-d) == bisect_right(marks, t+d))
    brute = tuple(k for k, t in enumerate(times) if all(abs(t-s) > d for s in marks))
    assert keep == brute
    return keep


def status(x, center, band):
    if x is None or center is None:
        return "lost"
    return "near" if abs(x-center) <= band else "far"


def references(c, audio):
    refs = {}
    for ctx in c.ctx.values():
        for clip, (x, _) in c.aa.signatures(ctx["group"], c.clip, audio).items():
            refs[clip] = x
    return refs


def assess(c, audio, targets):
    refs = references(c, audio)
    labels = {i: status(audio[i], refs[c.clip[i]], c.aa.NEAR) for i in c.other}
    near = set.union(*c.aa.near(c.ctx, c.clip, audio).values())
    assert near == {i for i in c.other if labels[i] == "near"}
    lost = {i for i in c.other if labels[i] == "lost"}
    print("reference", len(refs), sum(x is None for x in refs.values()))
    for name, ids in (("priority", targets), ("all", c.other), ("old-near", c.a),
                      ("old-far", c.other-c.a-c.unreliable), ("old-absent", c.unreliable)):
        print("new", name, *tally(labels, ids))
    for name, mask in (("guarded", near), ("fallback", near | (lost & c.a))):
        n, o, e, b = c.estimate(mask, direct=True)
        print("hazard", name, len(mask), n, o, round(e, 7), round(exp(b), 8))


def tally(labels, ids):
    counts = Counter(labels[i] for i in ids)
    return [counts[k] for k in ("near", "far", "lost")]


def run(args):
    c, alt, _, _, overlap, _ = setup(args)
    targets = c.a & overlap
    assert len(targets) == 51
    sheets = alt["load"](args.data/"S04")
    times = {}
    keep = {mode: {} for mode in RULES}
    for i in sorted(c.audio):
        tag, clip, pos = c.refs[i]
        seq = sheets[f"{tag}_Coda_{clip}"]
        row, = [r for r in seq if r["line"] == pos-1]
        times[i] = tuple(map(float, row["times"]))
        for mode, spec in RULES.items():
            if mode == "all20" or i in targets:
                keep[mode][i] = guarded(row, seq, *spec)
    drawn = {i: [] for i in targets}
    rng = random.Random(1132)
    for _ in range(999):
        for i in sorted(targets):
            n = len(keep["all20"][i])
            drawn[i].append(tuple(sorted(rng.sample(range(len(times[i])), n))))
    refs = references(c, c.audio)
    outcomes = {mode: {} for mode in RULES}
    clean = {}
    null = np.zeros((999, 3), dtype=int)
    old_clip = None
    for i in sorted(c.audio):
        pair = c.clip[i]
        if pair != old_clip:
            tag, clip = pair
            y, rate = c.aa.rs.prep(args.data/"S04"/f"{tag}_Coda_{clip}.flac")
            old_clip = pair

        @lru_cache(None)
        def estimate(positions):
            values = [times[i][k] for k in positions]
            entry = c.aa.rs.coda(y, rate, values)
            return entry["ipi"] if entry["reliable"] else None

        assert estimate(tuple(range(len(times[i])))) == c.audio[i]
        clean[i] = estimate(keep["all20"][i])
        if i not in targets:
            continue
        center = refs[pair]
        assert status(c.audio[i], center, c.aa.NEAR) == "near"
        for mode in RULES:
            outcomes[mode][i] = status(estimate(keep[mode][i]), center, c.aa.NEAR)
        for k, idx in enumerate(drawn[i]):
            label = status(estimate(idx), center, c.aa.NEAR)
            null[k, ("near", "far", "lost").index(label)] += 1
    print("replayed", len(c.audio), len(c.other))
    for mode, labels in outcomes.items():
        for name in ["all"]+sorted(c.ctx):
            ids = {i for i in targets if name == "all" or c.clip[i][0] == name}
            untouched = sum(len(times[i]) == len(keep[mode][i]) for i in ids)
            nlow = sum(len(keep[mode][i]) < c.aa.rs.MIN_CLICKS for i in ids)
            print("guard", mode, name, len(ids), *tally(labels, ids), untouched, nlow,
                  sum(len(times[i]) for i in ids), sum(len(keep[mode][i]) for i in ids))
    assert (null.sum(axis=1) == 51).all()
    nfar = tally(outcomes["all20"], targets)[1]
    tail = int(sum(null[:, 1] >= nfar))
    print("random-far", nfar, tail, (1+tail)/1000)
    print("random-counts", np.percentile(null, [2.5, 50, 97.5], axis=0).T.tolist())
    assess(c, clean, targets)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("recount", "review", "audio", "reader", "model", "remote", "data"):
        parser.add_argument(arg, type=Path)
    run(parser.parse_args())
