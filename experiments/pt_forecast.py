"""PT-02 to PT-05. All models and role conventions frozen before this transfer."""
from collections import defaultdict
from dataclasses import dataclass
from math import log2
from pathlib import Path
from statistics import mean
import sys

from pt_read import inventory
from pulse_model import Model


@dataclass
class Scored:
    day: int
    file: int
    tick: int
    label: int
    forecast: dict


def replay(s, phase=0, delay=0, modes=('A','B','C1'), at=None, stop=None):
    # Coordinate shift for a partial first bin. No partial bin is scored.
    origin = phase - 32 if phase else 0
    count = (s.frames - origin*60) // (60*32)
    bins = defaultdict(list)
    for ms, bit in s.points:
        if bit == 0:
            if delay is None:
                continue
            ms += delay
        t = ms - origin
        if stop is None or t < stop*32:
            bins[t//32].append((t, bit))
    states = {m: Model(m) for m in modes}
    out = {}
    last = [-1000000, -1000000]
    for tick in range(count if stop is None else stop+1):
        recent = tick - max(last) <= 32
        if not recent and tick not in bins:
            continue
        selected = tick*32 + origin >= 0 and (
            tick in at if at is not None else tick - last[1] <= 12 and tick - last[0] <= 4)
        if selected:
            assert recent and tick - last[1] <= 12
        probs = {m: model.probabilities(tick)[1] for m, model in states.items()}
        if stop == tick:
            assert selected
            return probs
        marks = sorted(bins.get(tick, ()))
        if selected:
            out[tick] = Scored(s.day, s.index, tick, int(any(b for _, b in marks)), probs)
        for _, bit in marks:
            last[bit] = tick
        for model in states.values():
            model.observe(tick, marks)
    if at is not None:
        assert set(out) == set(at)
    return out


def loss(r, mode):
    p = r.forecast[mode] / 4096
    return -log2(p if r.label else 1-p), (p-r.label)**2


def gain(rows, base='B'):
    return tuple(mean(loss(r, base)[i]-loss(r, 'C1')[i] for r in rows) for i in range(2))


def date_average(rows, base='B'):
    each = [[r for r in rows if r.day == d] for d in (20, 23)]
    if not all(each):
        return None
    return tuple(mean(v) for v in zip(*(gain(part, base) for part in each)))


def fmt(x):
    return 'NA' if x is None else ' '.join(f'{a:+.8f}' for a in x)


def collect(streams, phase=0):
    return [r for s in streams for r in replay(s, phase).values()]


def report(rows, detail=False):
    print('day bins positives positive-files | log gain B-C1 and Brier gain B-C1')
    enough = True
    for d in (20, 23, 'all'):
        group = [r for r in rows if d == 'all' or r.day == d]
        pos = [r for r in group if r.label]
        files = len({r.file for r in pos})
        enough &= len(group) >= 20 and len(pos) >= 3 and files >= 2
        print(d, len(group), len(pos), files, fmt(gain(group) if group else None))
        if detail and group:
            for mode in ('A','B','C1'):
                print('  mean losses', mode, fmt([mean(loss(r, mode)[i] for r in group) for i in range(2)]))
            for z in (1, 0):
                part = [r for r in group if r.label == z]
                print('  label', z, 'n', len(part), 'gain', fmt(gain(part) if part else None))
    print('equal date', fmt(date_average(rows)), 'support', bool(enough))


def primary(core):
    rows = collect(core)
    report(rows, True)
    print('file bins positives | within-file gains | equal date after omission')
    for s in core:
        own = [r for r in rows if r.file == s.index]
        rest = [r for r in rows if r.file != s.index]
        print(s.index, len(own), sum(r.label for r in own), fmt(gain(own) if own else None),
              fmt(date_average(rest)))


def controls(core):
    delays = (256, 512, 1024, 2048, None)
    rows, tests = [], 0
    for s in core:
        actual = replay(s)
        times = sorted(actual)
        if not times:
            continue
        check = sorted({times[round(k*(len(times)-1)/4)] for k in range(5)})
        for tick in check:
            assert replay(s, stop=tick) == actual[tick].forecast
            tests += 1
        for lag in delays:
            sham = replay(s, delay=lag, modes=('C1',), at=actual)
            for tick, r in actual.items():
                assert sham[tick].label == r.label
                r.forecast[lag] = sham[tick].forecast['C1']
        rows.extend(actual.values())
    print('identical predictions without current and later marks:', tests)
    print('same decisions', len(rows), 'labels', sum(r.label for r in rows))
    print('with real timing minus delayed or absent nonfocal stream, positive favours observed')
    for lag in delays:
        print(lag, 'equal date', fmt(date_average(rows, lag)),
              'days', *(fmt(gain([r for r in rows if r.day == d], lag)) for d in (20, 23)))


def challenges(streams, core):
    for phase in (8, 16, 24):
        print('shift', phase)
        report(collect(core, phase))
    names = {s.index: s.name for s in core}
    assert names[7] == 'sw140b_Coda_13' and names[11] == 'sw140b_Coda_25'
    print('remove 7 and 11')
    report(collect([s for s in core if s.index not in (7, 11)]))
    print('quarantine only')
    report(collect([s for s in streams if s.panel == 'disputed']))


def packets(core):
    from pulse_encode import encode
    from pulse_decode import decode
    from pulse_score import CHARGE
    totals = defaultdict(lambda: [0, 0])
    for s in core:
        first = s.points[0][0]
        events = [(t-first, c) for t, c in s.points]
        for j, m in enumerate(('B', 'C1')):
            packet = encode(events, m)
            assert decode(packet, m) == events
            totals[s.day][j] += 4 + len(packet)
    for day, (b, c) in sorted(totals.items()):
        print('day bytes B C1 saving, no block count', day, b, c, b-c)
    b, c = (sum(sizes)+4 for sizes in zip(*totals.values()))
    assert CHARGE % 8 == 0
    print('series pulses', len(core), sum(len(s.points) for s in core))
    print('linked block B C1 saving', b, c, b-c)
    print('with both descriptions and one selector C1 saving', c + CHARGE//8 + 1, b-c-CHARGE//8-1)


if __name__ == '__main__':
    streams = inventory(Path(sys.argv[1]))
    core = [s for s in streams if s.panel == 'core']
    mode = sys.argv[2]
    if mode == 'main':
        primary(core)
    elif mode == 'controls':
        controls(core)
    elif mode == 'challenges':
        challenges(streams, core)
    elif mode == 'packets':
        packets(core)
    else:
        raise ValueError(mode)
