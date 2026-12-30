"""Additional CPU integrity check, reconstruct frozen peak times from stored tracks."""
from fractions import Fraction as F
from pathlib import Path
import json,sys,time
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s89_checks import derive_clock
from s59_source import sha


def peaks(x,ticks):
    assert x.shape==(459,) and np.isfinite(x).all()
    score=x-np.mean(x)+1.
    blocked=np.zeros(len(x),bool)
    for i in np.argsort(-score,kind='stable'):
        if score[i]<2:
            break
        if blocked[i]:
            continue
        blocked|=np.abs(ticks-ticks[i])<=800*88200
        offset=F(0)
        if 0<i<len(x)-1:
            l,b,r=map(F.from_float,map(float,x[i-1:i+2]))
            if b>=max(l,r) and b+b>l+r:
                offset=F(int(ticks[i+1]-ticks[i]),2)*(r-l)/(b+b-l-r)
        yield int(ticks[i])+round(offset)


def main():
    start=time.process_time()
    seal=json.loads((ROOT/'s89-seal.json').read_text())
    truth=ROOT/'s89-truth.json'
    assert sha(truth)==seal['truth']
    table=np.array(json.loads(truth.read_text())['index'])
    checked=set()
    for d in range(24):
        path=ROOT/f's89-chunk-{d:02d}.npz'
        assert sha(path)==seal['files'][path.name]
        with np.load(path,allow_pickle=False) as archive:
            for c,j,r in np.ndindex(4,4,2):
                i=table[d,c,j,r]
                ticks=np.array(derive_clock((0,3,256,259)[j])[0])
                y=sorted(peaks(archive[f'{i}_track'],ticks))
                assert np.array_equal(y,archive[f'{i}_wh'])
                checked.add(i)
    assert len(checked)==768
    print('PASS 768 exact peak tracks CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    main()
