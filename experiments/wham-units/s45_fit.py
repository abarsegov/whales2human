"""S45. Freeze three timing predictors on A to F. No event times used."""
import hashlib,json,sys,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
TRAIN=ROOT/'s45-training.npz'
MODEL=ROOT/'s45-model.json'
LOCK=ROOT/'s45-fit.json'
NAMES=('L3','L12','Q3')
MAP='4f413341b43879df1fc0b3ac7aa290ec13469824272d14e2fc4acd5871e4c421'
CAL='e718faea044735f7126098a822f59e67d59badef57a60227a644b1a0b63d2a4a'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def code(path):
    return hashlib.sha256(path.read_text('utf8').encode()).hexdigest()


def z(x):
    x=np.asarray(x,np.float64)
    sd=x.std(-1,keepdims=True)
    assert np.all(sd>1.e-12) and np.isfinite(x).all()
    return (x-x.mean(-1,keepdims=True))/sd


def design(a,key):
    assert key in NAMES
    blocks=np.lib.stride_tricks.sliding_window_view(z(a),25,axis=-1)
    if key=='L12':
        return blocks
    core=blocks[...,9:16]
    if key=='L3':
        return core
    i,j=np.triu_indices(7)
    return np.concatenate((core,core[...,i]*core[...,j]),axis=-1)


def solve(a,c,key):
    x=design(a,key).reshape(4944,-1)
    y=z(c)[:,12:-12].reshape(-1)
    assert x.shape==(len(y),dict(L3=7,L12=25,Q3=35)[key])
    m,s=x.mean(0),x.std(0)
    assert np.min(s)>1.e-10
    t=(x-m)/s
    intercept=y.mean()
    k=x.shape[1]
    b=np.linalg.solve(t.T@t+.01*len(y)*np.eye(k),t.T@(y-intercept))
    assert np.isfinite(b).all()
    return dict(mean=m.tolist(),sd=s.tolist(),beta=b.tolist(),intercept=float(intercept))


def predict(a,key,model):
    r=model[key]
    x=design(a,key)
    return ((x-r['mean'])/r['sd'])@r['beta']+r['intercept']


def main():
    start=time.process_time()
    if not __debug__:
        raise ValueError('Assertions required')
    assert not any(p.exists() for p in (TRAIN,MODEL,LOCK))
    prior=ROOT/'s44-acoustic.npz'
    views=ROOT/'s43-calibration.npz'
    assert sha(views)==CAL and sha(prior)==MAP
    assert sha(ROOT/'s44-calibration.json')=='a10d22b1f8b19ac87f50df4648a2116beeb1507e0df0d889f98755893857d292'
    with np.load(prior,allow_pickle=False) as w,np.load(views,allow_pickle=False) as f:
        assert np.all(f['ticks'][0]-f['ticks'][1]==3000000)
        def extract(name,w):
            x=f[name].astype(np.float64)
            y=x@w
            assert y.shape==(24,230) and abs(y-np.einsum('dts,s->dt',x,w)).max()<1e-9
            return y
        a=extract('X',w['A'][:,0])
        c=extract('F',w['C'][:,1])
    model={k:solve(a,c,k) for k in NAMES}
    with TRAIN.open('xb') as f:
        np.savez_compressed(f,a=a,c=c)
    with MODEL.open('x') as f:
        json.dump(model,f,indent=2,allow_nan=False)
    stamp=dict(source=code(Path(__file__)),calibration=CAL,maps=MAP,training=sha(TRAIN),
               model=sha(MODEL),seconds=time.process_time()-start)
    with LOCK.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed three timing models',sha(LOCK),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
