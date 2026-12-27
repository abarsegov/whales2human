"""Independent S46 frozen prediction audit. No writes; --toy reads no study data."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
CONTEXTS = ('Solo', 'Fast', 'Base', 'Slow', 'Irregular')
MODELS = ('L3', 'L12', 'Q3')
TOL = 1e-9


def require(ok, message):
    if not ok:
        raise ValueError(message)


def design(source, name):
    a = np.asarray(source, dtype=np.float64)
    require(a.shape == (459,) and np.isfinite(a).all(), 'Invalid source')
    sd = np.std(a, ddof=0)
    require(sd > 1e-12, 'Constant source')
    a = (a - np.mean(a)) / sd
    radius = 12 if name == 'L12' else 3
    columns = [a[12 + k:447 + k] for k in range(-radius, radius + 1)]
    if name == 'Q3':
        columns += [columns[i] * columns[j] for i in range(7) for j in range(i, 7)]
    return np.column_stack(columns)


def predict(source, name, model):
    x = design(source, name)
    r = model[name]
    mean, sd, beta = (np.asarray(r[k], dtype=np.float64) for k in ('mean', 'sd', 'beta'))
    require(all(v.shape == (x.shape[1],) for v in (mean, sd, beta)), 'Model dimensions')
    require(all(np.isfinite(v).all() for v in (mean, sd, beta)), 'Nonfinite model')
    require(np.all(sd > 0) and np.isfinite(r['intercept']), 'Invalid model scales')
    return np.sum(((x - mean) / sd) * beta, axis=1) + r['intercept']


def correlation(x, y):
    x, y = x - np.mean(x), y - np.mean(y)
    den = np.linalg.norm(x) * np.linalg.norm(y)
    require(den > 0 and np.isfinite(den), 'Undefined correlation')
    return float(np.dot(x, y) / den)


def rotate(target):
    # Positive circular shift: output[i] = input[(i - 217) modulo 435].
    require(target.shape == (435,), 'Invalid target length')
    return target[(np.arange(435) - 217) % 435]


def read_rows(path, fields, expected_keys, key_fn):
    with path.open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == fields, f'{path.name}: columns')
        rows = {}
        for row in reader:
            require(None not in row and all(v is not None for v in row.values()), 'Malformed CSV')
            key = key_fn(row)
            require(key in expected_keys and key not in rows, f'{path.name}: unexpected/duplicate key {key}')
            rows[key] = row
    require(set(rows) == expected_keys, f'{path.name}: missing rows')
    return rows


def compare(row, expected, label):
    for key, value in expected.items():
        actual = float(row[key])
        require(np.isfinite(actual) and abs(actual - value) < TOL, f'{label}: {key} differs')


def toy():
    rng = np.random.default_rng(460217)
    source = rng.normal(size=459)
    a = (source - source.mean()) / source.std(ddof=0)
    manufactured = {}
    for name, n in (('L3', 7), ('L12', 25), ('Q3', 35)):
        manufactured[name] = dict(mean=rng.normal(size=n).tolist(), sd=rng.uniform(.5, 2, n).tolist(),
                                  beta=rng.normal(size=n).tolist(), intercept=.37)
        x = design(source, name)
        for t in (0, 123, 434):
            radius = 12 if name == 'L12' else 3
            v = [a[t + 12 + k] for k in range(-radius, radius + 1)]
            if name == 'Q3':
                v += [v[i] * v[j] for i in range(7) for j in range(i, 7)]
            require(np.allclose(x[t], v, rtol=0, atol=1e-14), 'Toy design order')
            m = manufactured[name]
            expected = .37 + sum((v[i] - m['mean'][i]) / m['sd'][i] * m['beta'][i] for i in range(n))
            require(abs(predict(source, name, manufactured)[t] - expected) < 1e-12, 'Toy model arithmetic')
    impulse = np.zeros(435)
    impulse[9] = 1
    require(np.flatnonzero(rotate(impulse)).tolist() == [226], 'Toy positive rotation')
    require(rotate(np.arange(435))[0] == 218, 'Toy wrap arithmetic')
    for name, radius in (('L3', 3), ('L12', 12)):
        n = radius * 2 + 1
        for lag in (-radius, 0, radius):
            beta = np.zeros(n)
            beta[lag + radius] = -2
            model = {name: dict(mean=np.zeros(n), sd=np.ones(n), beta=beta, intercept=3)}
            y = predict(source, name, model)
            expected = -2 * a[12 + lag:447 + lag] + 3
            require(np.max(abs(y - expected)) < 1e-14, 'Toy signed lag')
            require(abs(correlation(y, expected) - 1) < 1e-14, 'Toy positive r')
            require(abs(correlation(y, -expected) + 1) < 1e-14, 'Toy negative r')
    print('PASS --toy: feature order, standardized model arithmetic, signed lags, Pearson sign, +217 rotation; no study inputs read')


def audit(args):
    model = json.loads(args.model.read_text(encoding='utf-8'))
    with np.load(args.tracks, allow_pickle=False) as data:
        tracks = data['tracks']
    require(tracks.dtype == np.float64 and tracks.shape == (24, 5, 2, 2, 6, 459), 'Track dtype/shape')
    require(np.isfinite(tracks).all(), 'Nonfinite tracks')
    keys = {(d, c, m) for d in range(24) for c in CONTEXTS for m in MODELS}
    rows = read_rows(args.predictions, ['draw', 'context', 'model', 'matched', 'rotated', 'gap'],
                     keys, lambda r: (int(r['draw']), r['context'], r['model']))
    summaries = {}
    largest = 0.
    for ci, context in enumerate(CONTEXTS):
        for name in MODELS:
            values = []
            for d in range(24):
                p = predict(tracks[d, ci, 1, 0, 5], name, model)
                target = tracks[d, ci, 1, 1, 0, 12:-12]
                matched, rotated = correlation(p, target), correlation(p, rotate(target))
                expected = dict(matched=matched, rotated=rotated, gap=matched-rotated)
                row = rows[d, context, name]
                compare(row, expected, str((d, context, name)))
                largest = max(largest, *(abs(float(row[k])-v) for k, v in expected.items()))
                values.append([matched, rotated, matched-rotated])
            values = np.asarray(values)
            med = np.median(values, axis=0)
            wins = int(np.sum(values[:, 2] >= .40))
            passed = int(med[0] >= .50 and abs(med[1]) <= .10 and wins >= 20)
            summaries[context, name] = dict(zip(('matched', 'rotated', 'gap'), med))
            summaries[context, name].update(wins=wins, passed=passed)
    transfer = read_rows(args.transfer, ['context', 'model', 'matched', 'rotated', 'gap', 'wins', 'passed'],
                         set(summaries), lambda r: (r['context'], r['model']))
    for key, expected in summaries.items():
        compare(transfer[key], expected, str(key))
        for field in ('wins', 'passed'):
            require(float(transfer[key][field]) == expected[field], f'{key}: integer {field}')
    print(f'PASS: 360 prediction rows and 15 transfer rows; maximum prediction error {largest:.3g}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    for key, filename in (('model', 's45-model.json'), ('tracks', 's46-tracks.npz'),
                          ('predictions', 's46-predictions.csv'), ('transfer', 's46-transfer.csv')):
        parser.add_argument('--' + key, type=Path, default=ROOT / filename)
    args = parser.parse_args()
    if args.toy:
        toy()
    else:
        audit(args)


if __name__ == '__main__':
    main()
