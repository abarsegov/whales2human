"""S10 fixed-window collection from generated pressure. No recording imports."""
from pathlib import Path
import sys
import json
import time
import hashlib
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s4_engine import band, Encoder, RATE, CUT, ADVANCE, require
from s4_collect import DIGESTS
from s10_source import FAMILIES, record
import numpy as np

CACHE = ROOT/'s10_cache'
SOURCE = 'a2aad83834725999c7d1bf18c222d5ce58d66deb4d231233497fa572cd1969ef'


def sha(x):
    return hashlib.sha256(x).hexdigest()


def prepare(r, view):
    raw = r['b' if view=='receiver' else 'a']
    shift = ADVANCE if view=='earlier' else 0
    start = RATE-shift
    require(raw.shape==(4,11*RATE) and np.isfinite(raw).all() and
            np.abs(raw).max()<1,'source')
    data = np.stack([band(w[start:start+CUT]) for w in raw])
    lo = 5*RATE+shift
    segment = data[:,lo:lo+4*RATE].copy()
    require(start+lo==6*RATE and segment.shape==(4,64000),'time base')
    signal = segment.reshape(4,40,1600)
    energy = np.log(np.maximum(np.mean(signal**2,axis=-1,keepdims=True),1e-12))
    require(data.shape==(4,CUT) and np.isfinite(data).all() and
            np.abs(data).max()<1,'band')
    return data,energy,sha(segment.tobytes())


def main():
    start = time.monotonic()
    for file,digest in {**DIGESTS,'s10_source.py':SOURCE}.items():
        require(sha((ROOT/file).read_text(encoding='utf8').encode())==digest,file)
    code=sha(Path(__file__).read_text(encoding='utf8').encode())
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'cache not empty')
    model = Encoder('cuda')
    smoke = record(35,'repeat')
    x,e,d = prepare(smoke,'clean')
    _,ee,dd = prepare(smoke,'earlier')
    require(d==dd and np.array_equal(e,ee),'crop alignment')
    y,z = model.encode(x[:2]),model.encode(x[:2])
    require(all(np.array_equal(y[k],z[k]) for k in ('H','D')),'repeatability')
    print('engineering checks passed',flush=True)
    ledger,draws = [],set()
    size = 0
    for i in range(35):
        fingerprint = None
        for name in (('shuffle',) if i<19 else FAMILIES):
            sample = record(i,name)
            if fingerprint is None:
                fingerprint = sample['matched_digest']
                require(fingerprint not in draws,'duplicate draw')
                draws.add(fingerprint)
            require(sample['matched_digest']==fingerprint,'unmatched nuisance')
            for view in (('clean','receiver','earlier') if name=='repeat' else ('clean',)):
                x,e,interior = prepare(sample,view)
                if view=='clean':
                    master = interior
                if view=='earlier':
                    require(interior==master,'interior drift')
                parts = [model.encode(x[j:j+2],view=='earlier') for j in (0,2)]
                signals = {k:np.concatenate([p[k] for p in parts]) for k in ('H','D')}
                signals['E'] = e
                for arm,dim in (('H',1280),('D',32),('E',1)):
                    a = signals[arm]
                    require(a.shape==(4,40,dim) and np.isfinite(a).all(),arm)
                # No ground truth in these files. Replay only after committing decisions.
                path = CACHE/f'{i:02d}-{name}-{view}.npz'
                with path.open('xb') as out:
                    np.savez(out,**signals)
                size += path.stat().st_size
                require(size<1000*2**20 and time.monotonic()-start<3600,'budget')
                entry = dict(i=i,name=name,view=view,matched=fingerprint,input=sha(x.tobytes()),
                             interior=interior,code=code,features=sha(path.read_bytes()))
                path.with_suffix('.json').write_text(json.dumps(entry)+'\n',encoding='utf8')
                ledger.append(entry)
        if i>=19 or i%5==3:
            print('draw',i,'inputs',len(ledger)*4,'seconds',round(time.monotonic()-start,1),
                  'MiB',size//2**20,flush=True)
    require(len(ledger)==131 and len(draws)==35,'completeness')
    (CACHE/'complete.json').write_text(json.dumps(ledger,indent=2)+'\n',encoding='utf8')
    print('S10 collection complete')


if __name__=='__main__':
    main()
