"""Audit paired S40 synthetic waveforms without loading a model."""
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 's40-acoustic-pairs.csv'
TOL = 1e-10


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, folder / 's40_source.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return np.array_equal(a, b)


def sha(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def main():
    folders = [ROOT / 's40-projected', ROOT / 's40-intact']
    sources = [load(p, 's40_' + p.name.replace('-', '_')) for p in folders]
    stamps = [json.loads((p / 's40-seal.json').read_text()) for p in folders]
    entries = [s['entries'] for s in stamps]
    cases, views = sources[0].CASES, sources[0].VIEWS
    assert tuple(cases) == tuple(sources[1].CASES) and tuple(views) == tuple(sources[1].VIEWS)
    expected = [(i, c, v) for i in range(24) for c in cases for v in views]
    assert len(expected) == 960
    for arm in entries:
        assert [(r['draw'], r['case'], r['view']) for r in arm] == expected
    assert not ({r['input'] for r in entries[0]} & {r['input'] for r in entries[1]})
    rows = []
    maxima = np.zeros(5)
    for i in range(24):
        a, b = sources
        assert same(a.latent(i), b.latent(i))
        centers = a.latent(i)[0]
        (wa, fpa, _), (wb, fpb, _) = a.render(i), b.render(i)
        assert fpa == fpb
        assert all(r['matched'] == fpa for arm in entries for r in arm[i*40:(i+1)*40])
        assert a.RATE == b.RATE and a.LENGTH == b.LENGTH and np.array_equal(a.FIR, b.FIR)
        mask = np.zeros(a.LENGTH, dtype=bool)
        for p in centers:
            assert not mask[p-192:p+193].any()
            mask[p-192:p+193] = True
        sigma = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122740, i, 8]))).uniform(.003, .0044)
        for receiver, (stream, scale) in enumerate(((2, 1.), (3, 1.1))):
            rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122740, i, stream])))
            noise = fftconvolve(rng.normal(0, sigma * scale, a.LENGTH), a.FIR, mode='same')
            na, nb = wa['Noise'][receiver], wb['Noise'][receiver]
            raw_error = float(np.max(np.abs(nb-noise)))
            delta = nb-na
            quiet_error = float(np.max(np.abs(delta[~mask])))
            assert raw_error < TOL and quiet_error < TOL and np.any(delta[mask] != 0)
            change_error = clean_error = 0.
            for case in cases:
                xa, xb = wa[case][receiver], wb[case][receiver]
                change_error = max(change_error, float(np.max(np.abs((xb-xa)-delta))))
                clean_error = max(clean_error, float(np.max(np.abs((xb-nb)-(xa-na)))))
                assert np.array_equal(xa[~mask], xb[~mask])
            assert change_error < TOL and clean_error < TOL
            orth = 0.
            for p in centers:
                sl = slice(p-192, p+193)
                orth = max(orth, float(abs(np.dot(delta[sl], na[sl]))))
            assert orth < TOL
            # Check each receiver's sealed crop and full-prefix checksums.
            for arm, waves in enumerate((wa, wb)):
                for case in cases:
                    for view in (('A', 'E') if receiver == 0 else ('B', 'F')):
                        r = entries[arm][expected.index((i, case, view))]
                        x = waves[case][receiver]
                        start = a.RATE - (7000 if view in ('E', 'F') else 0)
                        assert r['input'] == sha(x[start:start+10*a.RATE])
                        assert r['interior'] == sha(x[2*a.RATE:10*a.RATE])
                        assert r['full'] == sha(x[:11*a.RATE])
            values = [raw_error, quiet_error, change_error, clean_error, orth]
            maxima = np.maximum(maxima, values)
            rows.append(dict(draw=i, receiver=receiver, events=len(centers),
                             noise_rms=float(np.sqrt(np.mean(nb[mask]**2))),
                             removed_rms=float(np.sqrt(np.mean(delta[mask]**2))),
                             raw_error=raw_error, quiet_error=quiet_error,
                             change_error=change_error, clean_error=clean_error, orthogonality=orth))
    assert len(rows) == 48
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    result = buf.getvalue().encode('utf-8')
    if OUT.exists():
        assert OUT.read_bytes() == result, 'Existing audit differs; refusing to overwrite'
    else:
        with OUT.open('xb') as f:
            f.write(result)
    print('Audited 24 draws, 48 receivers and 960 paired metadata keys.')
    print('Maximum raw, quiet, change, clean and orthogonality errors:', *maxima)
    print('CSV verified:', OUT.name)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1, user_api='blas'):
        main()
