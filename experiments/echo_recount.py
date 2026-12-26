"""EL-01. Count directed S01 turns by day, with no model fitting or unpickling."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import math
from pathlib import Path
import pickletools
import sys

PINS = {
    'ornaments.p': '8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d',
    'sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
}

# Deployment days from ornament_change.py. Last four columns from #3280 score.
REFERENCE = """106 2014-04-16 40 2 4 0
114 2014-04-24 17 0 0 0
119 2014-04-29 16 0 0 0
061 2015-03-02 468 26 24 1
078 2015-03-19 70 1 1 0
085 2015-03-26 131 4 2 0
090 2015-03-31 159 5 2 0
091 2015-04-01 84 2 2 0
097 2015-04-07 14 0 0 0
100 2015-04-10 89 3 2 0
115 2016-04-24 17 2 1 1
133 2016-05-12 57 0 2 0
134 2016-05-13 15 1 0 0"""


def binom(n, p, cutoff):
    return sum(math.comb(n, k)*p**k*(1-p)**(n-k) for k in range(cutoff+1))


def count(root, verbose=False, rec_counts=None):
    for key, digest in PINS.items():
        if sha256((root/key).read_bytes()).hexdigest() != digest:
            raise ValueError(key)
    labels = []
    for op, arg, _ in pickletools.genops((root/'ornaments.p').read_bytes()):
        if op.name == 'BININT1' and arg in (0, 1):
            labels.append(arg)
        elif op.name not in 'PROTO FRAME EMPTY_LIST BINPUT LONG_BINPUT MEMOIZE MARK APPENDS APPEND STOP'.split():
            raise ValueError(op.name)
    records = defaultdict(list)
    with open(root/'sperm-whale-dialogues.csv', encoding='utf-8-sig', newline='') as stream:
        for idx, row in enumerate(csv.DictReader(stream)):
            t = float(row['TsTo'])
            records[row['REC']].append((t, t+float(row['Duration']), row['Whale'], idx))
    assert len(labels) == sum(map(len, records.values())) == 3840 and sum(labels) == 151
    totals = defaultdict(list)
    for rec, rows in records.items():
        rows.sort(key=lambda row: row[0])
        for t, _, b, target in rows:
            prior = [r for r in rows if r[0] < t]
            others = [r for r in prior if r[2] != b]
            if not others or max(r[1] for r in others) > t:
                continue
            h, end, a, cue = max(others, key=lambda r: r[1])
            own = [r[0] for r in prior if r[2] == b]
            if t-end > 10 or any(s > h for s in own) or not any(t-60 <= s < h for s in own):
                continue
            totals[rec[2:5]].append((cue, target, rec, a, b))
    sizes, answers = [], []
    if verbose:
        print('date turns cue target joint unique_cues REC_with_cue recipient_REC_role chained_rows')
    for line in REFERENCE.splitlines():
        d, date, *expected = line.split()
        turns = totals.pop(d)
        positive = [r for r in turns if labels[r[0]]]
        if rec_counts is not None:
            rec_counts.update(r[2] for r in positive)
        observed = [len(turns), len(positive), sum(labels[r[1]] for r in turns),
                    sum(labels[r[1]] for r in positive)]
        assert observed == list(map(int, expected)), (d, observed)
        cues = {r[0] for r in positive}
        if verbose:
            print(date, *observed, len(cues), len({r[2] for r in positive}),
                  len({(r[2], r[4]) for r in positive}), len(cues & {r[1] for r in turns}))
        if positive:
            sizes.append(len(positive))
            answers.append(observed[-1])
    assert not totals
    return sizes, answers


if __name__ == '__main__':
    n, x = count(Path(sys.argv[1]), True)
    print('Active dates, cue turns, echoes', len(n), sum(n), sum(x))
    low, high = 0., 1.
    for _ in range(60):
        p = (low+high)/2
        if binom(sum(n), p, sum(x)) > .05:
            low = p
        else:
            high = p
    print(f'Independent upper {high:.8f}')
