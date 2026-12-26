"""Independent numerical S28 replay from original frame caches, without a model."""
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.linalg import solve
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s28_source as src


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(rows):
    old=None
    for item in rows:
        i,view,c=item['draw'],item['view'],item['case']
        if i!=old:
            waves,fp,en=src.render(i)
            old=i
        assert fp==item['matched'] and en==item['energy']
        first=9000 if view=='E' else 16000
        raw=waves[c][int(view=='B')]
        native=raw[first:first+160000]
        assert hashlib.sha256(native.tobytes()).hexdigest()==item['input']
        assert hashlib.sha256(raw[96000:160000].tobytes()).hexdigest()==item['interior']
        nums=[first*88200+(j*2+1)*768*16000 for j in range(575)]
        nums=np.array([v for v in nums if 96000*88200<=v<160000*88200])
        x=np.stack([raw[round(int(v)/88200)-256:round(int(v)/88200)+256] for v in nums])
        power=np.abs(np.fft.fft(x,axis=-1))**2
        total=power[:,64:241].sum(-1)
        contrast=2*power[:,64:152].sum(-1)-total
        target=np.stack((total,contrast),axis=1)/total.mean()
        path=ROOT/'s28_cache'/item['file']
        assert sha(path)==item['sha']
        with np.load(path,allow_pickle=False) as f:
            assert np.array_equal(f['ticks'],nums) and np.max(abs(f['P']-target))<1e-11
            block={a:f[a].astype(float) for a in ('H','D')}
        for a in block:
            block[a]-=np.mean(block[a],axis=0)
        yield item,block,target


def main():
    start=time.process_time()
    train,seal,fit,report=[ROOT/n for n in ('s28-train.json','s28-seal.json','s28-fit.npz','s28-tracks.npz')]
    lock=json.loads((ROOT/'s28-lock.json').read_text())
    test=json.loads(seal.read_text())
    meta=json.loads(train.read_text())
    assert sha(seal)==lock['seal'] and sha(fit)==lock['fit']==test['fit']==meta['fit']
    assert sha(report)==lock['data'] and sha(train)==test['training']
    samples=meta['training']+test['test']
    assert len(samples)==len({x['input'] for x in samples})==312
    assert len({x['matched'] for x in samples})==48
    assert [r['draw'] for r in meta['training']]==list(range(24))
    assert all(r['case']=='Train' and r['view']=='A' for r in meta['training'])
    gram={a:np.zeros((d,d)) for a,d in [('H',1280),('D',32)]}
    rhs={a:np.zeros((d,2)) for a,d in [('H',1280),('HR',1280),('D',32)]}
    training=list(read_rows(meta['training']))
    bias=sum(y.sum(0) for _,_,y in training)/sum(len(y) for _,_,y in training)
    for _,x,y in training:
        for a in gram:
            gram[a]+=x[a].T@x[a]
            rhs[a]+=x[a].T@(y-bias)
        s=len(y)//2
        shuffled=np.concatenate((y[-s:],y[:-s]))
        rhs['HR']+=x['H'].T@(shuffled-bias)
    params={}
    with np.load(fit,allow_pickle=False) as f:
        assert np.max(abs(bias-f['bias']))<1e-11
        for a in rhs:
            m=gram[a[0]].copy()
            m.flat[::len(m)+1]+=.1*m.diagonal().mean()
            params[a]=solve(m,rhs[a],assume_a='pos')
            assert np.linalg.norm(m@f[a]-rhs[a])/np.linalg.norm(rhs[a])<1e-8
            assert np.max(abs(params[a]-f[a]))<1e-8
    with np.load(report,allow_pickle=False) as f:
        pred=f['pred']
        arms=list(f['arms'])
    error=0.
    covered=set()
    for row,x,y in read_rows(test['test']):
        i=row['draw']-24
        v=['A','B','E'].index(row['view'])
        c=src.CASES.index(row['case'])
        assert 0<=i<24
        covered.add((i,c,v))
        for j,a in enumerate(arms):
            recalculated=y if a=='P' else x[a[0]]@params[a]+bias
            error=max(error,float(np.max(abs(pred[i,c,v,j,:len(y)]-recalculated))))
    cpu=time.process_time()-start
    assert cpu<900 and error<1e-8 and len(covered)==288
    print('PASS 312 inputs and targets, three fits, 1152 predictions. Max error',error,'CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
