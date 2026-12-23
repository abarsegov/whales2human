import argparse, csv, datetime as dt, math, pathlib, sys, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

p = argparse.ArgumentParser()
p.add_argument('--photos', type=pathlib.Path, required=True)
p.add_argument('--tags', type=pathlib.Path, required=True)
p.add_argument('--bounds', type=pathlib.Path, required=True)
p.add_argument('--mat-dir', type=pathlib.Path, required=True)
p.add_argument('--scipy-path', type=pathlib.Path, required=True)
a = p.parse_args()
sys.path.insert(0, str(a.scipy_path))
import numpy as np
from scipy.io import loadmat

cases = [('2015-03-19', 'sw078b', 5133, 251.5), ('2015-03-26', 'sw085a', 5151, 196.5)]
n = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(a.photos) as z:
    shared = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    root = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    groups = defaultdict(list)
    days = {int((dt.date.fromisoformat(d) - dt.date(1899,12,30)).days): (d, ident) for d, tag, ident, offset in cases}
    for row in root.find('x:sheetData', n):
        cells = {}
        for cell in row:
            col = ''.join(c for c in cell.get('r', '') if c.isalpha())
            if col not in ('A','H','U'): continue
            v = cell.findtext('x:v', namespaces=n)
            if v is not None: cells[col] = shared[int(v)] if cell.get('t') == 's' else v
        try:
            serial = float(cells['A']); day = math.floor(serial)
            if day not in days or float(cells['U']) != days[day][1] or not cells['H'].startswith('F'): continue
            groups[days[day]].append((serial-day)*86400)
        except (KeyError, ValueError, TypeError): pass

ons = {}
with a.tags.open(encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f):
        tag = row['Tag']
        if tag not in {c[1] for c in cases}: continue
        try: t = dt.time.fromisoformat(row['TagOnTime'])
        except ValueError: continue
        seconds = t.hour*3600 + t.minute*60 + t.second + t.microsecond/1e6
        if tag in ons: assert ons[tag] == seconds
        ons[tag] = seconds
with a.bounds.open(newline='') as f:
    bounds = {r['tag']: r for r in csv.DictReader(f)}
for day,tag,ident,offset in cases:
    assert tag in ons
    ts = sorted(groups[(day,ident)])
    first = [t for i,t in enumerate(ts) if i == 0 or t-ts[i-1] >= 120]
    mat = loadmat(a.mat_dir / ('sw15_' + tag[2:] + 'prh10.mat'), variable_names=['p','fs'])
    depth = mat['p'].ravel(); fs = float(mat['fs'].item())
    b = bounds['sw15_'+tag[2:]]; start=float(b['on_whale_s']); end=float(b['off_whale_s'])
    eligible = complete = hits = 0; minima = []
    for t in first:
        elapsed = t - (ons[tag] - offset)
        if elapsed - 300 < start or elapsed + 60 > end: continue
        eligible += 1
        lo=math.ceil((elapsed-60)*fs - 1e-7); hi=math.floor((elapsed+60)*fs + 1e-7)
        if lo < 0 or hi >= len(depth): continue
        window=depth[lo:hi+1]
        if not np.isfinite(window).all(): continue
        complete += 1
        if np.all(window > 100): hits += 1; minima.append(float(np.min(window)))
    print(f'{tag}: first_fluke_events={len(first)} eligible_attached={eligible} complete_depth_windows={complete} above_100m_entire_window={hits}')
    if minima: print('  qualifying minimum depth range (m):', round(min(minima),1), 'to', round(max(minima),1))
print('First flukes: same date and wearer ID; Part starts F; successive gaps <120 s. Attachment covers [photo-300 s, photo+60 s]. Windows include both endpoints; non-finite samples exclude a window.')
print('Clock: camera time = TagOnTime + elapsed - supplied offset. No call times used.')
