"""Opportunity ceilings for T-3955, with dates deliberately never pooled for scoring."""
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import accumulate
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent
P = runpy.run_path(str(ROOT / 'recheck-s01-two-mark-participation' / 'score.py'))
S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
SELECTED = set(P['DATES'])


def full(path):
    recs, bad, missing = defaultdict(list), set(), 0
    counts = Counter()
    for line, r in P['rows'](path, S01):
        name = r['REC']
        counts[name] += 1
        try:
            n = int(r['nClicks'])
            gaps = tuple(P['ticks'](r[f'ICI{i}']) for i in range(1, n))
            clicks = tuple(accumulate(gaps, initial=P['ticks'](r['TsTo'])))
            if not name or n <= 0 or any(gap <= 0 for gap in gaps):
                raise ValueError('invalid timing')
        except (ArithmeticError, KeyError, TypeError, ValueError):
            bad.add(name)
            continue
        try:
            role = int(r['Whale'])
            if role <= 0:
                raise ValueError('invalid role')
        except (ValueError, TypeError):
            role = -line
            missing += 1
        recs[name].append(P['Mark'](line, role, clicks, gaps))
    for name in bad:
        recs.pop(name, None)
    return recs, counts, bad, missing


def scan(recs, tags, open_scope=False, unique=False):
    out, origin = {}, {}
    n = 0
    for name, seq in recs.items():
        if unique:
            seq = [replace(row, role=row.line) for row in seq]
        # The parent requires a date field on construction. Additional views are
        # never used in a model or treated as independent dates.
        P['DATES'].setdefault(name[:6], 'unused')
        record = P['Recording'](name, seq, tags)
        if open_scope:
            record.scopes = [0]*len(seq)
        windows = record.windows()
        n += len(windows)
        for w in windows:
            if w['issue'] != 'issued':
                continue
            k = (w['a'], w['b'])
            assert k not in out
            m = len(w['follow'])
            outside = set(w['roster']) - set(w['anchor_roles'])
            out[k] = m, bool(not unique and m == 2 and outside.intersection(w['follow']))
            origin[k] = name[:6]
    return out, origin, n


def counts(out):
    return (len(out), sum(m >= 1 for m, _ in out.values()),
            sum(m == 2 for m, _ in out.values()), sum(v for _, v in out.values()))


def original(s01, s19):
    recs, tags = P['load'](s01, s19)
    raw, origin, pairs = scan(recs, tags)
    assert (pairs, *counts(raw)) == (2344, 14, 13, 9, 5)
    assert set(origin.values()) == {'sw061b'}
    return recs, tags, raw


def support(s01, s19):
    recs, tags, raw = original(s01, s19)
    all_recs, sizes, bad, missing = full(s01)
    assert all(all_recs[name] == seq for name, seq in recs.items())
    print('parent 2344 adjacent pairs, issued / first / both / outsider', *counts(raw))
    print('S01 rows', sum(sizes.values()), 'exact RECs', len(sizes),
          'tag prefixes', len({x[:6] for x in sizes}))
    print('unparsed RECs', len(bad), 'worst-case extra pairs', sum(sizes[x]-1 for x in bad),
          'unusable labels', missing)


def includes(small, large, compare_outsiders=True):
    assert small.keys() <= large.keys()
    for k, (n, outsider) in small.items():
        assert large[k][0] >= n
        if compare_outsiders and outsider:
            assert large[k][1]


def describe(name, bundle, unique=False):
    records, origin, pairs = bundle
    n, first, both, outsider = counts(records)
    resolved_tags = {origin[k] for k, (m, _) in records.items() if m == 2}
    print(name, 'pairs', pairs, 'issued', n, 'first', first, 'both', both,
          'outsider', '-' if unique else outsider, 'tag prefixes with both', len(resolved_tags))


def numeric(s01, s19):
    chosen, tags, raw = original(s01, s19)
    all_recs, sizes, bad, missing = full(s01)
    assert not bad and not missing   # verified pinned inputs
    limited = scan(chosen, tags, open_scope=True)
    every = scan(all_recs, tags, open_scope=True)
    assert every[2] == sum(sizes.values()) - len(sizes)
    includes(raw, limited[0])
    includes(limited[0], every[0])
    describe('same tags, one scope per REC', limited)
    describe('all views, one scope per REC', every)
    rest = {k: v for k, v in every[0].items() if every[1][k] not in SELECTED}
    print('additional views only, issued / first / both / outsider', *counts(rest))
    print('minimum shortfall at 60 resolved', max(0, 60-counts(every[0])[2]))
    return every[0]


def challenge(s01, s19):
    _, tags, raw = original(s01, s19)
    recs, sizes, bad, missing = full(s01)
    assert not bad and not missing
    base, _, _ = scan(recs, tags, True)
    hypothetical = scan(recs, tags, True, True)
    relaxed = hypothetical[0]
    includes(raw, base)
    includes(base, relaxed, False)
    describe('all views, distinct label per row', hypothetical, True)
    print('additional two-mark windows after removing role-equality constraints',
          counts(relaxed)[2] - counts(base)[2])
    print('minimum shortfall at 60 resolved', max(0, 60-counts(relaxed)[2]))
    verify = runpy.run_path(str(ROOT / 'ro_reference.py'))['audit']
    for unique, expected in ((False, base), (True, relaxed)):
        assert verify(s01, unique) == expected
    print('second implementation matches all issue keys and follow lengths in both runs,')
    print('and the numeric outsider flags. No outsider estimate under relabeling.')


if __name__ == '__main__':
    modes = {'support': support, 'numeric': numeric, 'challenge': challenge}
    if len(sys.argv) != 4 or sys.argv[3] not in modes:
        sys.exit('usage: roster_coverage.py S01.csv S19A.csv support|numeric|challenge')
    modes[sys.argv[3]](Path(sys.argv[1]), Path(sys.argv[2]))
