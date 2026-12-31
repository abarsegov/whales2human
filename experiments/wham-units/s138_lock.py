"""S138 lock automatic time anchors and anonymous signal vectors."""
from pathlib import Path
import io,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s136_fit import array
from s138_common import ROOT,index,groups,pins,output,encode,read,digest,US


def extract():
    from s138_preflight import manifest,digest as wavhash
    from s138_source import SHIFTS,grid
    from s89_lock import ears,weight
    from s107_extract import weights
    pre=manifest()
    seal=read('s138-seal.json')
    assert seal['preflight']==digest('s138-preflight.json') and len(seal['files'])==8
    assert 0<seal['seconds']<3600
    idx=index()
    bank={}
    blind=[]
    for d in range(8):
        file=f's138-chunk-{d:02d}.npz'
        assert digest(file)==seal['files'][file]
        with np.load(ROOT/file,allow_pickle=False) as z:
            assert len(z.files)==457
            for r in range(2):
                blind.append(groups(idx,d,r))
                for c,j in np.ndindex(19,2):
                    i=int(idx[d,c,j,r])
                    prefix=str(i)+'_'
                    assert wavhash(z[prefix+'x'])==pre['pairs'][i][0]
                    for a in ('wh','ac'):
                        t=z[prefix+a]
                        assert np.all(np.diff(t)>0)
                        bank[prefix+a]=t
                for cset in [list(range(18)),[18]]:
                    tracks=[bank[f'{idx[d,c,j,r]}_{a}'] for c in cset for j in range(2) for a in ('wh','ac')]
                    valid=len(set(map(len,tracks)))==1 and len(tracks[0])>=10
                    valid=valid and np.ptp(np.stack(tracks),axis=0).max()<=70*US
                    if cset==[18]:
                        assert not valid
                    else:
                        assert valid and len(tracks[0])==30
                for j,k in enumerate(SHIFTS):
                    ids=idx[d,:18,j,r]
                    def anchor(a):
                        return np.median(np.stack([bank[f'{i}_{a}'] for i in ids]),axis=0).astype(np.int64)
                    w,u=anchor('wh'),anchor('ac')
                    for i in ids:
                        prefix=str(i)+'_'
                        h=z[prefix+'h'].astype(float)
                        codec=z[prefix+'d'].astype(float)
                        for label,a,t in [('H',h,w),('M',h,bank[prefix+'wh']),('D',codec,w)]:
                            diff,total=weights(grid(k),t)
                            assert np.max(abs(diff-weight(grid(k),t)))<1.e-9
                            bank[prefix+label]=np.column_stack((diff@a,total@a))
                        bank[prefix+'U']=ears(z[prefix+'x'],u,k)[0]
    assert len(bank)==608*2+576*4
    assert len(np.unique(blind))==576
    output('s138-groups.npy',array(np.stack(blind)))
    with (ROOT/'s138-events.npz').open('xb') as f:
        np.savez_compressed(f,**bank)


def main():
    start=time.process_time()
    code=pins(True)
    extract()
    data=dict(code=code,groups=digest('s138-groups.npy'),seal=digest('s138-seal.json'),events=digest('s138-events.npz'))
    output('s138-lock.json',encode(data))
    print('PASS S138 lock',digest('s138-lock.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
