"""S65. Reconstruct each tensor supplied to the frozen codec."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_source import render,crop,SHIFTS,CASES,PRIMARY,sha

# Centered rational interpolation, 64 native samples of support on each side.
# Cache all 441 phase responses. Accumulate taps in native sample order.
def phases():
    r=64*441
    t=np.arange(-r,r+1,dtype=np.float64)
    taps=np.kaiser(t.size,8.6)*np.sinc(t/441)
    taps*=441./taps.sum()
    h=np.zeros((441,129))
    base,phase=np.divmod(np.arange(441)*160,441)
    ids=phase[:,None]+441*np.arange(128,-1,-1)
    ok=ids<taps.size
    h[ok]=taps[ids[ok]]
    return base,h


BASE,WEIGHTS=phases()


def converted(x):
    y=np.empty((1000,441),float)
    z=np.zeros(160128,float)
    z[64:-64]=x
    windows=np.lib.stride_tricks.sliding_window_view(z,129)
    for i,start in enumerate(BASE):
        y[:,i]=np.einsum('ab,b->a',windows[start::160],WEIGHTS[i],optimize=False)
    u=y.ravel()
    u-=np.mean(u)
    u*=.05/np.sqrt(np.mean(np.square(u)))
    if np.max(np.abs(u))>.99:
        u*=.99/np.max(np.abs(u))
    return u.astype('f4')


def main():
    start=time.process_time()
    path=ROOT/'s65-seal.json'
    assert sha(path)==json.loads((ROOT/'s65-locked.json').read_text())['seal']
    stamps=json.loads(path.read_text())
    truth=ROOT/'s65-truth.json'
    assert sha(truth)==stamps['truth']
    idx={(t['draw'],t['case'],t['receiver'],t['shift']):t['row']
         for t in json.loads(truth.read_text())}
    seen=set()
    for d in range(24):
        wave=render(d)[0]
        for c,r,s in np.ndindex(6,2,6):
            i=idx[d,CASES[c],r,SHIFTS[s]]
            y=converted(crop(wave,c,r,SHIFTS[s]))
            assert hashlib.sha256(y.tobytes()).hexdigest()==stamps['inputs'][i]['codec'],i
            assert i not in seen
            seen.add(i)
    assert len(seen)==1728
    print('PASS 1728 codec hashes, CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
