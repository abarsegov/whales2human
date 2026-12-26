"""Conditional timing audit for T-3430. See stagger-phase.md."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_EVEN
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import runpy
from statistics import fmean, median
import subprocess
import sys
import tempfile

import xlrd

REV = '18f3e0b9ec529dee0f482f867d4d80523f8b2943'
PINS = {'inputs.tsv': '170b4351b10304ada3a259505e4f1d951256217dba860e99592b8a73b8705c82',
        'duet.py': 'ba32fde235c26c09b9a50076a8106181f8706fb47341d352945a5baa692759fe'}
DEV = set('sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split())
LATER = set('sw091b sw097a sw100b sw115b sw133b sw134a'.split())
LOW, HIGH = 500001, 1500000
GUARD, LIMIT = 600000, 8600000


def blob(root, filename):
    code = subprocess.check_output(['git', '-C', str(root), 'cat-file', 'blob',
                                    REV + ':experiments/duet/' + filename])
    if sha256(code).hexdigest() != PINS[filename]:
        raise ValueError('wrong parent input')
    return code


def us(value):
    return int((Decimal(str(value))*1000000).to_integral_value(rounding=ROUND_HALF_EVEN))


@dataclass(frozen=True)
class Mark:
    rec: str
    i: int
    t: int
    who: int
    g: tuple
    dur: int


@dataclass
class Record:
    a: Mark
    b: Mark
    future: tuple
    disjoint: bool


def read(root, s01, s19a, may):
    files = {}
    for line in blob(root, 'inputs.tsv').decode().splitlines():
        pin, name, _ = line.split('\t')
        path = {'dialogues.csv': s01, 'retag.csv': s19a}.get(name, may / Path(name).name)
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError('input version mismatch for ' + name)
        files[name] = path
    assert len(files) == 14
    clips = defaultdict(list)
    with s01.open(encoding='utf-8-sig', newline='') as f:
        for j, row in enumerate(csv.DictReader(f), 2):
            rec = row['REC']
            if rec[:6] not in DEV | LATER:
                continue
            gaps = tuple(us(row.get('ICI%d' % k) or 0) for k in range(1, int(row['nClicks'])))
            duration = sum(gaps) if all(v > 0 for v in gaps) else us(row['Duration'])
            clips[rec].append(Mark(rec, j, us(row['TsTo']), int(row['Whale']), gaps, duration))
    for name, path in sorted(files.items()):
        if not name.endswith('.xls'):
            continue
        book = xlrd.open_workbook(str(path))
        sheet = book.sheet_by_index(0)
        for j in range(1, sheet.nrows):
            raw = sheet.row_values(j)
            ts = sorted(us(x) for x in raw[4:] if x != '')
            assert raw[0] == len(ts) and raw[1] in (0, 1)
            gaps = tuple(y - x for x, y in pairwise(ts))
            clips[path.stem].append(Mark(path.stem, j+1, ts[0], int(raw[1]), gaps, ts[-1]-ts[0]))
    return {k: sorted(v, key=lambda m: (m.t, m.i)) for k, v in sorted(clips.items())}


def later_clicks(c):
    t = c.t
    for gap in c.g:
        if gap <= 0:
            return
        t += gap
        yield t


def opportunities(clips):
    panels = {'dev': [], 'later': [], 'may': []}
    for rec, seq in clips.items():
        panel = 'dev' if rec[:6] in DEV else 'later' if rec[:6] in LATER else 'may'
        reserved = -1
        multiplicity = Counter(m.t for m in seq)
        for i, (a, b) in enumerate(pairwise(seq)):
            lag = b.t - a.t
            if not 20000 < lag <= HIGH or a.who == b.who:
                continue
            if any(multiplicity[c.t] > 1 or not c.g or not 20000 <= c.g[0] <= GUARD for c in (a, b)):
                continue
            stop = b.t + GUARD
            nxt = tuple(next((v for v in seq[i+2:] if v.who == c.who and v.t <= b.t+LIMIT),
                             None) for c in (a, b))
            if any(v is not None and v.t <= stop for v in nxt):
                continue
            if any(c.t <= click <= stop for c in (a, b) for prev in seq[:i] if prev.who == c.who
                   for click in later_clicks(prev)):
                continue
            free = a.t > reserved
            if free:
                reserved = b.t + LIMIT
            if lag >= LOW:
                panels[panel].append(Record(a, b, nxt, free))
    return panels


def observed(r):
    x, y = r.future
    return r.b.t - r.a.t, abs(y.t - x.t)


def by_day(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.a.rec[:6]].append(r)
    return groups


def replay(panels, show):
    expected = {
        'dev': ((221, 51, 41, 20), 112, (638.214, 655.550, 664.159), 101),
        'later': ((44, 12, 2, 3), 31, (523.598, 427.311, 541.282), 30),
        'may': ((22, 4, 2, 2), 10, (926.259, 1133.683, 969.675), 13),
    }
    both = {k: [r for r in rs if None not in r.future] for k, rs in panels.items()}
    for k, allrows in panels.items():
        cnt = Counter((x is not None, y is not None) for x, y in (r.future for r in allrows))
        support = tuple(cnt[u, v] for u, v in ((1, 1), (1, 0), (0, 1), (0, 0)))
        rows = both[k]
        narrower = sum(observed(r)[1] < observed(r)[0] for r in rows)
        disjoint = sum(r.disjoint for r in rows)
        losses = []
        for tag, day in by_day(rows).items():
            center = median(observed(r)[1] for r in both['dev'] if r.a.rec[:6] != tag)
            losses.append([fmean(abs(g-hat) for d, g in map(observed, day)
                                 for hat in [fn(d)]) / 1000
                           for fn in (lambda d: d, lambda d: d/2, lambda d: center)])
        scores = tuple(round(fmean(col), 3) for col in zip(*losses))
        if show:
            print(k, 'both/A/B/neither', *support, 'narrow', narrower, 'bounds', narrower,
                  narrower+len(allrows)-len(rows), 'of', len(allrows), 'disjoint', disjoint,
                  'keep/half/typical ms', *scores)
        assert (support, narrower, scores, disjoint) == expected[k], k
    return both


def span(r, seq, mover):
    """All delays keeping the pair adjacent, eligible and complete, in integer us."""
    a, b = r.a, r.b
    period = r.future[0].t - a.t
    # The original next A must remain in (B+guard,B+limit].
    # B's own return and prior clicks move with B relative to the cutoff.
    lo = max(LOW, period - LIMIT)
    hi = min(HIGH, period - GUARD - 1)
    for c in seq:
        if c.who == b.who and c.t < b.t:
            # B's predecessor must stay strictly before A.
            hi = min(hi, b.t - c.t - 1)
        elif c.who == a.who and c.t < a.t:
            # Earlier A codas may only block once a later click becomes visible.
            for t in later_clicks(c):
                if t >= a.t:
                    hi = min(hi, t - a.t - GUARD - 1)
                    break
        elif c.who not in (a.who, b.who):
            if mover == 'B' and c.t > b.t:
                hi = min(hi, c.t - a.t - 1)
            if mover == 'A' and c.t < a.t:
                hi = min(hi, b.t - c.t - 1)
    assert mover in ('A', 'B') and lo <= b.t - a.t <= hi
    return lo, hi


def doubled(z, d):
    g = abs(d - z)
    return 2 * abs(g - d) - abs(2 * g - d)


def integrate(z, lo, hi):
    """Exact narrow count and sum of twice the half-vs-keep saving."""
    narrow = max(0, hi - max(lo, z//2 + 1) + 1) if z > 0 else 0
    # Breaks from |d-z|, g=d, and 2g=d. Split after the smaller grid point.
    cuts = {lo, hi+1}
    for m in (z, z//2, (2*z)//3, 2*z):
        if lo <= m < hi:
            cuts.add(m + 1)
    total = sum((b-a)*(doubled(z, a) + doubled(z, b-1)) for a, b in pairwise(sorted(cuts)))
    assert total % 2 == 0
    return narrow, total // 2


def phase(r, seq, mover):
    d, g = observed(r)
    a, b = r.future
    z = (a.t - r.a.t) - (b.t - r.b.t)
    assert g == abs(d-z)
    lo, hi = span(r, seq, mover)
    n = hi - lo + 1
    narrow, twice = integrate(z, lo, hi)
    band, _ = integrate(z, LOW, HIGH)
    assert (narrow != 0 or g >= d) and (narrow != n or g < d)
    return (doubled(z, d) / 2000, twice / n / 2000, int(g < d), narrow/n,
            int(narrow == n), int(narrow == 0), int(band == HIGH-LOW+1), n)


def report(clips, both, mover, disjoint):
    print('moving', mover, 'fixed non-overlap subset', disjoint)
    for k, rs in both.items():
        days = by_day([r for r in rs if r.disjoint or not disjoint])
        raw, means = [], []
        for day, group in sorted(days.items()):
            vals = [phase(r, clips[r.a.rec], mover) for r in group]
            raw.extend(vals)
            means.append(tuple(map(fmean, zip(*vals))))
            a, b, c, d = means[-1][:4]
            print(k, day, len(group), 'observed-minus-uniform ms, proportion', f'{a-b:.6f}', f'{c-d:.6f}')
        obs, avg, frac, expected = tuple(map(fmean, zip(*means)))[:4]
        omit = [fmean(m[0]-m[1] for m in means[:i]+means[i+1:]) for i in range(len(means))]
        always = sum(r[4] for r in raw)
        never = sum(r[5] for r in raw)
        band = sum(r[6] for r in raw)
        sizes = [r[7] for r in raw]
        print(k, 'n/narrow/always/sometimes/never/always-band', len(raw), sum(r[2] for r in raw),
              always, len(raw)-always-never, never, band, 'eligible grid min/median/max',
              min(sizes), median(sizes), max(sizes))
        print(k, 'saving ms obs/uniform/difference, omit range',
              ' '.join('%.6f' % x for x in (obs, avg, obs-avg, min(omit), max(omit))))
        print(k, 'narrow obs/uniform/difference',
              ' '.join('%.6f' % x for x in (frac, expected, frac-expected)))


def verify(repo, clips, panels):
    # Match every original key, including incomplete returns and disjoint membership.
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / 'duet.py'
        src.write_bytes(blob(repo, 'duet.py'))
        parent = runpy.run_path(str(src))
    original = {rec: [parent['Call'](m.rec, m.i, m.t, m.who, m.g, m.dur) for m in seq]
                for rec, seq in clips.items()}
    matched = []
    for disjoint in (False, True):
        def identity(r):
            return r.a.rec, r.a.i, r.b.i, tuple(x.i if x else None for x in r.future)

        actual = [identity(r) for rows in panels.values() for r in rows if not disjoint or r.disjoint]
        refs = [r for r in parent['build'](list(original.values()), space=disjoint)
                if LOW <= r.b.t-r.a.t <= HIGH]
        assert Counter(actual) == Counter(map(identity, refs))
        print('parent keys matched', len(actual), 'nonoverlap', disjoint)
        if not disjoint:
            matched = [(c, original[c.a.rec]) for c in refs if c.complete]
    assert len(matched) == 287
    check = runpy.run_path(str(Path(__file__).with_name('phase_checks.py')))['verify']
    print('literal checks', check(parent, matched, span, integrate))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('assertions required')
    stage, repo, source, retagged, sheets = sys.argv[1:]
    clips = read(Path(repo), Path(source), Path(retagged), Path(sheets))
    panels = opportunities(clips)
    both = replay(panels, stage == '1')
    if stage == '2':
        report(clips, both, 'B', False)
    elif stage == '3':
        report(clips, both, 'A', False)
        report(clips, both, 'B', True)
    elif stage == '4':
        verify(repo, clips, panels)
    elif stage != '1':
        raise ValueError(stage)
