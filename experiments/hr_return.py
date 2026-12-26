"""HR-02 to HR-04. A directional forecast on already examined Hawaiian calls."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path
import sys

import numpy as np

from hr_pairs import likeness, load, quality, table


@dataclass(frozen=True)
class Forecast:
    block: str
    a: object
    b: object
    c: object
    sound: float
    status: str

    def lines(self):
        return (self.a.line, self.b.line, self.c.line if self.c else '-')


def windows(root):
    minutes = defaultdict(list)
    for r in table(root / 'hawaii-codas-minutes.csv'):
        start = D(r['start'])
        minutes[r['encounter']].append((start, start + D(r['seconds'])))
    return {k: sorted(v) for k, v in minutes.items()}


def covered(spans, start, end):
    t = start
    for left, right in spans:
        if left > t:
            return False
        t = max(t, right)
        if t >= end:
            return True
    return False


def prefix(a, b, long):
    if not (a.usable and b.usable and a.voice is not None and b.voice is not None):
        return None
    lower, upper = (D('2.5'), 10) if long else (D('.6'), D('2.5'))
    if lower <= b.start - a.end < upper and D('.05') < abs(a.delay - b.delay) <= D('.30'):
        return -likeness(a, b)
    return None


def result(a, b, c, spans):
    if not covered(spans, a.start, b.end + 10):
        return 'coverage'
    if c is None or c.start - b.end >= 10:
        return 'no-timely-C'
    if c.start < b.end:
        return 'overlap'
    if not c.usable:
        return 'unusable'
    da = abs(c.delay - a.delay)
    db = abs(c.delay - b.delay)
    return 'A' if da < db else 'B' if db < da else 'tie'


def ledger(clear, blocks, minutes, long=False):
    for e, seq in sorted(clear.items()):
        for i, b in enumerate(seq[1:], 1):
            a = seq[i-1]
            score = prefix(a, b, long)
            if score is None:
                continue
            c = seq[i+1] if i+1 < len(seq) else None
            yield Forecast(blocks[e[:10]], a, b, c, score, result(a, b, c, minutes[e]))


def auc(rows, score):
    hi = [score(r) for r in rows if r.status == 'A']
    lo = [score(r) for r in rows if r.status == 'B']
    return float(np.mean([1 if a > b else .5 if a == b else 0 for a in hi for b in lo])) if hi and lo else None


def fmt(x):
    return 'NA' if x is None else f'{x:.4f}'


def estimate(rows, name, score=lambda r: r.sound, full=False):
    by = defaultdict(list)
    for r in rows:
        by[r.block].append(r)
    vals = {k: auc(v, score) for k, v in sorted(by.items())}
    valid = [v for v in vals.values() if v is not None]
    m = np.mean(valid) if valid else None
    omissions = {k: np.mean([z for j, z in vals.items() if k != j and z is not None])
                 for k in vals if len(valid) > 1}
    hit_a = sum(r.status == 'A' for r in rows)
    hit_b = len(rows) - hit_a
    correct = sum((r.sound > -.5) == (r.status == 'A') for r in rows)
    min_omit = min(omissions.values(), default=None)
    print(name, 'n A B', len(rows), hit_a, hit_b, 'blocks informative', len(by), len(valid),
          'pooled within min-omit', fmt(auc(rows, score)), fmt(m), fmt(min_omit))
    if full:
        for k, v in vals.items():
            print(' ', k, dict(Counter(r.status for r in by[k])), 'AUC', fmt(v), 'omit', fmt(omissions.get(k)))
        print('predicted A/B x observed A/B',
              [[sum(bool(r.sound > -.5) == call and r.status == actual for r in rows)
                for actual in ('A', 'B')] for call in (True, False)])
        print('sound, constant A, constant B correct', correct, hit_a, hit_b)
        print('passes entire rule', bool(len(rows) >= 20 and len(valid) >= 4 and m > .6 and
                                        min_omit > .50 and correct > max(hit_a, hit_b)))


def primary(all_rows):
    print('short ledger', len(all_rows), dict(Counter(r.status for r in all_rows)))
    print('T-1539 lines A B C, date block, prediction, observed')
    for r in all_rows:
        print(*r.lines(), r.block, 'A' if r.sound > -.5 else 'B', r.status)
    estimate([r for r in all_rows if r.status in ('A', 'B')], 'short', full=True)


def challenge(rows, longer):
    estimate(rows, 'B-poor', lambda r: -quality(r.b))
    estimate(rows, 'B-scatter', lambda r: r.b.scatter)
    estimate([r for r in rows if r.block != '2017-07-19'], 'omit-July19')
    estimate([r for r in rows if r.c.ordinal == r.a.ordinal + 2], 'catalogue-consecutive')
    estimate([r for r in rows if min(abs(r.c.delay - r.a.delay), abs(r.c.delay - r.b.delay))
              <= D('.30')], 'C-nearby')
    used, chosen = set(), []
    for r in rows:
        if not used.intersection(r.lines()):
            chosen.append(r)
            used.update(r.lines())
    assert len(used) == 3 * len(chosen)
    estimate(chosen, 'disjoint')
    print('disjoint first lines', [r.a.line for r in chosen])
    print('long ledger', len(longer), dict(Counter(r.status for r in longer)))
    estimate([r for r in longer if r.status in ('A', 'B')], 'long', full=True)


def crosscheck(rows):
    estimate(rows, 'short-odd', lambda r: -(r.a.voice[0] @ r.b.voice[0]))
    print('T-1539 lines A B C, block, nearer, full C-A minus C-B, held halves')
    missing = 0
    margins = defaultdict(list)
    for r in rows:
        if r.c.voice is None:
            missing += 1
            print(*r.lines(), r.block, r.status, 'missing C voice')
            continue
        full = likeness(r.c, r.a) - likeness(r.c, r.b)
        even = np.mean(r.c.voice, axis=0) @ (r.a.voice[1] - r.b.voice[1])
        margins[r.status].append((r.block, full, even))
        print(*r.lines(), r.block, r.status, f'{full:+.5f} {even:+.5f}')
    print('missing', missing)
    for status, pairs in sorted(margins.items()):
        dates = sorted(set(p[0] for p in pairs))
        print('near', status, 'n blocks', len(pairs), len(dates))
        for j, label in [(1, 'full'), (2, 'held')]:
            m = np.array([p[j] for p in pairs])
            md = [np.mean([p[j] for p in pairs if p[0] == d]) for d in dates]
            print(label, 'mean, equal block mean, A votes, B votes',
                  fmt(m.mean()), fmt(np.mean(md)), (m > 0).sum(), (m < 0).sum())


if __name__ == '__main__':
    root, voices, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    clear, _, blocks = load(root, voices)
    spans = windows(root)
    all_rows = list(ledger(clear, blocks, spans))
    rows = [r for r in all_rows if r.status in ('A', 'B')]
    if mode == 'primary':
        primary(all_rows)
    elif mode == 'controls':
        challenge(rows, list(ledger(clear, blocks, spans, True)))
    elif mode == 'halves':
        crosscheck(rows)
    else:
        raise ValueError(mode)
