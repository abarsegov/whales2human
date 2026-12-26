"""Frozen MI masked occupancy transfer; use check, controls S04 OUT, real S04 OUT."""
import os
for _key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_key] = '1'
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
import hashlib
import numpy as np

PERIODS = (2, 3, 4, 6, 8, 12, 16)


def starts(n):
    return list(range(16, n - 31, 64))


def occupancy(stream):
    n = stream.frames // 1920  # complete 32 ms bins at 60 kHz
    a = np.zeros((n, 2), dtype=float)
    for ms, bit in stream.points:
        k = ms // 32
        if 0 <= k < n:
            a[k, bit] = 1
    return a


def rhythm(x, offsets):
    # All samples are from the declared visible flank. Phase matching never
    # interpolates across a hidden event or uses an annotation boundary.
    out = [float(x.mean())]
    for p in PERIODS:
        z = x[(offsets % p) == 0]
        out.append(float(z.mean()) if len(z) else 0.)
    return out


def features(a, future):
    gaps = starts(len(a))
    visible = a.copy()
    for s in gaps:
        visible[s:s+16] = np.nan
    rows, targets = [], []
    for s in gaps:
        left = np.arange(s-16, s)
        right = np.arange(s+16, s+32)
        idx = np.concatenate((left, right)) if future else left
        assert np.isfinite(visible[idx]).all()
        x = visible[idx]
        for j in range(16):
            own = rhythm(x[:, 1], idx-(s+j))
            own += [float(visible[s-16+j, 1]), j/15.]
            pooled = x.mean(axis=1)
            shared = rhythm(pooled, idx-(s+j))
            other = [float(visible[s-17+j, 0]) if j >= 1 else 0.]
            if future:
                own += [float(visible[s+16+j, 1])]
                other += [float(visible[s+17+j, 0]) if j <= 14 else 0.]
            rows.append(own + shared + other)
            targets.append(a[s+j, 1])
    own_width = 11 if future else 10
    width = own_width + 8 + (2 if future else 1)
    return (np.asarray(rows, dtype=float).reshape(-1, width),
            np.asarray(targets), own_width, own_width+8)


def sigmoid(x):
    return 1/(1+np.exp(-np.clip(x, -30, 30)))


def fit(x, y):
    # Deterministic fixed ridge logistic MAP; no tuning, scaling or early stop.
    z = np.column_stack((np.ones(len(x)), x))
    w = np.zeros(z.shape[1])
    w[0] = np.log((y.sum()+.5)/(len(y)-y.sum()+.5))
    penalty = np.ones(len(w))*2.
    penalty[0] = .01
    for _ in range(16):
        p = sigmoid(z@w)
        h = z.T@((p*(1-p))[:, None]*z) + np.diag(penalty)
        g = z.T@(p-y)+penalty*w
        step = np.linalg.solve(h, g)
        # Bounded Newton step prevents rare-target separation instability.
        w -= step/max(1., float(np.max(np.abs(step)))/2.)
    return w


def loss(x, y, w):
    p = np.clip(sigmoid(w[0]+x@w[1:]), 1e-5, 1-1e-5)
    return -(y*np.log2(p)+(1-y)*np.log2(1-p))


def evaluate(records, omit=None):
    records = [r for r in records if r[1] != omit]
    output = {}
    for future, label in ((False, 'forecast'), (True, 'interpolation')):
        prepared = [(d, name, features(a, future)) for d, name, a in records]
        prepared = [r for r in prepared if len(r[2][1])]
        days = sorted({r[0] for r in prepared})
        if len(days) != 2:
            return {'eligible': False}
        per_day = []
        file_rows = []
        for day in days:
            train = [r[2] for r in prepared if r[0] != day]
            test = [r for r in prepared if r[0] == day]
            x = np.concatenate([r[0] for r in train])
            y = np.concatenate([r[1] for r in train])
            cuts = (train[0][2], train[0][3], x.shape[1])
            models = [fit(x[:, :cut], y) for cut in cuts]
            sums = np.zeros(3)
            bins = hits = 0
            for d, name, (xt, yt, _, _) in test:
                losses = np.array([loss(xt[:, :c], yt, w).mean()
                                   for c, w in zip(cuts, models)])
                sums += losses*len(yt)
                bins += len(yt)
                hits += int(yt.sum())
                file_rows.append({'file': name, 'day': d, 'bins': len(yt),
                                  'hits': int(yt.sum()), 'loss': losses.tolist()})
            means = sums/bins
            per_day.append({'day': day, 'bins': bins, 'hits': hits,
                            'loss_own_baseline_augmented': means.tolist(),
                            'gain': float(means[1]-means[2])})
        output[label] = {'days': per_day, 'files': file_rows,
                         'gain': float(np.mean([r['gain'] for r in per_day]))}
    output['eligible'] = True
    output['primary'] = output['interpolation']['gain']
    return output


def synthetic(layout, seed, planted):
    rng = np.random.default_rng(seed)
    out = []
    for day, name, n in layout:
        phase = rng.uniform(0, 2*np.pi)
        a = np.zeros((n, 2))
        for t in range(n):
            # Independent innovations conditional on common known latent rhythm.
            common = .025+.11*(1+np.sin(t/83+phase))/2
            for b in range(2):
                prev = a[t-1, b] if t else 0.
                p = common+.28*prev
                if planted and b == 1 and t >= 17:
                    p = .04+.76*a[t-17, 0]+.08*prev
                a[t, b] = rng.random() < p
        out.append((day, name, a))
    return out


def check():
    rng = np.random.default_rng(91)
    a = (rng.random((640, 2)) < .15).astype(float)
    edited = a.copy()
    for s in starts(len(a)):
        edited[s:s+16] = 1-edited[s:s+16]
    for future in (False, True):
        assert np.array_equal(features(a, future)[0], features(edited, future)[0])
    for s in starts(len(a)):
        edited = a.copy()
        edited[s+16:] = 1-edited[s+16:]
        k = starts(len(a)).index(s)*16
        assert np.array_equal(features(a, False)[0][k:k+16],
                              features(edited, False)[0][k:k+16])
    assert sum(16 for _ in starts(640)) == 160
    x, y, _, _ = features(a, False)
    w = fit(x, y)
    assert np.isfinite(loss(x, y, w)).all()
    # Outer-day isolation: held-out modifications cannot alter training fit.
    held = 1-a
    train_before = fit(x, y)
    features(held, True)
    assert np.array_equal(train_before, fit(x, y))
    print('MI toy checks passed: both-channel hidden invariance, prefix future invariance, disjoint masks, finite estimator, fit isolation.')


def write_new(path, value):
    with path.open('x', encoding='utf8') as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write('\n')


def main():
    if len(sys.argv) == 2 and sys.argv[1] == 'check':
        check()
        return
    if len(sys.argv) != 4 or sys.argv[1] not in ('controls', 'real'):
        raise SystemExit('Usage: mi_mask.py check | controls S04 OUTDIR | real S04 OUTDIR')
    from pt_read import inventory
    command, source, target = sys.argv[1:]
    out = Path(target)
    out.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    streams = [s for s in inventory(Path(source)) if s.panel == 'core']
    layout = [(s.day, s.name, s.frames//1920) for s in streams]
    if command == 'controls':
        if (out/'mi_controls.json').exists() or any(out.glob('mi_negative_*.json')) or any(out.glob('mi_positive_*.json')):
            raise SystemExit('Retain existing runs; choose a new output directory.')
        values = {'negative': [], 'positive': []}
        for family, seeds in (('negative', range(601, 620)), ('positive', range(701, 711))):
            for seed in seeds:
                result = evaluate(synthetic(layout, seed, family == 'positive'))
                result.update(seed=seed, family=family, script_sha256=digest)
                write_new(out/f'mi_{family}_{seed}.json', result)
                values[family].append(result['primary'])
                print(f'{family} {seed}: primary={result["primary"]:.6f}', flush=True)
        ceiling = max(values['negative'])
        sensitive = (sum(v > ceiling for v in values['positive']) >= 8 and
                     float(np.median(values['positive'])) > ceiling)
        write_new(out/'mi_controls.json', dict(values, script_sha256=digest,
                                             largest_negative=ceiling, sensitivity_pass=bool(sensitive)))
        print('Controls sensitivity:', bool(sensitive))
    else:
        controls = json.loads((out/'mi_controls.json').read_text(encoding='utf8'))
        assert controls['script_sha256'] == digest, 'Code changed after control scores'
        if (out/'mi_real.json').exists():
            raise SystemExit('Real run already retained; do not repeat.')
        records = [(s.day, s.name, occupancy(s)) for s in streams]
        result = evaluate(records)
        result['script_sha256'] = digest
        # Persist the primary before robustness, preserving results on interruption.
        write_new(out/'mi_real.json', result)
        omissions = []
        for _, name, a in records:
            if starts(len(a)):
                r = evaluate(records, omit=name)
                omissions.append({'file': name, 'eligible': r['eligible'],
                                  'primary': r.get('primary')})
        v = result['primary']
        rank = (1+sum(x >= v for x in controls['negative']))/20
        gates = {'sensitivity': controls['sensitivity_pass'],
                 'above_negative': v > controls['largest_negative'],
                 'practical': v >= .01,
                 'both_days': all(r['gain'] > 0 for r in result['interpolation']['days']),
                 'all_file_deletions': bool(omissions) and all(r['eligible'] and r['primary'] > 0 for r in omissions)}
        write_new(out/'mi_robustness.json', {'file_deletions_refitted': omissions, 'gates': gates,
                  'all_gates': all(gates.values()), 'plus_one_rank': rank,
                  'bonferroni_three_diagnostic': min(1., 3*rank), 'script_sha256': digest})
        print(json.dumps({'primary_bits_per_bin': v, 'forecast_gain': result['forecast']['gain'],
                          'gates': gates, 'tail_rank': rank}, sort_keys=True))


if __name__ == '__main__':
    main()
