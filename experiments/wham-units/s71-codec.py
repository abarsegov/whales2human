"""S71. Reconstruct each tensor supplied to the frozen codec."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s71_source import render,variants,edges,SHIFTS,CASES,sha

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


def audit_permutation(data):
    # Concatenate the three occupied ranges and recover the background
    # in its original ordering. Count any final float32 rounding changes.
    ref=None
    count=0
    worst=0.
    for e in range(2):
        for j,k in enumerate(SHIFTS):
            x=data[e,j].reshape(1000,441)
            a,b=x[1:18],x[981:998]
            if e:
                a,b=b,a
            start,stop=25+k,849+k
            core=x[start:stop]
            remainder=np.vstack([x[:1],x[18:start],x[stop:981],x[998:]])
            assert np.all(remainder==x[0,0])
            canonical=np.vstack([a,b,core,remainder])
            if ref is None:
                ref=canonical
            assert canonical.shape==ref.shape==(1000,441)
            diff=np.abs(canonical.astype(float)-ref)
            n=int(np.count_nonzero(diff))
            if n:
                delta=diff>0
                assert np.all(np.nextafter(ref[delta],canonical[delta])==canonical[delta])
            count+=n
            worst=max(worst,float(diff.max()))
    assert worst<=1.e-7
    return dict(different=count,worst=worst)


def main():
    start=time.process_time()
    path=ROOT/'s71-seal.json'
    assert sha(path)==json.loads((ROOT/'s71-locked.json').read_text())['seal']
    stamps=json.loads(path.read_text())
    truth=ROOT/'s71-truth.json'
    assert sha(truth)==stamps['truth']
    idx={(t['draw'],t['case'],t['receiver'],t['edge'],t['shift']):t['row']
         for t in json.loads(truth.read_text())}
    seen=set()
    stats=[]
    for d in range(24):
        wave=render(d)[0]
        for c,r in np.ndindex(4,2):
            native=variants(wave,c,r,edges(d,r))
            arrays=np.empty((2,8,441000),dtype=np.float32)
            for e,j in np.ndindex(2,8):
                i=idx[d,CASES[c],r,e,SHIFTS[j]]
                y=converted(native[e,j])
                assert hashlib.sha256(y.tobytes()).hexdigest()==stamps['inputs'][i]['codec'],i
                assert i not in seen
                seen.add(i)
                arrays[e,j]=y
            stats.append(audit_permutation(arrays))
    assert len(seen)==3072 and len(stats)==192 and stats==stamps['layouts']
    print('PASS 3072 codec hashes, 192 layouts, different',sum(a['different'] for a in stats),
          'worst',max(a['worst'] for a in stats),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
