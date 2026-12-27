"""S64. Recreate exact codec inputs and compare the samples under aligned rows."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s64_source import render,crop,SHIFTS,CASES,PRIMARY,sha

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


def central(y,k,offset=0):
    start=(58+25*(k//2))*768+offset
    return y[start:start+459*768].astype(float)


def metrics(y,z):
    r=np.linalg.norm(y)
    relative=float(np.linalg.norm(y-z)/r)
    a=y-y.mean()
    b=z-z.mean()
    angle=float(np.linalg.norm(a/np.linalg.norm(a)-b/np.linalg.norm(b)))
    return relative,angle


def compare(x,i,j):
    left=central(x[i],i)
    right=central(x[j],j)
    delta=(SHIFTS[j]-SHIFTS[i])*441-((j//2)-(i//2))*25*768*160
    adjust=round(delta/160)
    assert adjust in (0,94)
    return metrics(left,right)+metrics(left,central(x[j],j,adjust))


def summary(a):
    names=['relative','shape','nearest_relative','nearest_shape']
    return {n:dict(median=float(np.median(t)),low=float(t.min()),high=float(t.max()))
            for n,t in zip(names,np.array(a).T)}


def engineering():
    # Test indexing and symmetry on an isolated technical signal.
    impulse=np.zeros(160000)
    impulse[80000]=1.
    y=converted(impulse)
    assert y.shape==(441000,) and y.dtype==np.float32 and np.argmax(y)==220500
    assert np.allclose(y[220500-150:220500],y[220501:220651][::-1],atol=1e-8)
    assert np.max(np.abs(y))<=.990001
    wave=render(24)[0]
    x=[converted(crop(wave,0,0,s)) for s in SHIFTS]
    for i,j in ((0,1),(2,3),(0,2),(1,3),(0,3)):
        assert np.isfinite(compare(x,i,j)).all()
    print('PASS isolated interpolation and technical input checks')


def main(check):
    start=time.process_time()
    seal=ROOT/'s64-seal.json'
    lock=json.loads((ROOT/'s64-locked.json').read_text())
    assert sha(seal)==lock['seal']
    stamps=json.loads(seal.read_text())
    truth=ROOT/'s64-truth.json'
    assert sha(truth)==stamps['truth']
    idx={(t['draw'],t['case'],t['receiver'],t['shift']):t['row']
         for t in json.loads(truth.read_text())}
    pairs={'short':[(0,1),(2,3)],'long':[(0,2),(1,3)],'combined':[(0,3)]}
    values={f:[] for f in pairs}
    seen=set()
    for d in range(24):
        wave=render(d)[0]
        for c,r in np.ndindex(6,2):
            x=[]
            for s in SHIFTS:
                i=idx[d,CASES[c],r,s]
                y=converted(crop(wave,c,r,s))
                assert hashlib.sha256(y.tobytes()).hexdigest()==stamps['inputs'][i]['codec'],i
                assert i not in seen
                seen.add(i)
                x.append(y)
            if CASES[c] in PRIMARY:
                for f,edges in pairs.items():
                    for i,j in edges:
                        values[f].append(compare(x,i,j))
    assert len(seen)==1152
    assert [len(values[f]) for f in pairs]==[288,288,144]
    result={key:summary(arr) for key,arr in values.items()}
    path=ROOT/'s64-codec.json'
    if check:
        old=json.loads(path.read_text())
        for k,v in result.items():
            for q,row in v.items():
                for f,val in row.items():
                    assert abs(val-old[k][q][f])<1e-9
    else:
        with path.open('x') as f:
            json.dump(result,f,allow_nan=False,indent=2)
    print('PASS 1152 codec hashes and 720 paired waveform comparisons, CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'],['--toy'])
    with threadpool_limits(limits=1):
        if sys.argv[1:]==['--toy']:
            engineering()
        else:
            main(bool(sys.argv[1:]))
