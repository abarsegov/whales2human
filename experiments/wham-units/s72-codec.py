"""S72. Reconstruct each tensor supplied to the frozen codec."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s72_source import render,place,edges,SETS,FAMILIES,CASES,sha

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
    # Put the guarded block first. Both edge packets are fixed in the remainder.
    ref=None
    count=0
    worst=0.
    for k,y in data:
        x=y.reshape(1000,441)
        start,stop=29+k,681+k
        assert (x[18:start]==x[0,0]).all() and (x[stop:981]==x[0,0]).all()
        canonical=np.vstack([x[start:stop],x[:start],x[stop:]])
        if ref is None:
            ref=canonical
        assert canonical.shape==ref.shape==(1000,441)
        diff=np.abs(canonical.astype(float)-ref)
        delta=diff>0
        if delta.any():
            assert np.all(np.nextafter(ref[delta],canonical[delta])==canonical[delta])
        count+=int(delta.sum())
        worst=max(worst,float(diff.max()))
    assert worst<=1.e-7
    return dict(different=count,worst=worst)


def main():
    start=time.process_time()
    path=ROOT/'s72-seal.json'
    assert sha(path)==json.loads((ROOT/'s72-locked.json').read_text())['seal']
    stamps=json.loads(path.read_text())
    truth=ROOT/'s72-truth.json'
    assert sha(truth)==stamps['truth']
    idx={(t['draw'],t['case'],t['receiver'],t['variant'],t['shift']):t['row']
         for t in json.loads(truth.read_text())}
    seen=set()
    stats=[]
    for d in range(24):
        waves={a:render(d,a)[0] for a in (-3,0,3)}
        for c in range(4):
            for family in (FAMILIES if c!=3 else FAMILIES[:1]):
                rot=SETS[family[0]][1]
                for r in range(2):
                    arrays=[]
                    packets=edges(d,r)
                    for v in family:
                        for p in (0,27):
                            k=SETS[v][0]+p
                            assert SETS[v][1]==rot
                            i=idx[d,CASES[c],r,v,k]
                            y=converted(place(waves[rot],c,r,packets,k))
                            assert hashlib.sha256(y.tobytes()).hexdigest()==stamps['inputs'][i]['codec'],i
                            assert i not in seen
                            seen.add(i)
                            arrays.append((k,y))
                    stats.append(audit_permutation(arrays))
    assert len(seen)==2688 and len(stats)==480 and stats==stamps['layouts']
    print('PASS 2688 codec hashes, 480 layouts, different',sum(a['different'] for a in stats),
          'worst',max(a['worst'] for a in stats),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
