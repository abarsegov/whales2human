"""Replay: python -I -B outside_prefix_check.py DATA_ROOT"""
import sys
import importlib.util
from pathlib import Path
from collections import defaultdict, Counter

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('score', here / 'off-beat' / 'score.py')
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)

def main(root):
    rows, dates, flags = score.load(root)
    score.add_roles(root, rows)
    ivs, _ = score.intervals(rows, dates, flags, score.wearer)
    ev, mem, ts, first = score.pairs(ivs)
    assert len(flags) == 457 and len(ivs) == 1002 and len(first) == 959
    own, outside = defaultdict(list), defaultdict(list)
    for r in rows:
        if r['focal'] == 1:
            own[r['tag']].append(r)
        elif r['focal'] == 0:
            outside[r['tag']].append(r)
    successor = {}
    for group in own.values():
        group.sort(key=lambda r: (r['start'], r['line']))
        for a, b in zip(group, group[1:]):
            successor[a['line']] = b
    counts, doubles = defaultdict(Counter), 0
    U = score.wj.U
    names = ('events', 'onset', 'click1_100ms', 'click2_strict', 'click2_100ms', 'click3_100ms')
    for k in first:
        iv = ivs[int(ev[k])]
        event = successor[iv['line']]
        t = event['start']
        assert event['tag'] == iv['tag'] and score.sec(t) == iv['stop']
        recent = [r for r in outside[iv['tag']] if t-U <= r['start'] < t]
        active = [bool(recent), any(r['clicks'][0] <= t-U//10 for r in recent),
                  any(len(r['clicks']) >= 2 and r['clicks'][1] < t for r in recent),
                  any(len(r['clicks']) >= 2 and r['clicks'][1] <= t-U//10 for r in recent),
                  any(len(r['clicks']) >= 3 and r['clicks'][2] <= t-U//10 for r in recent)]
        assert active[4] <= active[3] <= active[2] <= active[0] and active[3] <= active[1] <= active[0]
        doubles += len(recent) >= 2
        counts[iv['date']]['events'] += 1
        for name, value in zip(names[1:], active):
            counts[iv['date']][name] += value
    assert len(counts) == 14 and doubles == 10
    print('date ' + ' '.join(names))
    for date, c in sorted(counts.items()):
        print(date, *(c[n] for n in names))
    print('TOTAL', *(sum(c[n] for c in counts.values()) for n in names))
    print('events_with_multiple_outside_onsets', doubles)

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python -I -B outside_prefix_check.py DATA_ROOT')
    main(sys.argv[1])
