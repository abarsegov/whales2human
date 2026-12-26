"""HR-01. Reconstruct the published adjacent-pair check from summary tables."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


@dataclass
class Call:
    line: int
    ordinal: int
    encounter: str
    start: D
    end: D
    delay: D
    scatter: float
    usable: bool
    voice: object


def decode(s):
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
    x = np.array([alphabet.index(ch) for ch in s]) * .05
    x -= x.mean()
    return x / np.sqrt(x @ x + 1e-9)


def quality(a):
    x, y = a.voice
    return max(0., x @ y)


def likeness(a, b):
    x, y = a.voice
    v, w = b.voice
    return (x @ w + y @ v) / 2


def table(path):
    with path.open(encoding='utf8', newline='') as stream:
        return list(csv.DictReader(stream))


def load(root, voices):
    raw = voices.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == 'c813b0819ce8e0b4a70fe7096f97b0cede0182a3317c925a1ffe9594ed0c10d8'
    v = {}
    for row in table(voices):
        k = (row['encounter'], row['start'])
        assert k not in v
        v[k] = (decode(row['odd']), decode(row['even']))
    rows = table(root / 'hawaii-codas.csv')
    likely = [r for r in rows if 'double' not in r['flags'].split() and float(r['likely'] or 0) >= .5]
    db = np.percentile([float(r['sharp_db']) for r in likely], 10)
    scatter = np.percentile([float(r['delay_sd_ms']) for r in likely], 90)
    ordered = defaultdict(list)
    for line, row in enumerate(rows, 2):
        ordered[row['encounter']].append((line, row))
    clear = defaultdict(list)
    seen = set()
    windows = defaultdict(list)
    for m in table(root / 'hawaii-codas-minutes.csv'):
        windows[m['encounter']].append((D(m['start']), D(m['seconds'])))
    missing, boundary = [], []
    for e, rr in sorted(ordered.items()):
        for ord_, (line, r) in enumerate(sorted(rr, key=lambda x: D(x[1]['start']))):
            k = (e, r['start'])
            flags = set(r['flags'].split())
            if 'double' in flags or float(r['sharp_db'] or 0) < db or float(r['delay_sd_ms']) > scatter:
                continue
            assert k not in seen
            seen.add(k)
            ok = not flags.intersection({'turning', 'endfire'})
            if ok and k not in v:
                missing.append(line)
                t = D(r['start'])
                start, length = max(item for item in windows[e] if item[0] <= t)
                last = t + sum(map(D, r['gaps_ms'].split())) / 1000
                if t - start < D('.03') or start + length - last < D('.02'):
                    boundary.append(line)
            a = Call(line, ord_, e, D(r['start']), D(r['end']), D(r['delay_ms']),
                     float(r['delay_sd_ms']), ok, v.get(k))
            assert a.end > a.start
            clear[e].append(a)
    links = defaultdict(set)
    for r in table(root / 'hawaii-codas-encounters.csv'):
        links[r['field_encounter']].add(r['encounter'][:10])
    blocks = {d: d for dates in links.values() for d in dates}
    assert all(e[:10] in blocks for e in ordered)
    for dates in links.values():
        touched = {blocks[d] for d in dates}
        blocks = {d: min(touched) if k in touched else k for d, k in blocks.items()}
    assert all(len({blocks[d] for d in dates}) == 1 for dates in links.values())
    return clear, (len(rows), len(v), len(seen), db, scatter, missing, boundary), blocks


def reference(clear, meta, blocks):
    print('dates, linked blocks:', len(blocks), len(set(blocks.values())))
    print('linked to earlier date:', {d: k for d, k in sorted(blocks.items()) if d != k})
    print('calls, voices, clear, sharp minimum, scatter maximum:', *meta[:5])
    print('unvoiced usable lines, of these near file edge:', *meta[5:])
    assert meta[1] == 1089
    for lo, hi, expected in [(.6, 2.5, (116, 40, .48)), (2.5, 10., (273, 148, .85))]:
        n = lost = unclear = 0
        sim, norms = [], []
        exact = []
        for series in clear.values():
            for a, b in zip(series, series[1:]):
                gap = float(b.start) - float(a.end)
                delay = abs(float(a.delay) - float(b.delay))
                if not lo <= gap < hi:
                    continue
                if a.voice is None or b.voice is None:
                    lost += 1
                    continue
                if delay <= .3 or delay >= 1.:
                    n += 1
                else:
                    unclear += 1
                if .05 <= delay < .30:   # known.py apart(), floating point
                    sim.append(likeness(a, b))
                    norms.append(np.sqrt(quality(a) * quality(b)))
                if D('.05') < abs(a.delay - b.delay) <= D('.30'):
                    exact.append((a.line, b.line))
        ratio = sum(sim) / sum(norms)
        print(lo, hi, 'decisive, unusable, intermediate, published middle, ratio, forecast delay cut:',
              n, lost, unclear, len(sim), round(ratio, 6), len(exact))
        assert (n, len(sim), round(ratio, 2)) == expected


if __name__ == '__main__':
    reference(*load(Path(sys.argv[1]), Path(sys.argv[2])))
