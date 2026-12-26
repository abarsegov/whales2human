"""Regenerate native S27 pressure hashes and direct power readings without weights.
--fp32 additionally requires the pinned project W v1.1 clock implementation.
"""
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np
import scipy

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s27_source as src


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def main():
    start=time.process_time()
    adapter=None
    if sys.argv[1:]==['--fp32']:
        from s4_engine import wc
        adapter=wc.adapter()
    else:
        assert not sys.argv[1:]
    with np.load(ROOT/'s27-data.npz',allow_pickle=False) as f:
        a={k:f[k] for k in ('cases','input','raw32','interior','relative','tracks')}
    seal=json.loads((ROOT/'s27-seal.json').read_text('utf8'))
    assert hashlib.sha256((ROOT/'s27-data.npz').read_bytes()).hexdigest()==seal['manifest']
    assert hashlib.sha256((ROOT/'s27_source.py').read_text('utf8').encode()).hexdigest()==seal['source']
    assert tuple(a['cases'])==src.FAMILIES
    seen=set()
    for i in range(24):
        waves,fp,energy=src.records(i)
        assert fp in seal['draws'] and fp not in seen and energy<=seal['energy']
        seen.add(fp)
        signs,latent=src.latent(i)
        marks=np.stack(list(latent.values()))
        assert marks.shape==(7,110) and np.all(np.sign(marks)==signs)
        for part in np.split(marks,[60,100],axis=1):
            assert np.max(abs(part.mean(axis=1)))<1e-12
            assert np.max(abs(np.linalg.norm(part,axis=1)**2/part.shape[1]-.27))<1e-12
        assert np.unique(marks[0,60:100]).size==2
        assert all(np.unique(row[60:100]).size==40 for row in marks[1:])
        for v,(k,offset) in enumerate([('a',16000),('b',16000),('a',9000)]):
            for j,name in enumerate(src.FAMILIES):
                y=waves[name][k]
                x=y[offset:offset+160000]
                mid=y[96000:160000]
                assert digest(x)==a['input'][i,v,j] and digest(mid)==a['interior'][i,v,j]
                # The 1600-sample FFT has 10 Hz spacing.
                coeff=np.fft.rfft(mid.reshape(40,1600))
                power=coeff.real**2+coeff.imag**2
                low,high=power[:,200:475].sum(1),power[:,475:751].sum(1)
                direct=(low-high)/(low+high)
                assert np.max(abs(direct-a['tracks'][i,v,j,3]))<1e-12
                if adapter:
                    raw=adapter.codec_input(x)
                    assert raw.dtype==np.float32 and digest(raw)==a['raw32'][i,v,j]
                    y64=raw.astype(np.float64)
                    if j==0:
                        ref=y64
                    relative=np.sqrt(np.sum((y64-ref)**2)/np.sum(ref**2))
                    assert abs(relative-a['relative'][i,v,j])<1e-12
    elapsed=time.process_time()-start
    assert len(seen)==24 and elapsed<900
    print('Verified all 576 native inputs and direct tracks. FP32 replay',bool(adapter))
    print('NumPy',np.__version__,'SciPy',scipy.__version__,'CPU seconds',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if sys.argv[1:]==['--fp32']:
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1,user_api='blas'):
            main()
    else:
        main()
