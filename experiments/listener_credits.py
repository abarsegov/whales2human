"""LC-01. Reconstruct #3272 from annotations and pressure. Aggregate output only."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import importlib.util
from pathlib import Path
import sys

import numpy as np
from exclusive_reply import bounds

# Seconds to add to the first tag for the second. Published alignment in #3272.
PAIRS = [('sw14_119a', 'sw14_119b', -1870.161),
         ('sw15_078a', 'sw15_078c', -2466.838),
         ('sw15_090a', 'sw15_090b', -1449.715),
         ('sw15_091a', 'sw15_091b', -2000.202)]


@dataclass(frozen=True)
class Call:
    key: int
    tag: str
    start: float
    own: bool
    gaps: tuple

    @property
    def end(self):
        return self.start+sum(self.gaps)

    @property
    def good(self):
        return bool(self.gaps) and min(self.gaps) > 0

    def similar(self, other):
        return (self.good and other.good and len(self.gaps) == len(other.gaps) and
                all(abs(x-y) <= .002 for x, y in zip(self.gaps, other.gaps)))


def read(csv_path, folder, hashes, reader):
    digests = {}
    for line in hashes.read_text().splitlines():
        pieces = line.split()
        if len(pieces) >= 2:
            digests[pieces[1]] = pieces[0]

    def check(path, dataset):
        with path.open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == digests[dataset+'/'+path.name]

    check(csv_path, 'S19A')
    spec = importlib.util.spec_from_file_location('s06', reader)
    loader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loader)
    tags = {'sw'+tag[5:]: tag for a,b,_ in PAIRS for tag in [a,b]}
    calls = defaultdict(list)
    with csv_path.open(encoding='utf-8-sig', newline='') as f:
        for key, row in enumerate(csv.DictReader(f)):
            if row['Tag'] in tags:
                gaps = tuple(float(row['ICI'+str(j)]) for j in range(1, int(float(row['nClicks']))))
                tag = tags[row['Tag']]
                calls[tag].append(Call(key, tag, float(row['TsTo']), row['Focal']=='1.0', gaps))
    pressure = {}
    for tag in tags.values():
        calls[tag].sort(key=lambda r: r.start)
        mat = folder/(tag+'prh10.mat')
        check(mat, 'S06')
        raw = loader.loadmat(str(mat), variable_names=['p','fs'])
        assert float(np.ravel(raw['fs'])[0]) == 10
        pressure[tag] = np.ravel(raw['p'])
    return calls, pressure


def valid(p, tag, end):
    return (end >= 60 and round((end+30)*10) < len(p[tag]) and
            not (tag == 'sw15_091a' and end+30 >= 6420 and end-60 <= 6450))


@dataclass
class Window:
    cue: Call
    partner: str
    offset: float
    copies: list
    possible: list
    stream: list
    disputed: set

    @property
    def strict(self):
        return any(self.cue.similar(x) for x in self.copies)

    def answers(self, shift=0.):
        tick = self.cue.end+self.offset+shift
        return [r for r in self.possible if tick < r.start <= tick+10]


def rebuild(calls, pressure, conflict_rule=None):
    windows, stats = {}, Counter()
    for a,b,delta in PAIRS:
        for x,y,off in [(a,b,delta),(b,a,-delta)]:
            left = [r for r in calls[x] if r.own]
            right = [r for r in calls[y] if r.own]
            def linked(u,v):
                old = abs(v.start-(u.start+off)) <= 2 and u.similar(v)
                return old if conflict_rule is None else conflict_rule(u.key,v.key,old)
            conflict = {(u.key,v.key) for u in left for v in right if linked(u,v)}
            bad = {key for pair in conflict for key in pair}
            possible = [v for v in right if v.key not in bad]
            for cue in left:
                at = cue.start+off
                pos = [(x, cue.start, cue.end), (y, at, cue.end+off)]
                stats['own'] += 1
                if not cue.good:
                    stats['invalid'] += 1
                elif cue.key in bad:
                    stats['double'] += 1
                elif any(calls[tag][0].start > t-60 or calls[tag][-1].start < t+30 for tag,t,_ in pos):
                    stats['margins'] += 1
                elif not all(valid(pressure, tag, end) for tag,_,end in pos):
                    stats['movement'] += 1
                elif not all(pressure[tag][round(10*t)] >= 5 for tag,t,_ in pos):
                    stats['shallow'] += 1
                else:
                    copies = [v for v in calls[y] if not v.own and abs(v.start-at) <= 1]
                    windows[cue.key] = Window(cue, y, off, copies, possible, left, bad)
                    stats['kept'] += 1
    return windows, stats


def groups(w):
    yield 'all', w
    for tag in sorted({r.cue.tag for r in w.values()}):
        yield tag, {i:r for i,r in w.items() if r.cue.tag == tag}


def recount(w, stats):
    print('Selection', dict(stats))
    strict = {i for i,r in w.items() if r.strict}
    for exact in [False, True]:
        edges = {i:{v.key for v in r.copies if not exact or r.cue.similar(v)} for i,r in w.items()}
        print('Copy rule', 'strict' if exact else 'loose', 'supported', sum(map(bool, edges.values())),
              'multiple candidates', sum(len(v)>1 for v in edges.values()), 'exclusive', bounds(edges, strict)[0])
    print('caller, strict positive/total, loose-only positive/total, distinct first, distinct any, first used by both groups, maximum first reuse')
    for name, subset in groups(w):
        first = {i:r.answers()[0].key for i,r in subset.items() if r.answers()}
        seen = Counter(first.values())
        any_b = {b.key for r in subset.values() for b in r.answers()}
        yes, no = set(subset)&strict, set(subset)-strict
        mixed = {first[i] for i in first if i in yes} & {first[i] for i in first if i in no}
        print(name, f'{len(first.keys()&yes)}/{len(yes)}', f'{len(first.keys()&no)}/{len(no)}',
              len(seen), len(any_b), len(mixed), max(seen.values(), default=0))
        if name == 'all':
            print('First use multiplicity -> number of B rows', dict(sorted(Counter(seen.values()).items())))
            assert (len(yes),len(no),len(first.keys()&yes),len(first.keys()&no)) == (118,42,28,17)
    assert all(r.copies for r in w.values())
    assert (stats['own'], stats['double'], stats['kept']) == (497,102,160)


if __name__ == '__main__':
    recount(*rebuild(*read(*map(Path, sys.argv[1:]))))
