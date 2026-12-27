"""Post-lock synthetic seam handoff diagnostic; no model scoring."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RATE_DEN = 88200
TOL = 1536 * 16000  # ticks: one 16 kHz sample is 88200 ticks
SEAM = 160000 * RATE_DEN
END_BRIDGE = 192000 * RATE_DEN
NEAR = 2560 * RATE_DEN  # 160 ms
VIEWS = ('A', 'B', 'E', 'F')
ARMS = ('H-G', 'HR-G', 'A-G', 'P')
METRICS = ('same', 'removed', 'removed_same', 'removed_distinct',
           'removed_unassigned', 'missed_same', 'distinct_retained_near')


def drop_rule(prefix, continuation):
    if not prefix or not continuation:
        return 0
    return int(SEAM <= continuation[0] < END_BRIDGE
               and 0 <= continuation[0] - prefix[-1] <= 2 * TOL)


def match(t, centers):
    found = [i for i, c in enumerate(centers) if abs(t - c) <= TOL]
    if len(found) > 1:
        raise ValueError('ambiguous latent assignment')
    return found[0] if found else None


def classify(prefix, continuation, centers):
    drop = drop_rule(prefix, continuation)
    if not prefix or not continuation:
        return drop, {k: 0 for k in METRICS}
    left, right = prefix[-1], continuation[0]
    a, b = match(left, centers), match(right, centers)
    same = a is not None and a == b
    distinct = a is not None and b is not None and a != b
    vals = dict(same=int(same), removed=drop,
                removed_same=int(drop and same),
                removed_distinct=int(drop and distinct),
                removed_unassigned=int(drop and not same and not distinct),
                missed_same=int(same and not drop),
                distinct_retained_near=int(not drop and distinct and
                    abs(left - SEAM) <= NEAR and abs(right - SEAM) <= NEAR))
    return drop, vals


def toy():
    assert drop_rule([], [SEAM]) == 0 and drop_rule([SEAM - 1], []) == 0
    assert drop_rule([SEAM - TOL], [SEAM + TOL]) == 1
    assert drop_rule([SEAM - TOL], [SEAM + TOL + 1]) == 0
    assert drop_rule([SEAM - 1], [END_BRIDGE]) == 0
    # Adjacent centers 80 ms apart, each shifted toward the other.
    centers = [SEAM - 640 * RATE_DEN, SEAM + 640 * RATE_DEN]
    _, distinct = classify([centers[0] + TOL], [centers[1] - TOL], centers)
    assert distinct['distinct_retained_near'] == 1 and distinct['removed'] == 0
    _, same = classify([SEAM - TOL], [SEAM + TOL], [SEAM])
    assert same['same'] == same['removed_same'] == 1
    print('PASS empty sides, exact threshold, one tick above, distinct and same centers')


def read_csv(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def keyed(rows, fields):
    result = {tuple(r[x] for x in fields): r for r in rows}
    if len(result) != len(rows):
        raise ValueError('duplicate keys: ' + ', '.join(fields))
    return result


def main(tag):
    import numpy as np
    sys.path.insert(0, str(ROOT))
    from s41_replay import source

    forecasts = read_csv(ROOT / ('s41-'+tag+'forecasts.csv'))
    continuations = keyed(read_csv(ROOT / ('s41-'+tag+'continuation.csv')),
                          ('draw', 'case', 'receiver'))
    fkeys = keyed(forecasts, ('draw', 'case', 'view', 'arm'))
    if len(fkeys) != 3840:
        raise ValueError('expected 3840 distinct forecasts')
    with np.load(ROOT / 's41-tracks.npz', allow_pickle=False) as z:
        tracks = {(str(d), str(c), str(v)): i for i, (d, c, v) in
                  enumerate(zip(z['draw'], z['case'], z['view']))}
        if len(tracks) != len(z['draw']):
            raise ValueError('duplicate tracks')
        ticks, keep = z['ticks'].copy(), z['keep'].copy()
        arms = list(map(str, z['arms']))
    if set(arms) != set(ARMS):
        raise ValueError('unexpected arms')
    centers_by_draw = {}
    totals = defaultdict(lambda: {k: [] for k in METRICS})
    errors = []
    for r in forecasts:
        d, case, view, arm = (r[k] for k in ('draw', 'case', 'view', 'arm'))
        receiver = 'A' if view in ('A', 'E') else 'B'
        if r['receiver'] != receiver:
            raise ValueError('receiver mismatch')
        ix = tracks[d, case, view]
        vi, ai = VIEWS.index(view), arms.index(arm)
        prefix = [int(t) for t in ticks[vi][keep[ix, ai].astype(bool)]]
        cont = [int(s) * RATE_DEN for s in continuations[d, case, receiver]['samples'].split()]
        if any(t >= SEAM for t in prefix) or any(t < SEAM for t in cont):
            raise ValueError('detection on wrong side of seam')
        if prefix != sorted(prefix) or cont != sorted(cont):
            raise ValueError('unsorted detections')
        if d not in centers_by_draw:
            centers_by_draw[d] = [int(x) * RATE_DEN for x in source(int(d))[0]]
        centers = [] if case == 'Noise' else centers_by_draw[d]
        drop, values = classify(prefix, cont, centers)
        expected_bridge = sum(t < END_BRIDGE for t in cont) - drop
        if int(r['drop']) != drop or int(r['bridge']) != expected_bridge:
            errors.append((d, case, view, arm))
        group = totals[arm, case]
        for metric, value in values.items():
            if value:
                group[metric].append(int(d))
    if errors:
        raise ValueError('drop/bridge mismatches: ' + repr(errors))
    output = []
    for arm, case in sorted(totals):
        row = {'arm': arm, 'case': case}
        for metric in METRICS:
            draws = totals[arm, case][metric]
            row[metric] = str(len(draws))
            row[metric + '_draws'] = ' '.join(map(str, sorted(set(draws))))
            row[metric + '_unique_draws'] = str(len(set(draws)))
        output.append(row)
    path = ROOT / ('s41-'+tag+'handoff.csv')
    if path.exists():
        if read_csv(path) != output:
            raise ValueError('existing handoff differs')
    else:
        with path.open('x', encoding='utf8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(output[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(output)
    print('Continuation detector', 'P' if tag else 'A')
    for arm in ('H-G', 'A-G', 'P'):
        sums = {m: sum(len(v[m]) for (a, _), v in totals.items() if a == arm) for m in METRICS}
        draws = sorted({d for (a, _), v in totals.items() if a == arm for d in v['same']})
        print(arm, sums, 'same-pair draws', draws)
    print('Rule mismatches: 0. Verified rows:', len(forecasts))


if __name__ == '__main__':
    if sys.argv[1:] == ['--toy']:
        toy()
    elif len(sys.argv) == 1:
        main('')
        main('known-')
    else:
        raise SystemExit('usage: s41_handoff.py [--toy]')
