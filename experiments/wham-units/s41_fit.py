"""Calibrate once on the original S28 training records and the exact stored responses."""
from pathlib import Path
import sys,json,time
import numpy as np
from hashlib import sha256
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s41_acoustic import code,sha,powers,CAL,MODEL,PIN
import s28_source as source


def main():
    assert not any(p.exists() for p in (CAL,MODEL,PIN))
    start=time.process_time()
    train=ROOT/'s28-train.json'
    assert sha(train)=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    meta=json.loads(train.read_text())
    assert meta['source']==code(ROOT/'s28_source.py')
    assert meta['code']==code(ROOT/'s28_collect.py')
    assert meta['fit']==sha(ROOT/'s28-fit.npz')
    X=[]
    y=[]
    for i,r in enumerate(meta['training']):
        assert i==r['draw'] and r['view']=='A' and r['case']=='Train' and i<24
        cache=ROOT/'s28_cache'/r['file']
        assert sha(cache)==r['sha']
        x=source.render(i)[0]['Train'][0]
        assert sha256(x[16000:176000].tobytes()).hexdigest()==r['input']
        with np.load(cache,allow_pickle=False) as f:
            centers=np.rint(f['ticks']/88200).astype(int)
            assert len(centers)==230 and centers.min()>=96000 and centers.max()<160000
            X.append(powers(x,centers))
            y.append(f['P'])
    X,y=np.stack(X),np.stack(y)
    assert X.shape==(24,230,257) and y.shape==(24,230,2)
    with CAL.open('xb') as out:
        np.savez_compressed(out,X=X,y=y)
    z=(X-X.mean(1,keepdims=True)).reshape(-1,257)
    target=y.reshape(-1,2)
    bias=target.mean(0)
    with np.load(ROOT/'s28-fit.npz',allow_pickle=False) as prior:
        assert np.array_equal(prior['bias'],bias)
    g=z.T@z
    reg=.1*np.trace(g)/g.shape[0]
    g+=reg*np.eye(len(g))
    rhs=z.T@(target-bias)
    W=np.linalg.solve(g,rhs)
    ref=(X.reshape(-1,257)@W).mean(0)
    residual=np.linalg.norm(g@W-rhs)/np.linalg.norm(rhs)
    assert np.isfinite(W).all() and residual<1e-8 and reg>0
    with MODEL.open('xb') as out:
        np.savez(out,W=W,ref=ref,bias=bias,reg=reg)
    stamp=dict(training=sha(train),fit=code(Path(__file__)),acoustic=code(ROOT/'s41_acoustic.py'),
               examples=sha(CAL),weights=sha(MODEL),count=len(z),reg=reg,residual=residual,
               cpu=time.process_time()-start)
    with PIN.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed S41 supervised calibration',len(z),'frames, residual',residual,sha(PIN))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
