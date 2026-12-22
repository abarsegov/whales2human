import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections import Counter, defaultdict
import csv, hashlib
import numpy as np
import vowel_move as vm

root = Path(sys.argv[1])
cases = vm.build(root, verbose=False)
counts = Counter(c['date'] for c in cases)
assert sorted(counts.values()) == [16, 49, 53, 88], counts
y0 = np.array([c['y'] for c in cases])
saving, _, _, _, _ = vm.lodo(cases, y0, np.array([c['cue'] for c in cases]))
assert abs(saving - (-0.0202)) < .0001, saving
path = root / 'S182C/clickspec.csv'
assert hashlib.file_digest(path.open('rb'), 'sha256').hexdigest() == 'f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60'
codas, _ = vm.load(root)
lookup = {(tag, c.row): c for tag, cs in codas.items() for c in cs}
selected = [(c, lookup[(c['pair'][0], c['row'])]) for c in cases if c['cue'] == 0]
ids = {a.num for _, a in selected}
spectra = defaultdict(list)
with path.open(newline='') as f:
    reader = csv.reader(f)
    header = next(reader)
    bins = [(j, float(s)) for j, s in enumerate(header[2:], 2) if 1000 <= float(s) < 10000]
    assert len(bins) == 38
    for row in reader:
        if row[0] in ids:
            spectra[row[0]].append((row[1], np.array([float(row[j]) for j, _ in bins])))
freq = np.array([f for _, f in bins])
eligible, peaks = [], []
rejected = Counter()
for c, a in selected:
    rows = spectra[a.num]
    if len(rows) != a.n or len({r[0] for r in rows}) != a.n:
        rejected['count or duplicate'] += 1
        continue
    power = np.array([r[1] for r in rows])
    if not (np.isfinite(power).all() and (power > 0).all()):
        rejected['invalid power'] += 1
        continue
    p = power.argmax(axis=1)
    lp = np.log(power)
    assert np.array_equal(p, lp.argmax(axis=1))
    assert np.array_equal(p, (lp - lp.mean(axis=1, keepdims=True)).argmax(axis=1))
    eligible.append(c)
    peaks.append(np.log(freq[p]).mean())

X = np.array([c['x'] + [np.log1p(max(c['x'][4], 0)/10), np.log1p(max(c['x'][0], 0)/10)] for c in eligible])
X1 = np.column_stack((X, peaks))
y = np.array([c['y'] for c in eligible])
dates = np.array([c['date'] for c in eligible])
def fit_predict(x, train, test):
    mu, sd = x[train].mean(axis=0), x[train].std(axis=0)
    keep = sd > 1e-10
    z = np.column_stack((np.ones(len(x)), (x[:, keep]-mu[keep])/sd[keep]))
    pen = np.eye(z.shape[1]); pen[0, 0] = 0
    beta = np.linalg.solve(z[train].T @ z[train] + pen, z[train].T @ y[train])
    alt = np.linalg.lstsq(np.vstack([z[train], pen]), np.r_[y[train], np.zeros(len(beta))], rcond=None)[0]
    assert np.allclose(beta, alt, atol=1e-8)
    return z[test] @ beta, beta, keep

print('original counts', dict(sorted(counts.items())), 'original saving', saving)
print('a candidates', len(selected), 'rejected', dict(rejected))
result = []
for day in sorted(set(dates)):
    test = dates == day; train = ~test
    p0, _, _ = fit_predict(X, train, test)
    p1, beta, keep = fit_predict(X1, train, test)
    assert keep[-1]
    b = np.mean((y[test] - p0)**2); a = np.mean((y[test] - p1)**2)
    persistence = np.mean((y[test] - np.array([c['pre'] for c in eligible])[test])**2)
    result.append((b, a))
    print(day, 'n', test.sum(), 'baseline', b, 'augmented', a, 'saving', b-a, 'coefficient', beta[-1], 'persistence', persistence)
b, a = np.mean(result, axis=0)
print('mean baseline', b, 'mean augmented', a, 'saving', b-a, 'relative', (b-a)/b)
