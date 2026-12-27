"""Independently verify the S51 native and codec input invariants."""
from pathlib import Path
from hashlib import sha256
import argparse
import csv
import json
import sys
import time

import numpy as np
from scipy.signal import upfirdn
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s51_source import render, crop, STATES, POLICIES

ADAPTER = "68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc"
taps = np.sinc(np.arange(-28224, 28225) / 441) * np.kaiser(56449, 8.6)
taps *= 441 / taps.sum()
filt = np.pad(taps, (96, 0))
assert 28224 + 96 == 177 * 160


def convert(x):
    y = upfirdn(filt, x, up=441, down=160)[177:441177]
    assert len(y) == 441000
    z = y - y.mean()
    gain = .05 / np.sqrt(np.mean(z * z))
    limit = min(1., .99 / np.max(np.abs(gain * z)))
    return y, gain, limit, ((z * gain) * limit).astype('f')


def digest(x):
    return sha256(x.tobytes()).hexdigest()


def check_adapter():
    path = ROOT / 'reference' / 'wham_clock.py'
    if not path.exists():
        return
    code = path.read_text(encoding='utf8').split('def smoke():')[0].rstrip()
    assert sha256(code.encode()).hexdigest() == ADAPTER
    ns = {'__name__': 'check_preproc'}
    exec(compile(code, 'wham_clock.py', 'exec'), ns)
    x = crop(render(24)[0][0, 0, 0], 0)
    y, _, _, out = convert(x)
    a = np.max(abs(y - ns['resample'](x)))
    b = np.max(abs(out - ns['codec_input'](x)))
    assert a < 1e-12 and b < 1e-7
    print('PASS pinned engineering adapter', a, b, flush=True)


def write_or_check(name, data):
    file = ROOT / name
    if file.exists():
        with file.open(newline='', encoding='utf8') as f:
            actual = list(csv.DictReader(f))
        assert len(actual) == len(data)
        for row, expected in zip(actual, data):
            assert set(row) == set(expected)
            for key, value in expected.items():
                if isinstance(value, str):
                    assert row[key] == value
                elif isinstance(value, (bool, int)):
                    assert int(row[key]) == value
                else:
                    assert abs(float(row[key]) - value) <= 1e-9
    else:
        with file.open('x', newline='', encoding='utf8') as f:
            out = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
            out.writeheader()
            out.writerows(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true', help='check engineering draw 24 only')
    args = parser.parse_args()
    assert __debug__
    start = time.process_time()
    check_adapter()
    ids = {}
    if not args.toy:
        meta = json.loads((ROOT / 's51-seal.json').read_text(encoding='utf8'))
        for item in meta['ids']:
            key = (item['draw'], item['c'], item['p'], item['v'])
            assert key not in ids
            ids[key] = item
        assert len(ids) == 768

    records = []
    for d in ([24] if args.toy else range(24)):
        waves, refs, _ = render(d)
        for p, v, e in np.ndindex(2, 2, 2):
            offset = 16000 - 7000 * v
            offsets = refs - offset
            idx = np.concatenate([
                np.arange(((int(k) - 3040) * 441 + 159) // 160,
                          (int(k) - 800) * 441 // 160 + 1)
                for k in offsets
            ])
            base = None
            for j in (3, 0, 1, 2):
                state = STATES[j]
                version = 2 * j + e
                x = crop(waves[p, version, v], v)
                direct = None if args.toy else ids.pop((d, p, version, v))
                if direct is not None:
                    assert digest(x) == direct['input']
                y, gain, limit, z = convert(x)
                raw = y[idx]
                segment = z[idx].astype(np.float64)
                if base is None:
                    base = (raw.copy(), segment.copy(), gain * limit)
                assert np.array_equal(raw, base[0])
                delta = segment - base[1]
                neq = int(np.count_nonzero(delta))
                max_abs = float(np.max(np.abs(delta)))
                rel = float(np.linalg.norm(delta) / np.linalg.norm(base[1]))
                peak = int(np.argmax(np.abs(z)))
                peak_level = float(np.max(np.abs(z)))
                assert abs(peak - (24000 - offset) * 441 / 160) <= 8
                assert limit < 1. and abs(peak_level - .99) <= 1e-6
                assert max_abs <= 1e-9 and rel <= 1e-9
                full_hash = digest(z)
                hash_match = 0
                direct_exact = 0
                if direct is not None:
                    assert peak == direct['peak']
                    assert abs(peak_level - float(direct['peak_level'])) <= 1e-6
                    assert abs(max_abs - float(direct['max_abs'])) <= 1e-9
                    assert abs(rel - float(direct['rel'])) <= 1e-9
                    hash_match = int(full_hash == direct['codec'])
                    direct_exact = int(direct['neq'] == 0)
                records.append(dict(draw=d, noise=POLICIES[p], receiver='BE'[v],
                                    edit=e, state=state, rms_gain=float(gain),
                                    peak_factor=float(limit), net_gain=float(gain * limit),
                                    relative_gain=float(gain * limit / base[2] - 1),
                                    peak=peak, peak_level=peak_level, neq=neq,
                                    max_abs=max_abs, rel=rel, direct_exact=direct_exact,
                                    fp32_hash=full_hash, hash_match=hash_match))
    if args.toy:
        assert len(records) == 32
        print('PASS engineering draw 24 preprocessing checks; no study files written')
        return

    assert not ids and len(records) == 768
    rows = []
    for p in POLICIES:
        for state in STATES:
            selected = [r for r in records if r['noise'] == p and r['state'] == state]
            assert len(selected) == 96
            rows.append(dict(noise=p, state=state, compared=len(selected),
                             exact=sum(r['neq'] == 0 for r in selected),
                             direct_exact=sum(r['direct_exact'] for r in selected),
                             max_abs=max(r['max_abs'] for r in selected),
                             max_rel=max(r['rel'] for r in selected),
                             fp32_hashes=sum(r['hash_match'] for r in selected)))
    write_or_check('s51-levels.csv', records)
    write_or_check('s51-level-summary.csv', rows)
    print('PASS 768 preprocessing checks; full FP32 hashes matched',
          sum(r['hash_match'] for r in records), 'CPU', round(time.process_time() - start, 3))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
