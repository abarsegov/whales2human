"""Independent HS-01 key checker; Python 3.12 stdlib, no audio or network.

Usage: python hawaii_check.py inputs/experiments published-output.txt
Checks manifest agreement, not the bytes of unavailable raw audio.
"""
import ast
import csv
import hashlib
import math
from pathlib import Path
import struct
import sys
from datetime import datetime
from collections import defaultdict


def require(ok):
    if not ok:
        raise ValueError('validation failed')


def when(stem):
    return datetime.strptime(''.join(stem.split('_')[1:3]), '%Y%m%d%H%M%S')


def main(root, output):
    def rows(name):
        with (root / name).open(newline='', encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))

    text = output.read_text(encoding='utf-8-sig')
    require(text.count('certified rows:') == 1)
    keys = []
    for line in text.split('certified rows:', 1)[1].splitlines()[1:]:
        if not line.strip():
            continue
        tokens = line.split()
        require(len(tokens) >= 2)
        keys.append((tokens[0], float(tokens[1])))
    require(keys and len(keys) == len(set(keys)))
    codas = defaultdict(list)
    for r in rows('hawaii-codas.csv'):
        codas[r['encounter'], float(r['start'])].append(r)
    metadata = {r['encounter']: r for r in rows('hawaii-codas-encounters.csv')}
    detections = {r['date'] + '-' + r['detection']: r
                  for r in rows('hawaii-coda-effect-detections.csv')}
    minutes = rows('hawaii-codas-minutes.csv')
    manifests = defaultdict(list)
    for line in (root / 'hawaii-codas.md5').read_text(encoding='utf-8-sig').splitlines():
        digest, name, groups = line.split()
        manifests[Path(name).stem].append((digest, name, groups.split(',')))
    source = {}
    by_detection = defaultdict(list)
    for line in (root / 'hawaii-coda-effect-minutes.txt').read_text(encoding='utf-8-sig').splitlines():
        digest, name, groups = line.split()
        stem = Path(name).stem
        source[stem] = (digest, name)
        for group in groups.split(','):
            by_detection[group].append(stem)
    needed = {k[0] for k in keys}
    tables = {}
    for line in (root / 'hawaii-coda-effect-clicks.txt').read_text(encoding='utf-8-sig').splitlines():
        name, digest, *pairs = line.split()
        if name not in needed:
            continue
        require(name not in tables)
        t = 0
        raw = bytearray()
        clicks = []
        for pair in pairs:
            dt, delay = map(int, pair.split('/'))
            require(dt >= 0)
            t += dt
            raw.extend(struct.pack('<ii', t, delay))
            clicks.append((t / 1e5, delay / 1e4))
        require(hashlib.sha256(raw).hexdigest() == digest == detections[name]['table_sha256'])
        tables[name] = clicks
    tree = ast.parse((root / 'hawaii_codas.py').read_text(encoding='utf-8-sig'))
    coefficients = [ast.literal_eval(n.value) for n in tree.body
                    if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'LIKELY' for t in n.targets)]
    require(len(coefficients) == 1)
    b0, b1, b2, b3 = coefficients[0]
    require(b1 > 0 and b2 < 0 and b3 < 0)
    threshold = math.log(.495 / .505)
    checked = future_total = 0
    for key in keys:
        require(len(codas[key]) == 1)
        r = codas[key][0]
        e, d = metadata[key[0]], detections[key[0]]
        require('endfire' not in r['flags'].split())
        require(abs(float(r['delay_ms'])) <= float(e['delay_full_ms']) - .4)
        require(e['cruise'] == d['cruise'] and d['detection'] in e['detections'].split())
        require(tuple(map(int, e['pair'].split())) == tuple(map(int, d['pair'].split())))
        require(int(e['far']) == int(d['far']) and float(e['ratio']) == float(d['ratio']))
        start, end = float(r['start']), float(r['end'])
        candidates = [m for m in minutes if m['encounter'] == key[0]
                      and float(m['start']) <= start - 3 and end + 3 <= float(m['start']) + float(m['seconds'])]
        require(len(candidates) == 1)
        m = candidates[0]
        require(float(m['seconds']) == 60)
        stem = m['file']
        group = d['cruise'] + '-' + d['detection']
        stems = by_detection[group]
        require(stem in stems)
        digest, filename = source[stem]
        require(any(h == digest and n == filename and key[0] in g for h, n, g in manifests[stem]))
        origin = min(map(when, stems))
        offset = (when(stem) - origin).total_seconds()
        clicks = [(t - offset + float(m['start']), delay) for t, delay in tables[key[0]] if offset <= t < offset + 60]
        require(len(clicks) == int(m['clicks']))
        require(all(any(abs(t - endpoint) <= .0002 for t, _ in clicks) for endpoint in (start, end)))
        delay = float(r['delay_ms'])
        future = sum(end + .0002 < t < end + 3 - .0002 and abs(v - delay) < .999 for t, v in clicks)
        past = sum(start - 3 + .0002 < t < start - .0002 and abs(v - delay) < .999 for t, v in clicks)
        near = int(r['near'])
        require(future > 0 and past + future <= near and float(r['likely']) < .50)
        sharp, sd = float(r['sharp_db']), float(r['delay_sd_ms'])
        low = b0 + b1 * (sharp - .05) + b2 * math.log1p(near - future) + b3 * math.log1p(100 * (sd + .0005))
        require(low > threshold)
        checked += 1
        future_total += future
    require(checked == len(keys))
    print(f'keys={len(keys)} checked={checked} equation_crossings={checked} future_marks={future_total}')


if __name__ == '__main__':
    require(len(sys.argv) == 3)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
