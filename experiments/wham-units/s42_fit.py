"""S42. Learn two axes per representation using only synchronized unlabeled inputs."""
from pathlib import Path
import sys,json,time
import numpy as np
from hashlib import sha256
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s42_acoustic import code,sha,powers,CAL,MODEL,PIN
import s28_source as source


def components(x,anchor):
    gram=x.T@x
    vals,vecs=np.linalg.eigh(gram)
    d=vals[:-4:-1]
    gaps=(d[:-1]-d[1:])/d[:-1]
    assert d[1]>0 and np.min(gaps)>=1e-8
    w=vecs[:,::-1][:,:2].copy()/np.sqrt(d[:2]/len(x))
    y=x@w
    moment=(y[:,0]**3).mean()
    alignment=np.corrcoef(y[:,1],anchor)[0,1]
    assert min(abs(moment),abs(alignment))>=1e-8
    w*=np.sign([moment,alignment])
    z=x@w
    assert np.max(abs(z.mean(0)))<1e-9 and np.max(abs(z.T@z/len(x)-np.eye(2)))<1e-9
    assert (z[:,0]**3).mean()>0 and np.corrcoef(z[:,1],anchor)[0,1]>0
    stats=dict(variance=(d[:2]/np.trace(gram)).tolist(),gaps=gaps.tolist(),
               skew=abs(moment),orientation=abs(alignment))
    return w,z,stats,gram


def main():
    assert not any(p.exists() for p in (CAL,MODEL,PIN))
    start=time.process_time()
    train=ROOT/'s28-train.json'
    assert sha(train)=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    meta=json.loads(train.read_text())
    assert meta['source']==code(ROOT/'s28_source.py')
    assert meta['code']==code(ROOT/'s28_collect.py')
    X,H=[],[]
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
            H.append(f['H'])
    X,H=np.stack(X),np.stack(H)
    assert X.shape==(24,230,257) and H.shape==(24,230,1280) and H.dtype==np.float32
    with CAL.open('xb') as out:
        np.savez_compressed(out,X=X,H=H)
    a,h=X.reshape(-1,257),H.reshape(-1,1280).astype(float)
    assert np.min(a.sum(1))>0
    anchor=-np.average(np.arange(257)[None,:]*a,axis=1)/a.mean(1)
    wa,ya,sta,_=components(a-a.mean(0),anchor)
    hc=h-h.mean(0)
    wh,yh,sth,g=components(hc,ya[:,1])
    reg=.1*np.trace(g)/1280
    g+=reg*np.eye(1280)
    rhs=hc.T@ya
    wx=np.linalg.solve(g,rhs)
    residual=np.linalg.norm(g@wx-rhs)/np.linalg.norm(rhs)
    assert np.isfinite(wx).all() and residual<1e-8 and reg>0
    ref=np.stack([(src@w).mean(0) for src,w in ((h,wh),(h,wx),(a,wa))])
    with MODEL.open('xb') as out:
        np.savez(out,H=wh,X=wx,A=wa,ref=ref,bias=np.array([1.,0.]),reg=reg)
    stamp=dict(training=sha(train),fit=code(Path(__file__)),acoustic=code(ROOT/'s42_acoustic.py'),
               examples=sha(CAL),weights=sha(MODEL),count=len(a),reg=reg,residual=residual,
               H=sth,A=sta,cpu=time.process_time()-start)
    with PIN.open('x') as f:
        json.dump(stamp,f,indent=2,allow_nan=False)
    print('Sealed S42 calibration',len(h),'frames, residual',residual,sha(PIN))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
