"""Aggregate the S20 synthetic table without counting views as replicates."""
import csv
import json
from hashlib import sha256
from pathlib import Path
from statistics import median
from collections import Counter
root = Path(__file__).resolve().parent
ledger = json.loads((root/'s20-ledger.json').read_text())
table = root/'s20-table.csv'
assert sha256(table.read_bytes()).hexdigest() == ledger['table']
with table.open(newline='') as f:
    d = {(r['arm'], int(r['draw']), r['case']):r for r in csv.DictReader(f)}
assert len(d) == 1080
out = []
vs = ('', '_B', '_early')
for a, group in ledger['summary'].items():
    hist = Counter()
    all_recovered = 0
    for i in range(24):
        def pack(case, field):
            return ''.join(d[a,i,case+suffix][field] for suffix in vs)
        def call(case):
            return d[a,i,case]['called']
        ph = pack('phase', 'called')
        hist[ph.count('1')] += 1
        rec = pack('binary', 'recovery')
        all_recovered += rec == '111'
        out.append(dict(arm=a,draw=i,binary_calls='v'+pack('binary','called'),
                        recovered='v'+rec,phase_calls='v'+ph,saturated=call('saturated'),
                        shuffle=call('shuffle'),noise=call('noise')))
    assert group['phase_any'] == 24-hist[0] and group['recovered_all'] == all_recovered
    for case, m in group['median_r'].items():
        assert m == median(float(d[a,i,case]['r']) for i in range(24))
    print(a, 'phase calls in 0/1/2/3 views', [hist[i] for i in range(4)],
          'all recoveries', all_recovered)
with (root/'s20-by-draw.csv').open('x', newline='', encoding='utf8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(out)
