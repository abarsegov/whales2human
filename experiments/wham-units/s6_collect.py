"""S6. Single-pass extraction from newly seeded local synthetic arrays."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s4_collect import DIGESTS, features
from s4_engine import Encoder, require, band
from s6_source import record, NAMES
import numpy as np

CACHE = ROOT/'s6_cache'
LOCKS = dict(DIGESTS, **{
    's4_collect.py':'70f009af703ea99e824871e1fe6d72a9608b15baafe47a36226fd448ba735f5d',
    's6_source.py':'a5b13002117e3aebb737710f887de55c51f63e7177a3eb59735ac87f59a26f95',
})


def sha(x):
    return hashlib.sha256(x).hexdigest()


def source(name, i):
    sample = record(name, i)
    raw = sample['a'].copy()
    if i >= 8:
        raw[4:] = sample['b'][4:]
    require(raw.shape == (8,160000) and np.isfinite(raw).all()
            and np.abs(raw).max()<1, 'invalid source')
    x = np.stack([band(w) for w in raw])
    require(np.isfinite(x).all() and np.abs(x).max()<1, 'invalid bandpassed input')
    return x, sample['matched_digest'], sample['truth']


def direct(x):
    power = np.stack([np.exp(features(w)[50:90,:4]) for w in x])
    return (power[...,:2]-power[...,2:])/np.maximum(power.sum(-1,keepdims=True),1e-12)


def collect():
    start = time.monotonic()
    for file, lock in LOCKS.items():
        require(sha((ROOT/file).read_text(encoding='utf8').encode())==lock, file)
    implementation = sha(Path(__file__).read_text(encoding='utf8').encode())
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()), 'Use a fresh directory. No automatic refit or overwrite.')
    model = Encoder('cuda')
    smoke = source('hold',24)[0][:2]
    initial = model.encode(smoke)
    duplicate = model.encode(smoke)
    require(all(np.array_equal(initial[k], duplicate[k]) for k in ('H','D')), 'repeat')
    print('engineering repeat passed',flush=True)
    ledger, size, seen = [], 0, set()
    for i in range(24):
        nuisance = None
        for name in (('hold',) if i<8 else NAMES):
            x, fingerprint, truth = source(name,i)
            if nuisance is None:
                require(fingerprint not in seen, 'duplicated draw')
                seen.add(fingerprint)
                nuisance = fingerprint
            require(nuisance==fingerprint, 'unmatched draws')
            outputs = [model.encode(x[j:j+2]) for j in range(0,8,2)]
            item = {k:np.concatenate([row[k] for row in outputs]) for k in ('H','D')}
            item['P'] = direct(x)
            for k,d in (('H',1280),('D',32),('P',2)):
                require(item[k].shape == (8,40,d) and np.isfinite(item[k]).all(), k)
            require((truth is not None)==(name in ('five','eight')), 'truth type')
            if truth is not None:
                require(truth.shape==(8,40) and truth.dtype.kind in 'iu', 'truth shape')
                item['truth']=truth
            payload = io.BytesIO()
            np.savez(payload,**item)
            data = payload.getvalue()
            size += len(data)
            require(time.monotonic()-start<7200 and size<2**31-4*2**20, 'budget')
            target = CACHE/f'{i:02d}-{name}.npz'
            with target.open('xb') as stream:
                stream.write(data)
            entry = dict(i=i, name=name, sha256=sha(data), matched=fingerprint,
                         input=sha(x.tobytes()), code=implementation)
            ledger.append(entry)
            target.with_suffix('.json').write_text(json.dumps(entry)+'\n', encoding='utf8')
        print('draw', i, 'windows', 8*len(ledger), 'seconds', round(time.monotonic()-start,1),
              'MiB', size//2**20,flush=True)
    require(len(ledger)==120 and len(seen)==24, 'counts')
    (CACHE/'complete.json').write_text(json.dumps(ledger, indent=2)+'\n', encoding='utf8')
    print('complete S6 collection',flush=True)


if __name__=='__main__':
    collect()
