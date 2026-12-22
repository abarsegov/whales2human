"""Independent native-index recount; emits only aggregate counts and effects."""
import csv
import hashlib
import itertools
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

OFFSETS = {'sw14_119': {'a': 0, 'b': 1870.17}, 'sw15_061': {'b': 0, 'c': 3833.84},
           'sw15_078': {'a': 0, 'b': 1224.22, 'c': 2466.84},
           'sw15_090': {'a': 0, 'b': 1449.72}, 'sw15_091': {'a': 0, 'b': 2011.47}}
SKIPS = {'sw15_091a': (6432, 11.23), 'sw15_078c': (16346, 12.0)}


def clock(tag, t):
    threshold, length = SKIPS.get(tag, (float('inf'), 0))
    return t + (length if t > threshold else 0) + OFFSETS[tag[:8]][tag[8]]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load_inputs(table, folders):
    manifest = Path(__file__).with_name('departure-codas.sha256')
    hashes = {name: h for h, name in (line.split() for line in manifest.read_text().splitlines() if line.strip())}
    if digest(table) != hashes['retag.csv']:
        raise ValueError('Coda table hash mismatch')
    depths = {}
    for date, letters in OFFSETS.items():
        for letter in letters:
            tag = date + letter
            name = tag + 'prh10.mat'
            found = [folder / name for folder in folders if (folder / name).is_file()]
            if not found or not any(digest(f) == hashes['S06/' + name] for f in found):
                raise ValueError('Missing or mismatched pressure input')
            chosen = next(f for f in found if digest(f) == hashes['S06/' + name])
            data = loadmat(chosen, variable_names=['p', 'fs'])
            depths[tag] = (np.asarray(data['p']).ravel(), float(np.asarray(data['fs']).ravel()[0]))
    marks = {tag: [] for tag in depths}
    with table.open(newline='', encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            for tag in depths:
                if row['Tag'] == 'sw' + tag[5:]:
                    marks[tag].append((clock(tag, float(row['TsTo'])), float(row['Focal']) == 1))
    return depths, marks


def departures(tag, p, fs):
    # For each deep-entry sample, independently find the last preceding shallow
    # sample; departure is the next native sample, deduplicated by sample index.
    below = np.flatnonzero(p < 10)
    entries = np.flatnonzero((p[1:] >= 200) & (p[:-1] < 200)) + 1
    starts = np.flatnonzero(p > 50)
    result = []
    seen = set()
    for entry in entries:
        j = np.searchsorted(below, entry, side='left') - 1
        if j < 0:
            continue
        leave = int(below[j]) + 1
        if leave in seen:
            continue
        seen.add(leave)
        k = np.searchsorted(starts, leave, side='left') - 1
        if k >= 0:
            result.append((leave, clock(tag, int(starts[k]) / fs), clock(tag, leave / fs), leave / fs))
    return result


def reconstruct(depths):
    stays = {tag: departures(tag, *data) for tag, data in depths.items()}
    pairs = []
    for date, letters in OFFSETS.items():
        for a, b in itertools.combinations((date + letter for letter in letters), 2):
            for sa in stays[a]:
                for sb in stays[b]:
                    if min(sa[2], sb[2]) - max(sa[1], sb[1]) >= 60:
                        ordered = sorted(((a, sa), (b, sb)), key=lambda v: (v[1][2], v[0]))
                        pairs.append((date, ordered, abs(sa[2] - sb[2]) < 60))
    return pairs


def hit(marks, tag, left, right, focal=False):
    return any(left < t <= right and (f or not focal) for t, f in marks[tag])


def pair_report(pairs, marks):
    for status in (True, False):
        rows = [r for r in pairs if r[2] == status]
        counts = [0] * 7
        for _, pair, _ in rows:
            (a, sa), (b, sb) = pair
            first, second = sa[2], sb[2]
            both = lambda lo, hi: hit(marks, a, lo, hi) or hit(marks, b, lo, hi)
            ha, hb = hit(marks, a, first, first + 120), hit(marks, b, second, second + 120)
            counts[0] += both(first - 60, first)
            counts[1] += both(first, first + 120)
            counts[2] += both(first, min(second, first + 120))
            counts[3] += ha
            counts[4] += hb
            counts[5] += ha or hb
            counts[6] += both(second, second + 120)
        print(('joint' if status else 'apart'), 'pairs', len(rows), 'pre60', counts[0],
              'first120', counts[1], 'before_second', counts[2], 'own_first', counts[3],
              'own_second', counts[4], 'own_either', counts[5], 'second120', counts[6],
              'one_tag_unannotated', sum(bool(marks[p[0][0]]) != bool(marks[p[1][0]]) for _, p, _ in rows))
    return all((sum(r[2] == s for r in pairs) == n for s, n in ((True, 10), (False, 15)))) and all(
        not hit(marks, tag, pair[0][1][2] - 60, pair[0][1][2])
        for _, pair, _ in pairs for tag, _ in pair) and all(
        sum(any(hit(marks, tag, pair[0][1][2], pair[0][1][2] + 120) for tag, _ in pair)
            for _, pair, status in pairs if status == s) == n for s, n in ((True, 9), (False, 0))) and all(
        not any(hit(marks, tag, pair[0][1][2], min(pair[1][1][2], pair[0][1][2] + 120)) for tag, _ in pair)
        for _, pair, status in pairs if status)


def contrast(label, pairs, marks, support='strict', window='post', focal=False):
    observations = defaultdict(set)
    metadata = {}
    for date, pair, status in pairs:
        for tag, stay in pair:
            key = (tag, stay[0])
            observations[key].add(status)
            metadata[key] = (date, tag, stay[2])
    ambiguous = sum(len(statuses) > 1 for statuses in observations.values())
    eligible = [(key, next(iter(statuses))) for key, statuses in observations.items() if len(statuses) == 1]
    supported = []
    for key, status in eligible:
        date, tag, t = metadata[key]
        ok = (any(mark <= t - 120 for mark, _ in marks[tag]) and any(mark > t + 120 for mark, _ in marks[tag])) if support == 'strict' else bool(marks[tag])
        if ok:
            lo, hi = (t, t + 120) if window == 'post' else (t - 120, t)
            supported.append((date, tag, status, hit(marks, tag, lo, hi, focal)))
    by_tag = defaultdict(list)
    for date, tag, status, outcome in supported:
        by_tag[(date, tag)].append((status, outcome))
    both = {k: rows for k, rows in by_tag.items() if {status for status, _ in rows} == {True, False}}
    by_date = defaultdict(list)
    for (date, _), rows in both.items():
        means = [np.mean([outcome for status, outcome in rows if status == s]) for s in (True, False)]
        by_date[date].append(float(means[0] - means[1]))
    effects = [float(np.mean(values)) for values in by_date.values()]
    retained = [r for rows in both.values() for r in rows]
    mean = float(np.mean(effects)) if effects else None
    omitted = [float(np.mean(effects[:i] + effects[i+1:])) for i in range(len(effects))] if len(effects) > 1 else []
    print(label, 'unique', len(observations), 'ambiguous', ambiguous, 'unambiguous', len(eligible),
          'supported', len(supported), 'supported_dates', len({r[0] for r in supported}),
          'retained', len(retained), 'tags', len(both), 'dates', len(effects),
          'joint_hits_total', (sum(v for s, v in retained if s), sum(s for s, _ in retained)),
          'apart_hits_total', (sum(v for s, v in retained if not s), sum(not s for s, _ in retained)),
          'date_mean_difference', round(mean, 6) if mean is not None else None,
          'leave_one_date_out_min', round(min(omitted), 6) if omitted else None,
          'supported_positive', bool(len(effects) >= 3 and mean > 0 and all(v > 0 for v in omitted)))


def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit('Usage: python coda_recount.py path_to_S19A_csv S06folder1 [S06folder2]')
    depths, marks = load_inputs(Path(sys.argv[1]), [Path(x) for x in sys.argv[2:]])
    pairs = reconstruct(depths)
    consistent = pair_report(pairs, marks)
    print('reproduction_checks_passed', consistent)
    if not consistent:
        print('Interpretation withheld: reconstruction checks failed.')
        return
    contrast('strict_post', pairs, marks)
    contrast('strict_focal', pairs, marks, focal=True)
    contrast('strict_pre', pairs, marks, window='pre')
    contrast('loose_post', pairs, marks, support='loose')
    early = [r for r in pairs if all(tag != 'sw15_078c' or stay[3] <= SKIPS[tag][0] for tag, stay in r[1])]
    contrast('exclude_late_078c', early, marks)
    both_marked = [r for r in pairs if all(marks[tag] for tag, _ in r[1])]
    contrast('both_tags_annotated', both_marked, marks)
    print('Missing support is inconclusive; annotations do not establish source or response.')


if __name__ == '__main__':
    main()
