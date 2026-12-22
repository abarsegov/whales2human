import argparse
import hashlib
from pathlib import Path
import numpy as np
from scipy.io import loadmat

HASHES = {
'sw14_119a':'1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48',
'sw14_119b':'782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e',
'sw15_061b':'3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861',
'sw15_061c':'be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2',
'sw15_078a':'d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c',
'sw15_078b':'d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef',
'sw15_078c':'88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704',
'sw15_090a':'3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
'sw15_090b':'277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
'sw15_091a':'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
'sw15_091b':'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853'}
PAIRS = [('061bc','sw15_061b','sw15_061c',3833.84,4,7.0), ('090ab','sw15_090a','sw15_090b',1449.72,4,1.7), ('091ab','sw15_091a','sw15_091b',2011.47,3,12.3)]

def locate(tag, dirs):
    name = tag + 'prh10.mat'
    for root in dirs:
        for p in (root / name, root / 'S06' / name):
            if p.is_file():
                return p
    raise ValueError('Missing input ' + name)

def clock(tag, index):
    t = index / 10.0
    return t + (11.23 if tag == 'sw15_091a' and t > 6432 else 0)

def events(tag, p):
    deep = np.flatnonzero((p[:-1] < 200) & (p[1:] >= 200)) + 1
    shallow = np.flatnonzero(p < 10)
    result = []
    used = set()
    for d in deep:
        k = np.searchsorted(shallow, d) - 1
        if k < 0: continue
        start = int(shallow[k] + 1)
        if start in used: continue
        used.add(start)
        previous = np.flatnonzero(p[:d] >= 200)
        boundary = int(previous[-1]) if len(previous) else -1
        result.append((start, int(d), boundary, clock(tag, start)))
    return result

def shifted(tag, p, pitch, event, x):
    start, deep, boundary, _ = event
    # All samples from the prior deep boundary through this deep crossing are
    # required: missing values could hide the last shallow sample.
    lo = boundary + 1
    segment = p[lo:deep + 1] + x * np.sin(pitch[lo:deep + 1])
    if not np.isfinite(segment).all(): return None
    shallow = np.flatnonzero(segment < 10)
    if not len(shallow): return None
    new = lo + int(shallow[-1]) + 1
    if new > deep or new <= boundary: return None
    if tag == 'sw15_091a' and (min(new, start) / 10 <= 6432 < deep / 10): return None
    return clock(tag, new)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('directories', nargs='+', type=Path)
    dirs = ap.parse_args().directories
    paths = {t: locate(t, dirs) for t in HASHES}
    for t, expected in HASHES.items():
        with paths[t].open('rb') as f: got = hashlib.file_digest(f, 'sha256').hexdigest()
        if got != expected: raise ValueError('Hash mismatch: ' + t)
    print('All 11 source SHA-256 hashes verified.')
    tags = {}
    for _, a, b, _, _, _ in PAIRS:
        for tag in (a,b):
            m = loadmat(paths[tag], variable_names=['p','pitch','fs'])
            p, pitch = np.asarray(m['p']).ravel(), np.asarray(m['pitch']).ravel()
            if float(np.asarray(m['fs']).item()) != 10 or len(p) != len(pitch): raise ValueError('Invalid samples: ' + tag)
            tags[tag] = (p, pitch, events(tag,p))
    for name, a, b, offset, expected_n, expected_sd in PAIRS:
        pa, qa, ea = tags[a]; pb, qb, eb = tags[b]
        pairs = []
        for aa in ea:
            if not eb: continue
            bb = min(eb, key=lambda e: abs(e[3] + offset - aa[3]))
            if abs(bb[3] + offset - aa[3]) < 60: pairs.append((aa,bb))
        baseline = np.array([bb[3]+offset-aa[3] for aa,bb in pairs])
        sd = np.std(baseline, ddof=1)
        if len(pairs) != expected_n or abs(sd-expected_sd) >= .051: raise ValueError('Baseline mismatch: ' + name)
        grid = np.arange(-10,11)/4
        aval = [[shifted(a,pa,qa,aa,x) for aa,bb in pairs] for x in grid]
        bval = [[shifted(b,pb,qb,bb,x) for aa,bb in pairs] for x in grid]
        all_lags, rejects = [], 0
        for av in aval:
            for bv in bval:
                if any(v is None for v in av+bv): rejects += 1; continue
                all_lags.append(np.array(bv)+offset-np.array(av))
        if not all_lags: raise ValueError('No valid settings: ' + name)
        arr = np.stack(all_lags); sds = np.std(arr,axis=1,ddof=1)
        print(f'Max SD of lag change {np.std(arr-baseline,axis=1,ddof=1).max():.4f} s')
        fixed_a, fixed_b = aval[-1], bval[0]
        fixed = None if any(v is None for v in fixed_a+fixed_b) else np.array(fixed_b)+offset-np.array(fixed_a)
        stable = np.sum(np.all(np.sign(arr) == np.sign(baseline), axis=0))
        print(f'{name}: n={len(pairs)} baseline SD={sd:.3f} s; grid SD min/max={sds.min():.3f}/{sds.max():.3f} s; rejects={rejects}/441; sign stable={stable}/{len(pairs)} across valid settings')
        if fixed is None: print('  fixed (+2.5, -2.5) m: rejected')
        else: print(f'  fixed (+2.5, -2.5) m: lag-change SD={np.std(fixed-baseline,ddof=1):.3f} s; lag SD={np.std(fixed,ddof=1):.3f} s')
    print('Pitch interpreted in radians; fixed pairs, no interpolation. Finite checks and gap/boundary restrictions may reject settings; stability covers accepted settings only. Small selected samples; offsets are illustrative.')

if __name__ == '__main__':
    main()
