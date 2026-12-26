"""S28. Apply frozen regression and seal peaks before reading any event labels."""
from pathlib import Path
from hashlib import sha256
import json
import time
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'s28_cache'
DATA=ROOT/'s28-tracks.npz'
LOCK=ROOT/'s28-lock.json'
ARMS=('H','HR','D','P')
CASES=('Binary','Spread','Flat','Noise')
VIEWS=('A','B','E')
DEN=88200


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def clock(v):
    x=(16000-7000*(v==2))*DEN+(2*np.arange(575)+1)*768*16000
    return x[(x>=96000*DEN)&(x<160000*DEN)]


def select(ticks,e):
    left=e>=2.
    chosen=np.zeros(len(e),dtype=np.uint8)
    while np.any(left):
        k=int(np.argmax(np.where(left,e,-np.inf)))
        chosen[k]=1
        left&=np.abs(ticks-ticks[k])>800*DEN
    return chosen


def main():
    start=time.process_time()
    assert not DATA.exists() and not LOCK.exists()
    seal=ROOT/'s28-seal.json'
    stamp=json.loads(seal.read_text())
    train=ROOT/'s28-train.json'
    assert sha(train)==stamp['training']
    meta=json.loads(train.read_text())
    for script,key in [('s28_collect.py','code'),('s28_source.py','source')]:
        assert sha256((ROOT/script).read_text('utf8').encode()).hexdigest()==meta[key]
    fit=ROOT/'s28-fit.npz'
    assert sha(fit)==stamp['fit']==meta['fit']
    with np.load(fit,allow_pickle=False) as f:
        axes={k:f[k] for k in (*ARMS[:3],'bias')}
    grids=[clock(v) for v in range(3)]
    width=max(map(len,grids))
    ticks=np.full((3,width),-1,dtype=np.int64)
    for v,grid in enumerate(grids):
        ticks[v,:len(grid)]=grid
    pred=np.zeros((24,4,3,4,width,2),dtype=np.float64)
    keep=np.zeros(pred.shape[:-1],dtype=np.uint8)
    done=set()
    for r in stamp['test']:
        i,c,v=r['draw']-24,CASES.index(r['case']),VIEWS.index(r['view'])
        assert 0<=i<24 and (i,c,v) not in done
        done.add((i,c,v))
        path=CACHE/r['file']
        assert path.name==f"{i+24:02d}-{CASES[c]}-{VIEWS[v]}.npz" and sha(path)==r['sha']
        with np.load(path,allow_pickle=False) as f:
            x={k:f[k].astype(float) for k in ('H','D','P')}
            assert np.array_equal(grids[v],f['ticks'])
        n=len(grids[v])
        for a,k in enumerate(ARMS):
            z=x[k[0]]
            values=z if k=='P' else (z-z.mean(0))@axes[k]+axes['bias']
            assert values.shape==(n,2) and np.isfinite(values).all()
            pred[i,c,v,a,:n]=values
            keep[i,c,v,a,:n]=select(grids[v],values[:,0])
    assert len(done)==288
    with DATA.open('xb') as f:
        np.savez_compressed(f,arms=np.array(ARMS),cases=np.array(CASES),views=np.array(VIEWS),
                            ticks=ticks,pred=pred,keep=keep)
    cpu=time.process_time()-start
    assert cpu<180
    with LOCK.open('x') as f:
        json.dump(dict(data=sha(DATA),seal=sha(seal),fit=sha(fit),cpu=cpu,frames=list(map(len,grids))),f,indent=2)
    print('S28 sealed 1152 tracks and selections',sha(DATA),'CPU seconds',round(cpu,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
