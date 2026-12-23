"""Independent raw-PCM overlap recount; outputs aggregate counts only."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import wave

ROOT = Path(__file__).resolve().parent
RATE = 120_000
MINIMUM = RATE // 20
GUARD = RATE // 500
TOL = 15 * RATE // 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wav-dir', type=Path, default=ROOT / '../../S07')
    parser.add_argument('--roles', type=Path, default=ROOT / '../activity-history/inputs/roles.csv')
    parser.add_argument('--same-recording', action='store_true', help='restrict pairs to the same recording')
    args = parser.parse_args()
    with args.roles.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))[:218]
    assert len(rows) == 218 and all(r['Tag'] == 'sw061b' for r in rows)
    clips = []
    used = set()
    recordings = list(dict.fromkeys(r['REC'] for r in rows))
    ordered = sorted(range(218), key=lambda i: (recordings.index(rows[i]['REC']), int(rows[i]['Whale']), i))
    clip_numbers = [n for n in range(1204, 1423) if n != 1390]
    unique_count = 0
    duration_mismatch = 0
    zero_gaps = 0
    zero_gap_rows = 0
    declared_clicks = 0
    for number, i in zip(clip_numbers, ordered):
        with wave.open(str(args.wav_dir / f'{number}.wav'), 'rb') as f:
            assert f.getframerate() == RATE and f.getnchannels() == 2 and f.getcomptype() == 'NONE'
            size, width = f.getnframes(), f.getsampwidth() * f.getnchannels()
            data = f.readframes(size)
        candidates = [i for i, row in enumerate(rows)
                      if abs(float(row['Duration']) * RATE - (size - RATE)) <= 2]
        unique_count += len(candidates) == 1 and candidates[0] == i
        duration_mismatch += abs(float(rows[i]['Duration']) * RATE - (size - RATE)) > 2
        used.add(i)
        row = rows[i]
        declared_clicks += int(row['nClicks'])
        times = [0.5]
        gaps = [float(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))]
        zeros_here = sum(gap <= 0 for gap in gaps)
        for gap in gaps:
            if gap <= 0:
                break
            times.append(times[-1] + gap)
        zero_gaps += zeros_here
        zero_gap_rows += zeros_here > 0
        clips.append(dict(row=i, group=(row['Tag'], row['REC']), size=size,
                          width=width, data=data, clicks=[round(x * RATE) for x in times]))
    assert len(clips) == 218
    assert len({c['width'] for c in clips}) == 1
    width = clips[0]['width']
    transfers = defaultdict(set)
    starts = defaultdict(set)
    matches = 0
    ambiguous = 0
    tested = 0
    saturated = 0
    for ia, a in enumerate(clips):
        for ib in range(ia + 1, len(clips)):
            b = clips[ib]
            if args.same_recording and a['group'] != b['group']:
                continue
            tested += 1
            offsets = set()
            for haystack, needle_data, direction in ((a['data'], b['data'], 1), (b['data'], a['data'], -1)):
                needle = needle_data[:MINIMUM * width]
                at = haystack.find(needle)
                hits = 0
                while at >= 0:
                    if at % width == 0:
                        offsets.add(direction * (at // width))
                    hits += 1
                    if hits >= 32:
                        saturated += 1
                        break
                    at = haystack.find(needle, at + 1)
            valid = []
            for offset in offsets:
                # B sample j aligns with A sample j + offset.
                lo, hi = max(0, offset), min(a['size'], offset + b['size'])
                if hi - lo >= MINIMUM and a['data'][lo * width:hi * width] == b['data'][(lo-offset) * width:(hi-offset) * width]:
                    valid.append((offset, lo, hi))
            if len(valid) > 1:
                ambiguous += 1
                continue
            if not valid:
                continue
            matches += 1
            offset, lo, hi = valid[0]
            for source, target, shift in ((a, b, -offset), (b, a, offset)):
                for j, t in enumerate(source['clicks']):
                    mapped = t + shift
                    if GUARD <= t < source['size'] - GUARD and GUARD <= mapped < target['size'] - GUARD:
                        transfers[target['row']].add((source['row'], j, mapped))
                        if j == 0:
                            starts[target['row']].add((source['row'], mapped))
    central = {c['row']: c['clicks'] for c in clips}
    count = sum(map(len, transfers.values()))
    isolated = sum(all(abs(t - x) > TOL for x in central[row])
                   for row, events in transfers.items() for _, _, t in events)
    start_count = sum(map(len, starts.values()))
    start_isolated = sum(all(abs(t - x) > TOL for x in central[row])
                         for row, events in starts.items() for _, t in events)
    print(f'clips={len(clips)} declared_clicks={declared_clicks} usable_clicks={sum(len(c["clicks"]) for c in clips)}')
    print(f'unique_duration_agreements={unique_count} ordered_duration_mismatches={duration_mismatch}')
    print(f'nonpositive_declared_intervals={zero_gaps} affected_rows={zero_gap_rows}; marks after first omitted')
    print(f'pairs_tested={tested} verified_pairs={matches} ambiguous_pairs={ambiguous}')
    print(f'anchor_searches_capped={saturated}')
    print(f'transferred_clicks={count} affected_clips={len(transfers)} clicks_gt_15ms_from_central={isolated}')
    print(f'transferred_coda_starts={start_count} starts_gt_15ms_from_central_clicks={start_isolated}')


if __name__ == '__main__':
    main()
