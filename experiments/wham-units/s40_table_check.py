"""Independently verify S40 paired output tables against the sealed panel files."""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DRAWS = range(24)
POSITIVE = ('Binary', 'M0', 'M2', 'Uniform')
CASES = POSITIVE + ('Random', 'Drift', 'Wave', 'Spin', 'Noise', 'Flip')
ARMS = ('H-G', 'HR-G', 'D-G', 'P')
VIEWS = ('A', 'B', 'E', 'F')
PATHS = ('HH', 'HP', 'PH', 'PP')
TOL = 1536 * 16000


def table(path, key):
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    result = {}
    for row in rows:
        k = tuple(row[name] for name in key)
        if k in result:
            raise ValueError(f'duplicate key in {path.name}: {k}')
        result[k] = row
    return result


def bit(value):
    if value not in ('0', '1'):
        raise ValueError(f'non-binary value: {value!r}')
    return value == '1'


def compare(a, b):
    return {'projected': len(a), 'intact': len(b), 'both': len(a & b),
            'lost': len(a - b), 'gained': len(b - a),
            'neither': 24 - len(a | b)}


def check_table(name, expected, key):
    actual = table(ROOT / name, key)
    if set(actual) != set(expected):
        raise ValueError(f'{name}: key mismatch: missing {set(expected)-set(actual)}, extra {set(actual)-set(expected)}')
    for k, values in expected.items():
        for field, value in values.items():
            if int(actual[k][field]) != value:
                raise ValueError(f'{name}: {k} {field}: {actual[k][field]} != {value}')


def load_tracks(directory):
    with np.load(directory / 's40-tracks.npz', allow_pickle=False) as data:
        arrays = {name: data[name] for name in ('draw', 'case', 'view', 'arms', 'ticks', 'pred', 'keep')}
    keys = [(str(int(d)), str(c), str(v)) for d, c, v in
            zip(arrays['draw'], arrays['case'], arrays['view'])]
    index = {k: i for i, k in enumerate(keys)}
    if len(index) != len(keys) or set(index) != {(str(d), c, v) for d in DRAWS for c in CASES for v in VIEWS}:
        raise ValueError(f'{directory.name}: invalid track keys')
    arrays['index'] = index
    return arrays


def main():
    projected_dir = ROOT / 's40-projected'
    directories = (projected_dir, ROOT / 's40-intact')
    sys.path.insert(0, str(projected_dir))
    from s40_replay import source

    results = [table(p / 's40-results.csv', ('draw', 'case', 'arm', 'view')) for p in directories]
    prefixes = [table(p / 's40-prefix-views.csv', ('draw', 'case', 'path', 'view')) for p in directories]
    truths = [table(p / 's40-truth.csv', ('draw', 'case', 'region')) for p in directories]
    tracks = [load_tracks(p) for p in directories]

    transfer_expected = {}
    for case in CASES:
        for arm in ARMS + ('Oracle',):
            hits = []
            for rows in results:
                hit = set()
                for draw in DRAWS:
                    views = ('O',) if arm == 'Oracle' else VIEWS
                    field = 'detected' if case in POSITIVE else 'transfer'
                    flags = [bit(rows[str(draw), case, arm, view][field]) for view in views]
                    if (all(flags) if case in POSITIVE else any(flags)):
                        hit.add(draw)
                hits.append(hit)
            transfer_expected[case, arm] = compare(*hits)
    check_table('s40-transfers.csv', transfer_expected, ('case', 'arm'))

    prefix_expected = {}
    for case in POSITIVE:
        for path in PATHS:
            hits = []
            for rows in prefixes:
                hit = set()
                for draw in DRAWS:
                    if all(bit(rows[str(draw), case, path, view]['prefix_fit']) for view in VIEWS):
                        hit.add(draw)
                hits.append(hit)
            prefix_expected[case, path] = compare(*hits)
    check_table('s40-prefix.csv', prefix_expected, ('case', 'arm'))

    fields = ('marks', 'wrong_both', 'new_wrong', 'new_correct', 'correct_both',
              'changed_draws', 'more_draws', 'equal_draws', 'fewer_draws')
    fixed = {(case, arm, band): dict.fromkeys(fields, 0) for case in POSITIVE
             for arm in ('H-G', 'P') for band in ('weak', 'strong', 'all')}
    for draw in DRAWS:
        centers, _, _, levels = source(int(draw))
        inside = (centers >= 32000) & (centers < 160000)
        for case in POSITIVE:
            true_rows = [truth[str(draw), case, 'Prefix'] for truth in truths]
            samples = [np.array([int(x) for x in row['samples'].split()], dtype=np.int64) for row in true_rows]
            signs = [np.array([int(x) for x in row['signs'].split()], dtype=int) for row in true_rows]
            if not np.array_equal(samples[0], samples[1]) or not np.array_equal(signs[0], signs[1]):
                raise ValueError(f'truth mismatch: {draw} {case}')
            magnitude = np.abs(np.asarray(levels[case])[inside])
            if not np.array_equal(samples[0], centers[inside]) or len(signs[0]) != len(magnitude):
                raise ValueError(f'source/truth mismatch: {draw} {case}')
            if not np.array_equal(signs[0], np.sign(np.asarray(levels[case])[inside])):
                raise ValueError(f'source signs mismatch: {draw} {case}')
            errors = {(arm, band): [0, 0] for arm in ('H-G', 'P') for band in ('weak', 'strong', 'all')}
            changed = {(arm, band): False for arm, band in errors}
            for view in VIEWS:
                key = (str(draw), case, view)
                indices = [t['index'][key] for t in tracks]
                tick0 = tracks[0]['ticks'][VIEWS.index(view)]
                tick1 = tracks[1]['ticks'][VIEWS.index(view)]
                if not np.array_equal(tick0, tick1):
                    raise ValueError(f'frame clock mismatch: {key}')
                hg_index = list(tracks[0]['arms']).index('H-G')
                selected = np.flatnonzero(tracks[0]['keep'][indices[0], hg_index])
                links = np.abs(tick0[selected, None] - samples[0][None, :] * 88200) <= TOL
                if np.any(links.sum(axis=0) > 1) or np.any(links.sum(axis=1) > 1):
                    raise ValueError(f'ambiguous matching: {key}')
                for selected_pos, event in zip(*np.where(links)):
                    frame = selected[selected_pos]
                    band = 'weak' if magnitude[event] < .30 else 'strong'
                    for arm in ('H-G', 'P'):
                        wrong = []
                        for t, idx in zip(tracks, indices):
                            arm_index = list(t['arms']).index(arm)
                            predicted = 1 if t['pred'][idx, arm_index, frame, 1] >= 0 else -1
                            wrong.append(predicted != signs[0][event])
                        category = ('wrong_both' if wrong[0] and wrong[1] else
                                    'new_wrong' if wrong[1] else
                                    'new_correct' if wrong[0] else 'correct_both')
                        for label in (band, 'all'):
                            row = fixed[case, arm, label]
                            row['marks'] += 1
                            row[category] += 1
                            errors[arm, label][0] += int(wrong[0])
                            errors[arm, label][1] += int(wrong[1])
                            changed[arm, label] |= wrong[0] != wrong[1]
            for (arm, band), (before, after) in errors.items():
                row = fixed[case, arm, band]
                row['changed_draws'] += int(changed[arm, band])
                row['more_draws' if after > before else 'fewer_draws' if after < before else 'equal_draws'] += 1
    check_table('s40-fixed.csv', fixed, ('case', 'arm', 'band'))
    print('PASS: transfers, prefix, and fixed-frame tables independently verified.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'FAIL: {type(exc).__name__}: {exc}')
        sys.exit(1)
