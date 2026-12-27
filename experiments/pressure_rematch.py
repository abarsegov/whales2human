"""PRM. Insert one isolated unlisted opportunity and recompute earlier matches."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
import hashlib
from math import floor
from pathlib import Path
import runpy
import sys

import numpy as np

FILES = ["experiments/listing-motion/recount.py","experiments/listing-share/inputs.sha256","experiments/behaviour-labels/deployments.csv","tools/s06.py"]
PIN = 'b61706278012f7cc223ad0c00a3d09294ce902e322939171b1ad08790d5da364'
EXPECTED = {'090': (206, 5, 3, 510, 346), '091': (39, 2, 2, 931, 774)}


class Inputs:
    def __init__(self, csv, mats):
        self.csv, self.mats = csv, mats

    def __truediv__(self, name):
        return {'S19A.csv': self.csv, 'S06': self.mats}[name]


def baseline(parent, table, mats):
    digest = b''.join(hashlib.sha256((parent/f).read_bytes()).digest() for f in sorted(FILES))
    assert hashlib.sha256(digest).hexdigest() == PIN
    q = runpy.run_path(str((parent/FILES[0]).resolve()))
    origins = q['origin']
    for name in list(origins):
        if name[:3] not in EXPECTED:
            del origins[name]
    records, calls = q['read_data'](Inputs(table, mats))
    assert len(records) == len(origins) == 4
    for date in EXPECTED:
        tally = Counter()
        for b in sorted(records):
            if b[:3] == date:
                tally.update(q['pressure'](b, records, calls)[0])
        vals = (tally['hit']+tally['miss'], tally['first'], tally['pairs'],
                tally['hidden'], tally['new ascent'])
        print('PRM-01', date, 'eligible, first, pairs, hidden, new ascent', vals)
        assert vals == EXPECTED[date]
        assert tally['Y'] == tally['control Y hit'] == tally['control Y miss'] == 0
    return q, records, calls

class Block:
    def __init__(self, b, q, records, calls):
        self.b = b
        (a,) = [z for z in records if z[:3] == b[:3] and z != b]
        lo, hi, p, raw, f, start, end = records[b]
        self.p = p
        # Last shallow crossing on the repaired one-second clock.
        shallow = p < 30
        up = np.flatnonzero((p[:-1] >= 30) & shallow[1:])+1
        up = up[(up > lo) & (up < hi)]
        stamps = np.arange(lo+300, hi-330)
        last = np.searchsorted(up, stamps, 'right')-1
        change = p-np.roll(p, 30)
        ok = (last >= 0) & (stamps-up[last] >= 30) & shallow[stamps] & (change[stamps] < 3)
        self.ages = {int(t): int(t-up[k]) for t, k in zip(stamps[ok], last[ok])}
        self.pool = [t for t in self.ages if t >= lo+301]
        self.ascents = set()
        self.orig = []
        self.all = []
        for s, t, _, _, _, _, first in q['projected'](b, records, calls):
            if floor(s)-300 >= lo and t in self.ages:
                self.all.append(t)
                self.ascents.add(t-self.ages[t])
                if first:
                    self.orig.append((s, len(self.orig), t))
        # No look-ahead in matching. Dive flags enter summaries only.
        crossing = np.flatnonzero(shallow[:-1] & (p[1:] >= 30))+1
        good = [j for j in crossing if lo < j and j+30 < hi and p[j+30] >= p[j]+10
                and np.all(p[j:j+31] >= 30)]
        self.y = {t: int(bisect_right(good, t+120) > bisect_right(good, t)) for t in self.ages}
        assert not any(self.y[t] for t in self.all)
        self.choices = {}
        ordered = sorted(self.pool, key=self.ages.get)
        by_age = np.array(ordered, dtype=int)
        ages = np.array([self.ages[t] for t in ordered])
        for t in self.ages:
            age = self.ages[t]
            ix = slice(np.searchsorted(ages, age-60), np.searchsorted(ages, age+60, 'right'))
            w, g = by_age[ix], ages[ix]
            dp = abs(p[w]-p[t])
            dc = abs(change[w]-change[t])
            keep = (t-w >= 330) & (t-age != w-g) & (dp <= 5) & (dc <= 3)
            cost = abs(g[keep]-age)/60+dp[keep]/5+dc[keep]/3
            w = w[keep]
            self.choices[t] = w[np.lexsort((w, cost))].tolist()
        self.base = self.match(self.orig)
        self.used = [u for _, t, w in self.base for u in (t, w)]
        assert not any(self.y[w] for _, _, w in self.base)
        offset = q['origin'][b]-q['origin'][a]
        al, ah, ap = records[a][:3]
        listed = sorted([u for u, _, _ in calls[b]]+[u+offset for u, _, _ in calls[a]])
        self.iso, self.shallow = set(), set()
        for t in self.pool:
            s = t-1
            at = s-offset
            if not (al <= at and at+1 < ah and start <= s <= end and t*f < len(raw)-1):
                continue
            if bisect_left(listed, s-120) != bisect_right(listed, s+120):
                continue
            self.iso.add(t)
            if ap[floor(at)] < 30:
                self.shallow.add(t)

    def match(self, sequence, blocked=()):
        used = list(blocked)
        result = []
        for _, i, t in sequence:
            if any(abs(t-v) < 330 for v in used):
                continue
            for w in self.choices[t]:
                if all(abs(w-v) >= 330 for v in used):
                    result.append((i, t, w))
                    used.extend((t, w))
                    break
        return result

    def try_one(self, t, frozen):
        trial = (t-1, -1, t)
        if frozen:
            return self.base+self.match([trial], self.used)
        seq = sorted(self.orig+[trial], key=lambda z: z[0])
        return self.match(seq)

def collect(blocks, date, mode, frozen, check=False):
    count, changes, pair_n, signs = Counter(), 0, set(), Counter()
    examples = {}
    for b in blocks:
        if mode == 'outer':
            ticks = b.pool
        elif mode == 'shallow':
            ticks = sorted(b.shallow)
        elif mode == 'new':
            ticks = sorted(t for t in b.iso if t-b.ages[t] not in b.ascents)
        else:
            ticks = sorted(b.iso)
        others = EXPECTED[date][2]-len(b.base)
        for ix, t in enumerate(ticks):
            pairs = b.try_one(t, frozen)
            changed = [v for v in pairs if v[0] >= 0] != b.base
            changes += changed
            added = [(b.y[u], b.y[w]) for i, u, w in pairs if i < 0]
            n = others+len(pairs)
            pair_n.add(n)
            delta = sum(b.y[u]-b.y[w] for _, u, w in pairs)
            if not added:
                assert not changed and n == EXPECTED[date][2] and delta == 0
                count['-'] += 1
            else:
                assert len(added) == 1
                count['%d%d' % added[0]] += 1
            if n:
                value = Fraction(delta, n)
                signs[value] += 1
                examples.setdefault(value, (b, t, frozen, pairs))
            if check and ix % 211 == 0:
                verify(b, t, frozen, pairs)
    if check and examples:
        for key in {min(examples), max(examples)}:
            verify(*examples[key])
    limits = [Fraction(0)]+list(signs)
    print(date, mode, 'fixed' if frozen else 'replay', sum(count.values()),
          *(count[k] for k in ('-', '00', '01', '10', '11')), changes, sorted(pair_n),
          str(min(limits)), str(max(limits)),
          ' '.join('%s=%d' % (v, signs[v]) for v in sorted(signs)))


def study(q, records, calls, checks=False):
    print('date rule fit ticks unmatched added00 01 10 11 changed pair_counts min max fractions')
    for date, expected in EXPECTED.items():
        blocks = [Block(b, q, records, calls) for b in sorted(records) if b[:3] == date]
        assert sum(len(b.all) for b in blocks) == expected[0]
        assert sum(len(b.orig) for b in blocks) == expected[1]
        assert sum(len(b.base) for b in blocks) == expected[2]
        hits = [(b, t) for b in blocks for t in b.pool if b.y[t]
                and len(b.try_one(t, True)) > len(b.base)]
        assert len(hits) == expected[3]
        assert sum(t-b.ages[t] not in b.ascents for b, t in hits) == expected[4]
        for mode in (['isolated', 'shallow', 'new', 'outer'] if checks else ['isolated']):
            for frozen in (True, False):
                collect(blocks, date, mode, frozen, checks)
        if checks:
            for b in blocks:
                independent_base(b)

verified = set()


def verify(b, t, frozen, pairs):
    import pressure_rematch_check as ref
    key = b.b, t, frozen
    if key in verified:
        return
    if frozen:
        actual = tuple((u, w) for i, u, w in pairs if i < 0)
        want = ref.match(b.p, b.ages, b.pool, [t], b.used)
    else:
        actual = tuple((u, w) for i, u, w in pairs)
        pos = bisect_right([x[0] for x in b.orig], t-1)
        order = [x[2] for x in b.orig]
        order.insert(pos, t)
        want = ref.match(b.p, b.ages, b.pool, order)
    assert want == actual
    verified.add(key)


def independent_base(b):
    import pressure_rematch_check as ref
    orig = [t for _, _, t in b.orig]
    assert ref.match(b.p, b.ages, b.pool, orig) == tuple((t, w) for i, t, w in b.base)
    assert all(ref.outcome(b.p, t) == flag for t, flag in b.y.items())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    import pressure_rematch_check as ref
    assert ref.selftest()
    study(*baseline(*map(Path, sys.argv[1:])), checks=True)
    print('PRM-03 synthetic guards, all grid outcomes and original pairs agree')
    print('Distinct insertion and fit checks including boundary cases', len(verified))
