"""Independent KC5-01 eligibility and return audit; no fitting."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
import hashlib
import importlib.util
from itertools import groupby
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
reader = here / 'recheck-third-click-partner-late-contour' / 'score.py'
spec = importlib.util.spec_from_file_location('kc5_reader', reader)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)

QUIET, EPS, LOW, HIGH = map(D, ('1.5', '.002', '.020', '1.500'))

def digest(pairs):
    text = '\n'.join(f'{a}:{b}' for a, b in sorted(pairs))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def audit(rows):
    rows = sorted(rows, key=lambda r: (r.start, r.line))
    boundaries = [r for r in rows if r.possible_b]
    times = [r.start for r in boundaries]
    clicks = sorted((t, r.line) for r in rows for t in r.clicks)
    ct = [t for t, _ in clicks]
    def clean(row, count, cutoff, strict=False):
        if len(row.clicks) < count or (row.clicks[count-1] >= cutoff if strict else row.clicks[count-1] > cutoff):
            return False
        if any(not LOW <= row.clicks[i] - row.clicks[i-1] <= HIGH for i in range(1, count)):
            return False
        for t in row.clicks[:count]:
            lo = bisect_left(ct, t-EPS)
            hi = bisect_right(ct, t+EPS)
            if any(line != row.line and (other < cutoff if strict else other <= cutoff)
                   for other, line in clicks[lo:hi]):
                return False
        return True
    def history(cue):
        result = {}
        for row in reversed(rows):
            if not cue.start - 60 <= row.start < cue.start or row.role not in (1, cue.role):
                continue
            observed = bisect_left(row.clicks, cue.start)
            if cue.start - row.clicks[observed-1] <= QUIET:
                continue
            if row.role not in result and clean(row, 5, cue.start, True):
                result[row.role] = row.line
        return result
    landmarks = sorted((r.clicks[4], r.line, r) for r in rows
                       if r.role is not None and r.role > 1 and len(r.clicks) >= 5)
    used, issued, scored, reasons = set(), [], [], Counter()
    for cutoff, entries in groupby(landmarks, key=lambda x: x[0]):
        eligible = []
        for _, _, cue in entries:
            i = bisect_right(times, cutoff)-1
            if i < 0:
                continue
            anchor = boundaries[i]
            if anchor.role != 1 or anchor.start == cutoff or (i and times[i-1] == anchor.start):
                continue
            if anchor.line in used or not anchor.start < cue.start or cutoff-anchor.start > 30:
                continue
            n = bisect_left(anchor.clicks, cue.start)
            if n < 2 or cue.start-anchor.clicks[n-1] <= QUIET or not clean(anchor, 2, cue.start, True):
                continue
            if not clean(cue, 5, cutoff):
                continue
            eligible.append((cue, anchor))
        if len(eligible) != 1:
            continue
        cue, anchor = eligible[0]
        used.add(anchor.line)
        history(cue)
        issued.append((cue.line, anchor.line))
        j = bisect_right(times, cutoff)
        if j == len(boundaries) or times[j] > cutoff + 20:
            reasons['absent'] += 1
            continue
        target = boundaries[j]
        if target.role != 1 or (j+1 < len(times) and times[j+1] == target.start):
            reasons['ambiguous'] += 1
        elif len(target.clicks) < 5:
            reasons['short'] += 1
        elif not clean(target, 5, target.clicks[4]):
            reasons['conflict_or_gap'] += 1
        else:
            reasons['scored'] += 1
            scored.append((cue.line, target.line))
    return issued, scored, reasons

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('retag', type=Path)
    parser.add_argument('dialogues', type=Path)
    args = parser.parse_args()
    streams, _ = module.load((args.retag, args.dialogues))
    issued, scored, counts = [], [], Counter()
    groups = Counter()
    for (date, tag, rec), rows in sorted(streams.items()):
        if tag != module.VIEWS[date][0]:
            continue
        a, b, c = audit(rows)
        issued.extend(a)
        scored.extend(b)
        counts.update(c)
        group = '2015-03-31/2015-04-01' if date in ('2015-03-31', '2015-04-01') else date
        groups[group] += len(b)
    assert len(issued) == len(set(issued)) and len(scored) == len(set(scored))
    assert len({x[0] for x in issued}) == len(issued)
    print('issued', len(issued), 'sha256', digest(issued))
    print('scored', len(scored), 'sha256', digest(scored))
    print('return categories', dict(sorted(counts.items())))
    print('scored groups', dict(sorted((k,v) for k,v in groups.items() if v)))

if __name__ == '__main__':
    main()
