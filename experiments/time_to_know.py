"""Time available after recognizing the end of a marked coda. See time-to-know-plan.md."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as Q
from io import StringIO
from itertools import accumulate
from math import floor
from pathlib import Path
import runpy
from statistics import mean
import subprocess
import sys
import tempfile
from typing import NamedTuple
from unittest.mock import patch

import numpy as np

REV = 'eca783053cce8613d0dac17fac15ec665eb41aca'
FILES = ['stroke-turnover/audit.py', 'stroke_pause.py', 'stroke-pause.sha256', 'nose-axis/stays.csv']
HALF = Q(1, 2)
check = runpy.run_path(str(Path(__file__).with_name('tk_check.py')))


class Event(NamedTuple):
    day: str
    gap: Q | None
    alien: Q | None
    notice: tuple
    outcomes: tuple


class Sources:
    def __init__(self, root, flat):
        self.root, self.flat = root, flat

    def __truediv__(self, name):
        src = self.root / name
        if not src.exists() and str(name).startswith('S06/') and self.flat is not None:
            return self.flat / Path(name).name
        return src


def reader(repo, root, flat=None):
    log = StringIO()
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(log):
        for name in FILES:
            f = Path(tmp) / name
            f.parent.mkdir(exist_ok=True, parents=True)
            data = subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob',
                                            REV + ':experiments/' + name])
            f.write_bytes(data)
        # The imported reader resolves its manifest relative to its own temporary file.
        sys.modules.pop('stroke_pause', None)
        audit = runpy.run_path(str(Path(tmp) / FILES[0]))
        parent = audit['parent']
        sensors = []
        original = parent.build
        marks = {}

        def capture(root, pins, rows, dates, flags):
            result = original(root, pins, rows, dates, flags)
            marks.update({r['line']: r for r in rows})
            sensors.append({tag: (s['y'], s['up']) for tag, s in result[-1].items()})
            return result

        with patch.object(parent, 'build', capture):
            panels = audit['reconstruct'](Sources(root, flat), audit['calibration']())[:2]
        audit['replay'](*panels)
    pins = [line.split()[1][:8] for line in log.getvalue().splitlines() if line.startswith('labels ')]
    assert pins == ['67e39d8b', '533a8e05'], pins
    return parent, panels, marks, sensors


def measure(data, verbose):
    parent, panels, marks, sensors = data
    check['selftest']()
    stream = defaultdict(list)
    for line, r in marks.items():
        for t in accumulate(r['gaps'], initial=r['start']):
            stream[r['tag']].append((t, line))
    for v in stream.values():
        v.sort()
    records = []
    common = sorted(panels[0].keys() & panels[1].keys())
    for key in common:
        tag, cue, line = key
        if not cue:
            continue
        r = marks[line]
        assert r['tag'] == tag and r['focal'] == 0
        t = r['end']
        assert t == r['start'] + sum(r['gaps'])
        waits, labels = [], []
        for panel, signals in zip(panels, sensors, strict=True):
            case = panel[key]
            assert case['t'] == float(t) and case['date'] == r['tdate']
            signal, up = signals[tag]
            k = floor(t * 10)
            last = floor(10 * (case['Fq'] + case['Pq'] / 2))
            assert k == case['k'] and k < last <= floor((t + 15) * 10)
            hits = up[(k < up) & (up <= last)]
            tick = int(hits[0]) if len(hits) else last
            label = int(len(hits) == 0)
            assert case['Y'] == label
            assert check['resolve'](signal, t) == (case['Pq'], case['Fq'], last, tick, label)
            waits.append(Q(tick, 10) - t)
            labels.append(label)
        gaps = r['gaps']
        gap = max(gaps) if gaps and len(gaps) == r['n'] - 1 and min(gaps) > 0 else None
        other = next((stamp - t for stamp, j in stream[tag] if j != line and stamp >= r['start']), None)
        records.append(Event(r['tdate'], gap, other, tuple(waits), tuple(labels)))
    assert len(records) == 81 and len(common) == 12450
    assert [sum(r.outcomes[j] for r in records) for j in range(2)] == [12, 12]
    if verbose:
        print('matched 67e39d8b 533a8e05, verified clocks', 2 * len(records))
        print('shared cues late-both late-either invalid-gaps', len(records),
              sum(all(r.outcomes) for r in records), sum(any(r.outcomes) for r in records),
              sum(r.gap is None for r in records))
        print('delay from annotated end, n unresolved and n with >=1 s, min/median/max seconds')
        for name, fn in [('original', lambda r: r.notice[0]), ('revised', lambda r: r.notice[1]),
                         ('both', lambda r: min(r.notice))]:
            delays = sorted(map(fn, records))
            print(name, sum(d > 0 for d in delays), sum(d >= 1 for d in delays),
                  *(f'{float(d):.6f}' for d in (delays[0], delays[len(records)//2], delays[-1])))
    return records


def status(r, h, mixed=False):
    assigned = r.gap is not None and r.gap <= h
    clear = assigned and (not mixed or r.alien is None or r.alien > h)
    return [int(assigned), int(clear),
            *(int(clear and delay > h) for delay in (*r.notice, min(r.notice))),
            *(int(clear and delay >= h + 1) for delay in (*r.notice, min(r.notice)))]


def counts(group, h, mixed=False):
    return np.array([status(r, h, mixed) for r in group]).sum(axis=0)


def primary(events):
    print('N no-split clear unresolved(old new both) one-second(old new both)')
    rates = []
    for day in sorted(set(r.day for r in events)):
        group = [r for r in events if r.day == day]
        tally = counts(group, HALF)
        rates.append(tally[-1] / len(group))
        print(day, len(group), *tally)
    tally = counts(events, HALF)
    print('pooled', len(events), *tally)
    by_call, by_day = tally[-1] / len(events), mean(rates)
    print('one-second fractions by call, by date, worst date',
          *(f'{v:.7f}' for v in (by_call, by_day, min(rates))))
    print('support gate', bool(min(by_call, by_day) >= .80 and min(rates) >= .50))


def envelope(events):
    for mixed in (False, True):
        print('combined' if mixed else 'assigned')
        print('seconds no-split clear unresolved(old new both) one-second(old new both)')
        for h in (Q(1, 4), HALF, Q(1), Q(2)):
            print(f'{float(h):.2f}', *counts(events, h, mixed))
        intervals = []
        for r in events:
            if r.gap is None:
                continue
            upper = min(r.notice) - 1
            collision = mixed and r.alien is not None and r.alien <= upper
            intervals.append((r.gap, r.alien if collision else upper, not collision))
        # Endpoints suffice since a success starts at a closed positive left end.
        best = max(counts(events, h, mixed)[-1] for h in set(left for left, _, _ in intervals))
        individual = sum(status(r, r.gap, mixed)[-1] for r in events if r.gap is not None)
        assert best == check['maximum'](intervals)
        assert individual == sum(l < u or (l == u and closed) for l, u, closed in intervals)
        print('one-second ceiling common / individual', best, individual)


def cue_gain(parent, tables, name):
    common = sorted(tables[0].keys() & tables[1].keys())
    print(name, 'shared cue/grid', sum(k[1] for k in common), sum(1-k[1] for k in common))
    for reading, table in zip(('original', 'revised'), tables, strict=True):
        rows = [table[k] for k in common]
        date = np.array([r['date'] for r in rows])
        label = np.array([r['Y'] for r in rows])
        cue = np.array([bool(r['cue']) for r in rows])
        folds = parent.lodo(rows, parent.DEV_DATES)
        scores = []
        for day in parent.DEV_DATES:
            test = date == day
            flag = cue[test]
            if not flag.any():
                assert day not in folds
                continue
            assert set(date) <= set(parent.DEV_DATES)
            forecasts = []
            for has_flag in (False, True):
                matrix = parent.matrix(rows, has_flag)
                a, b = parent.standardize(matrix[~test], matrix[test])
                forecasts.append(parent.predict(parent.ridge_logistic(a, label[~test]), b))
            base, full = forecasts
            gain = (base - label[test]) ** 2 - (full - label[test]) ** 2
            assert abs(gain.mean() - folds[day]['gain']) < 1e-10
            scores.append(gain[flag].mean())
        v = mean(scores)
        if name == 'baseline':
            assert abs(v - {'original': -.0067201050, 'revised': -.0143664989}[reading]) < 1e-8
        print(name, reading, 'days', len(scores), 'late cues', sum(label[cue]), 'gain', f'{v:+.10f}')


def sensitivity(data, repo, root, flat=None):
    _, baseline, _, _ = data
    # Reload only the pinned parent files. No raw data are staged in the repository.
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
        for name in FILES:
            f = Path(tmp) / name
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_bytes(subprocess.check_output(['git', '-C', str(repo), 'cat-file', 'blob',
                                                   REV + ':experiments/' + name]))
        # The imported reader resolves its manifest relative to its own temporary file.
        sys.modules.pop('stroke_pause', None)
        audit = runpy.run_path(str(Path(tmp) / FILES[0]))
        parent = audit['parent']
        with patch.object(parent, 'dup_target', lambda *args, **kw: False):
            revised = audit['reconstruct'](Sources(root, flat), audit['calibration']())[:2]
    for reading, old, new in zip(('original', 'revised'), baseline, revised, strict=True):
        for flag, group in ((1, 'cue'), (0, 'grid')):
            a, b = [{k for k in obj if k[1] == flag} for obj in (old, new)]
            assert all(old[k]['Y'] == new[k]['Y'] and old[k]['t'] == new[k]['t'] for k in a & b)
            print(reading, group, 'old/new added/lost late-old/new', len(a), len(b),
                  len(b-a), len(a-b), sum(old[k]['Y'] for k in a), sum(new[k]['Y'] for k in b))
    c, d = [{k for k in a.keys() & b.keys() if k[1]} for a, b in (baseline, revised)]
    print('shared cues both panels, added, lost', len(c & d), len(d-c), len(c-d))
    cue_gain(parent, baseline, 'baseline')
    cue_gain(parent, revised, 'no-veto')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    stage = int(sys.argv[1])
    assert stage in (0, 1, 2, 3, 4)
    paths = tuple(map(Path, sys.argv[2:]))
    data = reader(*paths)
    if not stage:
        print('TK-01')
    events = measure(data, stage in (0, 1))
    for j in (range(2, 5) if not stage else (stage,)):
        if not stage:
            print(f'\nTK-0{j}')
        if j == 2:
            primary(events)
        elif j == 3:
            envelope(events)
        elif j == 4:
            sensitivity(data, *paths)
