"""Independent OTV-01 eligibility and linked-mark audit; no scoring.
Usage: python -E -B otv_check.py PARENT CACHE_OR_DATA_DIRECTORY
"""
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

import numpy as np
from scipy.io import loadmat

NEW = {'106b':'106a', '114a':'114b', '119b':'119a', '078b':'078a',
       '078c':'078a', '090b':'090a', '091b':'091a', '100a':'100b'}

def main(root, location):
    root, location = Path(root), Path(location)
    sys.path.insert(0, str(root / 'experiments'))
    sys.path.insert(0, str(root / 'tools'))
    import oor_prefix
    import s06
    cache = json.loads(location.read_text()) if location.is_file() else None
    def path(key):
        return Path(cache[key]) if cache is not None else location / key
    def digest(p):
        h = hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
        return h.hexdigest()
    with (root / 'experiments/coda-in-progress/inputs.tsv').open(newline='') as f:
        manifest = {r['path']: r['sha256'] for r in csv.DictReader(f, delimiter='\t')}
    source = path('s.csv')
    assert digest(source) == next(v for k, v in manifest.items() if k.startswith('S19A/'))
    with source.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3933
    with (root / 'experiments/behaviour-labels/deployments.csv').open(newline='') as f:
        bounds = {r['tag']: (int(r['on_whale_s']), int(r['off_whale_s'])) for r in csv.DictReader(f)}
    original_issues = {}
    results = {}
    for key in sorted(set(NEW) | set(NEW.values())):
        tag = 'sw' + ('14' if key[:3] in ('106','114','119') else '15') + '_' + key
        filename = tag + 'prh10.mat'
        p = path('S06/' + filename)
        if key in NEW.values():
            assert digest(p) == manifest['S06/' + filename]
        mat = loadmat(p, variable_names=['A', 'M', 'fs'], squeeze_me=True)
        rate = float(mat['fs'])
        assert rate == 10.0
        data = np.column_stack((mat['A'], mat['M']))
        assert data.shape[1] == 6
        valid = np.isfinite(data).all(axis=1)
        on, off = bounds[tag]
        left = math.ceil(on * rate)
        right = min(len(valid), math.ceil(min(off, s06.END.get(tag, off)) * rate))
        if key == '078c':
            right = min(right, int(16346 * rate))
        cuts = [left, right]
        if key == '091a' and left < int(6432 * rate) < right:
            cuts.insert(1, int(6432 * rate))
        marks = [(i, r['TsTo']) for i, r in enumerate(rows, 2)
                 if r['Tag'] == 'sw' + key and r['Focal'] == '0.0']
        stamps = [t for _, t in marks]
        by_tick = defaultdict(set)
        for i, stamp in marks:
            tick = int((Decimal(stamp) * Decimal(str(rate))).to_integral_value(rounding=ROUND_FLOOR))
            by_tick[tick].add(i)
        issued, usable = [], []
        for lo, hi in zip(cuts, cuts[1:]):
            for t, q in oor_prefix.schedule(stamps, rate, lo, hi, valid):
                issued.append((t, q))
                first = t - math.floor(60.5 * rate)
                stop = t + math.ceil(-.5 * rate)
                target_start = t + math.ceil(.5 * rate)
                target_end = t + math.ceil(5.5 * rate)
                if (first >= lo and valid[first:stop].all() and target_end <= hi
                        and valid[target_start:target_end].all()):
                    usable.append((t, q))
        results[key] = (len(issued), usable, by_tick)
        if key in NEW.values():
            original_issues[key] = {t for t, _ in usable}
    # Each catalog row is a bidirectional relation between S19A row numbers.
    links = defaultdict(set)
    with (root / 'tools/coda-pairs.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if r['table'] != 'S19A':
                continue
            a, b = int(r['line']), int(r['other_line'])
            assert rows[a-2]['Tag'] == r['tag'] and rows[b-2]['Tag'] == r['other_tag']
            links[a].add(b)
            links[b].add(a)
    print('tag issued usable linked_current linked_endpoints linked_any5 linked_issue_current linked_issue_any5')
    total = np.zeros(7, dtype=int)
    for key, orig in NEW.items():
        count, usable, ticks = results[key]
        original_ticks = results[orig][2]
        original_lines = {i for i, row in enumerate(rows, 2) if row['Tag'] == 'sw' + orig}
        issue_lines = {line for tick in original_issues[orig] for line in original_ticks[tick]}
        def linked(tick, lines):
            return any(links[line] & lines for line in ticks[tick])
        counts = np.zeros(5, dtype=int)
        for t, q in usable:
            five = (t,) + q
            counts += [linked(t, original_lines), any(linked(x, original_lines) for x in (q[0], q[-1])),
                       any(linked(x, original_lines) for x in five),
                       linked(t, issue_lines), any(linked(x, issue_lines) for x in five)]
        row = np.array([count, len(usable), *counts])
        total += row
        print(key, *row)
    print('total', *total)
    print('endpoints = two prior endpoints; any5 includes issue and four prior ticks; issue_current/issue_any5 = linked to usable original issue')
    print('Source S19A and original sensor inputs verified against parent manifest; new sensor files not covered by that manifest.')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
