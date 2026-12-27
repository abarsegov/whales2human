"""Independent arithmetic audit of locked S44 paired synthetic outputs."""
from pathlib import Path
from hashlib import sha256
import csv
import io
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ('H-C', 'H-S', 'A-U', 'H-Z')
CASES = ('Binary', 'M0', 'M2', 'Uniform', 'Random', 'Drift', 'Wave', 'Spin', 'Noise', 'Flip')
VIEWS = ('A', 'B', 'E', 'F')
TOL = 1e-10


def digest(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def lock_check():
    ledger = json.loads((ROOT / 's44-ledger.json').read_text(encoding='utf8'))
    assert digest('s44-forecast-lock.json') == ledger['forecast_lock']
    forecast = json.loads((ROOT / 's44-forecast-lock.json').read_text(encoding='utf8'))
    assert digest('s44-proposed.json') == forecast['proposal_lock']
    proposal = json.loads((ROOT / 's44-proposed.json').read_text(encoding='utf8'))
    assert digest('s44-lock.json') == proposal['lock']
    lock = json.loads((ROOT / 's44-lock.json').read_text(encoding='utf8'))
    assert digest('s44-tracks.npz') == lock['predictions']
    assert digest('s44-truth.csv') == ledger['outputs']['s44-truth.csv']


def corr(x, y):
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    assert x.shape == y.shape and x.ndim == 1 and len(x) >= 2
    assert np.isfinite(x).all() and np.isfinite(y).all()
    # Pairwise-difference identity, independent of centered dot products.
    dx = x[:, None] - x[None, :]
    dy = y[:, None] - y[None, :]
    denom = np.sqrt(np.sum(dx * dx) * np.sum(dy * dy))
    assert np.isfinite(denom) and denom > 0
    result = float(np.sum(dx * dy) / denom)
    reference = float(np.corrcoef(x, y)[0, 1])
    assert np.isfinite(result) and abs(result - reference) <= TOL
    return result


def read_table(name, keys):
    with (ROOT / name).open(encoding='utf8', newline='') as f:
        rows = list(csv.DictReader(f))
    index = {tuple(row[k] for k in keys): row for row in rows}
    assert len(rows) == len(index)
    return index


def equal(value, expected):
    actual = float(value)
    assert np.isfinite(actual) and abs(actual - expected) <= TOL, (actual, expected)


def main():
    lock_check()
    truth = read_table('s44-truth.csv', ('draw', 'case', 'region'))
    repeat = read_table('s44-repeat.csv', ('case', 'draw', 'arm'))
    profile = read_table('s44-profile.csv', ('draw', 'arm'))
    assert len(repeat) == 192 and len(profile) == 96
    with np.load(ROOT / 's44-tracks.npz', allow_pickle=False) as z:
        pred, ticks = z['pred'], z['ticks']
        assert tuple(map(str, z['arms'])) == ARMS
        assert pred.shape == (960, 4, 460, 2) and ticks.shape == (4, 460)
        assert np.issubdtype(ticks.dtype, np.integer)
        index = {(int(d), str(c), str(v)): i for i, (d, c, v) in enumerate(zip(z['draw'], z['case'], z['view']))}
        assert len(index) == 960 and set(index) == {(d, c, v) for d in range(24) for c in CASES for v in VIEWS}
        assert ticks[2, -1] == -1
        assert np.all(ticks[1, 1:] - ticks[2, :-1] == 3000000)
        assert np.all(np.diff(ticks[1]) == 1536 * 16000)
        assert np.all(np.diff(ticks[2, :-1]) == 1536 * 16000)
        assert np.all(ticks[1] >= 0) and np.all(ticks[2, :-1] >= 0)
        paired = {}
        for case in ('Random', 'Noise'):
            for draw in range(24):
                b, e = pred[index[draw, case, 'B'], :, 1:], pred[index[draw, case, 'E'], :, :-1]
                assert b.shape == e.shape == (4, 459, 2)
                for ai, arm in enumerate(ARMS):
                    x, y = b[ai, :, 1], e[ai, :, 1]
                    sync = corr(x, y)
                    shift = corr(x, np.roll(y, len(y) // 2))
                    excess = sync - shift
                    row = repeat[case, str(draw), arm]
                    assert int(row['n']) == 459
                    for field, value in (('sync', sync), ('shift', shift), ('excess', excess)):
                        equal(row[field], value)
                    paired[case, draw, arm] = excess
        audit = []
        for draw in range(24):
            r, u = (truth[str(draw), case, 'Prefix'] for case in ('Random', 'Uniform'))
            assert r['samples'] == u['samples']
            rs, us = r['signs'].split(), u['signs'].split()
            assert len(rs) == len(us)
            changed = sum(x != y for x, y in zip(rs, us))
            b = pred[index[draw, 'Random', 'B'], :, 1:]
            e = pred[index[draw, 'Random', 'E'], :, :-1]
            alt = pred[index[draw, 'Uniform', 'B'], :, 1:]
            power = e[2, :, 0]
            slope = power[4:-2] - power[2:-4]
            timing = {}
            contrast = {}
            for ai, arm in enumerate(ARMS):
                y = b[ai, :, 1]
                lags = {f'lag{k:+d}': corr(y[3:-3], power[3+k:456+k]) for k in range(-3, 4)}
                slope_corr = corr(y[3:-3], slope)
                contrast_corr = corr(y, e[2, :, 1])
                ratio = float(np.std(alt[ai, :, 1] - y) / np.std(y))
                assert np.isfinite(ratio)
                row = profile[str(draw), arm]
                assert int(row['changed']) == changed
                for key, value in {**lags, 'slope': slope_corr, 'contrast': contrast_corr, 'intervention': ratio}.items():
                    equal(row[key], value)
                timing[arm] = max(abs(v) for v in (*lags.values(), slope_corr))
                contrast[arm] = contrast_corr
            ec, es = paired['Random', draw, 'H-C'], paired['Random', draw, 'H-S']
            audit.append(dict(draw=draw, timing_C=timing['H-C'], timing_Z=timing['H-Z'],
                              contrast_C=contrast['H-C'], excess_C=ec, excess_S=es,
                              lower_timing=int(timing['H-C'] < timing['H-Z']),
                              contrast_aligned=int(contrast['H-C'] >= .50),
                              repeat_win=int(ec > max(0, es))))
    fields = ('draw', 'timing_C', 'timing_Z', 'contrast_C', 'excess_C', 'excess_S',
              'lower_timing', 'contrast_aligned', 'repeat_win')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(audit)
    data = stream.getvalue().encode('utf8')
    output = ROOT / 's44-audit.csv'
    if output.exists():
        assert output.read_bytes() == data, 'existing s44-audit.csv differs'
    else:
        output.write_bytes(data)
    print('PASS paired audit')
    for flag in ('lower_timing', 'contrast_aligned', 'repeat_win'):
        print(f'{flag}: {sum(r[flag] for r in audit)}/24')
    print(f"median timing_C: {np.median([r['timing_C'] for r in audit]):.9f}")
    print(f"median excess_C: {np.median([r['excess_C'] for r in audit]):.9f}")
    print(f"Noise median excess H-C: {np.median([paired['Noise', d, 'H-C'] for d in range(24)]):.9f}")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
