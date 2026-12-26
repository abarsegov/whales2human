"""Recompute training references from the archived training feature means.
Regenerate native S30 inputs and check the direct acoustic targets without weights.
"""
import json
from hashlib import sha256
from pathlib import Path
import sys
import time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s30_source as src


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def main():
    start=time.process_time()
    ref=ROOT/'s30-ref.json'
    seal=ROOT/'s30-seal.json'
    meta=json.loads(ref.read_text())
    stamp=json.loads(seal.read_text())
    locked=json.loads((ROOT/'s30-lock.json').read_text())
    data=ROOT/'s30-tracks.npz'
    assert sha(data)==locked['predictions'] and sha(seal)==locked['seal']
    assert sha(ref)==stamp['ref'] and stamp['projection_error']<1e-8
    assert sha(ROOT/'s30-raw.npz')==stamp['raw']
    for kind,field in [('collect','code'),('source','source')]:
        assert sha256((ROOT/f's30_{kind}.py').read_text('utf8').encode()).hexdigest()==meta[field]
    train=ROOT/'s28-train.json'
    fit=ROOT/'s28-fit.npz'
    assert sha(train)==meta['training']=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    assert sha(fit)==meta['fit']=='a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29'
    totals={'H':np.zeros(1280),'D':np.zeros(32)}
    n=0
    for i,r in enumerate(json.loads(train.read_text())['training']):
        path=ROOT/'s28_cache'/r['file']
        assert i==r['draw'] and i<24 and r['case']=='Train' and r['view']=='A' and sha(path)==r['sha']
        with np.load(path,allow_pickle=False) as f:
            n+=len(f['ticks'])
            for a in totals:
                totals[a]+=np.sum(f[a],axis=0,dtype=np.float64)
    assert n==5520
    with np.load(fit,allow_pickle=False) as f:
        checked=np.stack([(totals[a[0]]/n)@f[a] for a in ('H','HR','D')])
        assert np.array_equal(f['bias'],meta['bias'])
    error=float(np.max(abs(checked-meta['ref'])))
    assert error<1e-10
    with np.load(data,allow_pickle=False) as f:
        assert np.array_equal(f['ref'],meta['ref']) and np.array_equal(f['bias'],meta['bias'])
        raw=f['raw']
        ticks=f['ticks']
        with np.load(ROOT/'s30-raw.npz',allow_pickle=False) as origin:
            assert np.array_equal(origin['raw'],raw) and np.array_equal(origin['ticks'],ticks)
    entries={(r['draw'],r['case'],r['view']):r for r in stamp['entries']}
    assert len(entries)==len({r['input'] for r in entries.values()})==504
    max_power=0.
    for i in range(24):
        waves,fp,delta=src.render(i)
        for ci,c in enumerate(src.CASES):
            for vi,v in enumerate(('A','B','E')):
                r=entries[i,c,v]
                assert fp==r['matched'] and delta==r['energy'] and delta<1e-10
                start_native=9000 if vi==2 else 16000
                pressure=waves[c][int(vi==1)]
                assert sha256(pressure[start_native:start_native+160000].tobytes()).hexdigest()==r['input']
                assert sha256(pressure[96000:160000].tobytes()).hexdigest()==r['interior']
                samples=[round(int(t)/88200) for t in ticks[vi]]
                x=np.array([pressure[k-256:k+256] for k in samples])
                power=abs(np.fft.fft(x,axis=-1))**2
                total=power[:,64:241].sum(1)
                contrast=total-2*power[:,152:241].sum(1)
                direct=np.stack((total,contrast),axis=1)/total.mean()
                max_power=max(max_power,float(np.max(abs(raw[i,ci,vi,3]-direct))))
    elapsed=time.process_time()-start
    assert max_power<1e-10 and elapsed<900
    print('PASS 5520 training frames and 504 native inputs. Max reference error',error,
          'power error',max_power,'CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
