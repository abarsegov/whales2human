"""S137 blind lock of unedited detector outputs and detector times."""
from pathlib import Path
import io,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s137_common import ROOT,index,pins,output,encode,read,digest,US


def extract():
    from s137_preflight import manifest,digest as wavhash
    from s137_source import SHIFTS,grid
    from s89_lock import ears,weight
    from s107_extract import weights
    pre=manifest()
    seal=read('s137-seal.json')
    assert seal['preflight']==digest('s137-preflight.json') and len(seal['files'])==36
    assert 0<seal['seconds']<3600
    # The anonymous identifier supplies only the placement clock here.
    slots=np.empty(288,dtype=int)
    idx=index()
    for j,k in enumerate(SHIFTS):
        slots[idx[:,:,j,:].ravel()]=k
    bank={}
    for d in range(36):
        file=f's137-chunk-{d:02d}.npz'
        assert digest(file)==seal['files'][file]
        with np.load(ROOT/file,allow_pickle=False) as z:
            assert len(z.files)==49
            for i in sorted(int(key.split('_')[0]) for key in z.files if key.endswith('_x')):
                base=str(i)+'_'
                assert base+'wh' not in bank
                k=int(slots[i])
                x,wh,ac=(z[base+n] for n in ('x','wh','ac'))
                assert wavhash(x)==pre['pairs'][i][0]
                bank[base+'wh']=wh
                bank[base+'ac']=ac
                diff,total=weights(grid(k),wh)
                assert np.max(abs(diff-weight(grid(k),wh)),initial=0)<1.e-9
                for key in ('H','D'):
                    arr=z[base+key.lower()].astype(float)
                    bank[base+key]=diff@arr
                    bank[base+key+'S']=total@arr
                bank[base+'U']=ears(x,ac,k)[0] if len(ac) else np.empty((0,4))
                step=np.diff(ac)/US
                bank[base+'T']=np.r_[np.median(step) if step.size else 0.,step][:len(ac),None]
    assert len(bank)==288*8
    with (ROOT/'s137-events.npz').open('xb') as f:
        np.savez_compressed(f,**bank)


def main():
    start=time.process_time()
    code=pins(True)
    extract()
    data=dict(code=code,seal=digest('s137-seal.json'),events=digest('s137-events.npz'))
    output('s137-lock.json',encode(data))
    print('PASS S137 lock',digest('s137-lock.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
