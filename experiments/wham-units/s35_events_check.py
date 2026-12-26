"""Independent consistency checks for the S35 event exports."""
import math
from collections import defaultdict
from s34_check import source

ARMS = ('H-G', 'HR-G', 'D-G', 'P')
VIEWS = ('A', 'B', 'E', 'F')
PANELS = ('Triple', 'Random')
BASES = ('F', 'V')
BANDS = ('Low', 'Mid', 'High')
DEN = 88200
STEP = 2 * 768 * 16000


def check_events(events, parity, rows):
    def integer(row, name):
        return int(row[name])

    def band(m):
        assert 0 <= m <= .9
        return BANDS[0 if m < .3 else 1 if m < .6 else 2]

    sources = {}
    for draw in range(24):
        pos, starts, _, _, marks = source(draw)
        inside = [j for j, p in enumerate(pos) if 32000 <= p < 160000]
        sources[draw] = (pos, starts, marks, inside)

    lists = defaultdict(list)
    for row in events:
        d, p, a, v, b = integer(row, 'draw'), row['panel'], row['arm'], row['view'], row['base']
        assert d in sources and p in PANELS and a in ARMS and v in VIEWS and b in BASES
        lists[d, p, a, v, b].append(row)

    computed = {}
    for d in range(24):
        pos, starts, marks, inside = sources[d]
        for p in PANELS:
            name = 'Exact' if p == 'Triple' else 'IID'
            signs = marks[name]
            for a in ARMS:
                for v in VIEWS:
                    for b in BASES:
                        key = d, p, a, v, b
                        seq = sorted(lists[key], key=lambda x: integer(x, 'index'))
                        matched = {}
                        frames = set()
                        for idx, row in enumerate(seq):
                            assert integer(row, 'index') == idx
                            frame, tick = integer(row, 'frame'), integer(row, 'tick')
                            assert frame not in frames and (not idx or frame > integer(seq[idx-1], 'frame'))
                            frames.add(frame)
                            start = 9000 if v in ('E', 'F') else 16000
                            ticks = [start*DEN+(2*f+1)*768*16000 for f in range(575)]
                            ticks = [t for t in ticks if 32000*DEN <= t < 160000*DEN]
                            assert 0 <= frame < len(ticks) and tick == ticks[frame]
                            candidates = [j for j in inside if abs(tick-pos[j]*DEN) <= STEP]
                            assert len(candidates) <= 1
                            event = integer(row, 'event')
                            sign, other = integer(row, 'sign'), integer(row, 'other')
                            assert sign in (-1, 1) and other in (-1, 1)
                            if candidates:
                                j = candidates[0]
                                assert event == inside.index(j) and j not in matched
                                truth = 1 if signs[j] >= 0 else -1
                                magnitude = abs(float(signs[j]))
                                assert integer(row, 'truth') == truth
                                assert math.isfinite(float(row['magnitude'])) and abs(float(row['magnitude'])-magnitude) <= 1e-9
                                matched[j] = (idx, sign != truth, magnitude)
                            else:
                                assert event == -1 and integer(row, 'truth') == 0 and float(row['magnitude']) == 0
                        computed[key] = (seq, matched)

    summaries = {}
    for row in rows:
        key = (integer(row, 'draw'), row['panel'], row['arm'], row['view'], row['base'], row['band'])
        assert key not in summaries
        summaries[key] = row
    assert len(summaries) == 24*2*4*4*2*3
    for key, (_, matched) in computed.items():
        d, p, _, _, _ = key
        _, _, marks, inside = sources[d]
        z = marks['Exact' if p == 'Triple' else 'IID']
        for b in BANDS:
            row = summaries[key+(b,)]
            vals = [value for value in matched.values() if band(value[2]) == b]
            assert integer(row, 'total') == sum(band(abs(float(z[j]))) == b for j in inside)
            assert integer(row, 'matched') == len(vals)
            assert integer(row, 'errors') == sum(x[1] for x in vals)

    parity_rows = {}
    for row in parity:
        key = (integer(row, 'draw'), row['arm'], row['view'])
        assert key not in parity_rows
        parity_rows[key] = row
    assert len(parity_rows) == 24*4*4
    for d in range(24):
        pos, starts, _, inside = sources[d]
        inside_set = set(inside)
        groups = [(j, j+1, j+2) for j in starts if all(x in inside_set for x in (j, j+1, j+2))]
        for a in ARMS:
            for v in VIEWS:
                row = parity_rows[d, a, v]
                _, match = computed[d, 'Triple', a, v, 'V']
                m = len(match)
                low = sum(x[2] < .3 for x in match.values())
                histogram = [0, 0, 0, 0]
                low_wrong = other_wrong = 0
                expected = 0.0
                for group in groups:
                    if not all(j in match for j in group):
                        continue
                    x = [match[j] for j in group]
                    if not (x[1][0] == x[0][0]+1 and x[2][0] == x[1][0]+1):
                        continue
                    r = sum(y[1] for y in x)
                    histogram[r] += 1
                    low_wrong += sum(y[1] and y[2] >= .3 for y in x) % 2
                    other_wrong += sum(y[1] and y[2] < .3 for y in x) % 2
                    # Hypergeometric: exactly k of the r erroneous positions are corrected.
                    for k in range(r+1):
                        if (r-k) % 2 and 0 <= low-k <= m-r:
                            expected += math.comb(r, k)*math.comb(m-r, low-k)/math.comb(m, low)
                values = dict(matched=m, low=low, groups=len(groups), complete=sum(histogram),
                              wrong=histogram[1]+histogram[3], low_wrong=low_wrong,
                              other_wrong=other_wrong, **{'e'+str(i): x for i, x in enumerate(histogram)})
                for name, value in values.items():
                    assert integer(row, name) == value, (d, a, v, name, value, row[name])
                value = float(row['expected'])
                assert math.isfinite(value) and abs(value-expected) <= 1e-9
    return True

