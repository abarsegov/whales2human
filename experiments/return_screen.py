"""RS-04. Identify the published T-1647 screen, without changing it."""
from collections import Counter
import inspect
from itertools import pairwise
from pathlib import Path
import runpy
from statistics import median
import sys

import xlrd


def observed(fn, job):
    lines, start = inspect.getsourcelines(fn)
    line, = [i+start for i, s in enumerate(lines) if 'out.append(dict(rec=' in s]
    gate = {}
    values = {}

    def listen(frame, event, arg):
        if frame.f_code is not fn.__code__:
            return None
        if event == 'line' and frame.f_lineno == line:
            v = frame.f_locals
            if v['s'][v['i']] >= 0:
                gate[tuple(v['c'])] = (bool(v['shadow']), bool(v['echo']),
                                       int(v['run']), bool(v['d'].max()/v['d'].min() < 1.35))
        if event == 'return':
            v = frame.f_locals
            for k in ('t', 'lv', 'C', 'top'):
                values[k] = v[k]
        return listen

    saved = sys.gettrace()
    try:
        sys.settrace(listen)
        result = fn(job)
    finally:
        sys.settrace(saved)
    return result, gate, values


def diagnostic(parent, data, bank):
    replay = runpy.run_path(str(Path(__file__).with_name('return_search.py')))
    fn, book, weights = replay['setup'](parent, data, bank)
    name = "sw143a_Coda_5"
    path = data/"S04"/(name+".flac")
    sheet = path.with_suffix(".xls")
    job = (str(path), False, book, weights['143'])
    result, gate, raw = observed(fn, job)
    assert result[0] == name and not result[1] and len(result[3]) == 15
    candidate, = [x for x in result[4] if x['score'] >= 0]
    assert candidate['screened'] and len(gate) == 1
    (_, a, b, closed), = replay['intervals'](sheet, [(8, None)])
    assert replay['inside']([candidate['t0']], a, b, closed) == 1
    assert candidate == next(x for x in fn(job)[4] if x['score'] >= 0)

    # Re-read the native rows and recompute all tests with scalar arithmetic.
    sh = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    calls = {}
    for i in range(1, sh.nrows):
        marks = sorted(x for x in sh.row_values(i)[4:] if isinstance(x, float) and x > 0)
        if len(marks) >= 2:
            calls[i+1] = marks
    t, level = list(map(float, raw['t'])), list(map(float, raw['lv']))
    ix = tuple(map(int, candidate['clicks']))
    times = [t[i] for i in ix]
    center = median(level[i] for i in ix)
    gaps = [v-u for u, v in pairwise(times)]
    typical = median(gaps)

    near = []
    for x in times:
        distance, row = min((abs(z-x), j) for j, seq in calls.items() for z in seq)
        if distance < .030:
            near.append(row)
    shadow = 5*len(near) >= 3*len(ix)

    def earlier(seq):
        return (len(seq) == len(times) and .005 < times[0]-seq[0] < 4
                and all(abs((v-u)-g) < .003 for (u, v), g in zip(pairwise(seq), gaps)))

    listed = sum(earlier(v) for v in calls.values())
    trials = [raw['C'][j] for j in raw['top']]
    louder = sum(earlier([t[i] for i in seq]) and median(level[i] for i in seq) > center
                 for seq in trials)
    echo = bool(listed or louder)
    neighbors = [x for i, x in enumerate(t) if i not in ix and times[0]-2.5 < x < times[-1]+2.5
                 and abs(level[i]-center) < 6]
    positions = [times[0]-j*typical for j in (1, 2)]+[times[-1]+j*typical for j in (1, 2)]
    filled = sum(any(abs(x-y) < .1*typical for x in neighbors) for y in positions)
    regular = max(gaps)/min(gaps) < 1.35
    assert gate[ix] == (shadow, echo, filled, regular)
    assert shadow or echo or (regular and filled >= 3)
    print("RS-04 one screened candidate in window, instrumented and original agree")
    print("marks", len(ix), "within-30ms", len(near), "shadow", shadow)
    if shadow:
        by_time = Counter('cue' if j == 8 else 'earlier' if calls[j][0] < calls[8][0]
                          else 'later' for j in near)
        print("nearest cue earlier later distinct-rows",
              *(by_time[k] for k in ('cue', 'earlier', 'later')), len(set(near)))
    print("earlier listed", listed, "earlier louder", louder, "echo", echo)
    print("filled", filled, "of 4, regular", regular, "continuation", regular and filled >= 3)
    print("independent gate arithmetic pass")


if __name__ == '__main__':
    diagnostic(*map(Path, sys.argv[1:4]))
