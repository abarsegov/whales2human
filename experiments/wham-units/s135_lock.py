"""S135 blind lock of uncentered scalar observations and detector times."""
from pathlib import Path
import io,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s135_common import ROOT,PRED,index,pins,output,encode,read,digest,ranks,US


def project(bank):
    axes=np.load(ROOT/'s122-axes.npy',allow_pickle=False)
    params=read('s122-fit.json')
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        u=p['axisU']
    scale=read('s112-lock.json')['fit']['U']['scales'][0]
    def coefficient(i,j,w):
        return axes[i,j,:2*w]/np.repeat(params[i]['scales'],w)
    weights=np.stack([coefficient(0,j,1280) for j in (0,1)])
    dc=coefficient(4,1,32)
    size=max([30]+[len(bank[f'{i}_{a}']) for i in range(288) for a in ('wh','ac')])
    raw=np.full((5,288,size),np.nan)
    stamps=np.full((288,2,size),-1,dtype=np.int64)
    for i in range(288):
        row=lambda s:bank[f'{i}_{s}']
        for j,n in enumerate(('wh','ac')):
            t=row(n)
            assert np.all(np.diff(t)>0) and np.all(t>0)
            stamps[i,j,:len(t)]=t
        h=np.hstack([row('H'),row('HS')])
        d=np.hstack([row('D'),row('DS')])
        assert len(h)==len(d)==len(row('wh'))
        a=len(row('ac'))
        raw[:2,i,:len(h)]=weights@h.T
        raw[2,i,:a]=(row('U')/scale)@u
        raw[3,i,:len(d)]=d@dc
        raw[4,i,:a]=row('T').ravel()
    assert np.array_equal(np.isfinite(raw),stamps[:,[0,0,1,0,1]].transpose(1,0,2)>0)
    return raw,stamps


def extract():
    from s135_preflight import manifest,digest as wavhash
    from s135_source import SHIFTS,grid
    from s89_lock import ears,weight
    from s107_extract import weights
    pre=manifest()
    seal=read('s135-seal.json')
    assert seal['preflight']==digest('s135-preflight.json') and len(seal['files'])==24
    assert 0<seal['seconds']<3600
    # The anonymous identifier supplies only the placement clock here.
    slots=np.empty(288,dtype=int)
    idx=index()
    for j,k in enumerate(SHIFTS):
        slots[idx[:,:,j,:].ravel()]=k
    bank={}
    for d in range(24):
        file=f's135-chunk-{d:02d}.npz'
        assert digest(file)==seal['files'][file]
        with np.load(ROOT/file,allow_pickle=False) as z:
            assert len(z.files)==73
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
    with (ROOT/'s135-events.npz').open('xb') as f:
        np.savez_compressed(f,**bank)
    raw,stamps=project(bank)
    with (ROOT/'s135-observations.npz').open('xb') as f:
        np.savez_compressed(f,raw=raw,times=stamps)
    return raw


def main(check):
    start=time.process_time()
    code=pins(not check)
    if check:
        with np.load(ROOT/'s135-observations.npz',allow_pickle=False) as z:
            raw=z['raw']
        prior=read('s135-lock.json')
        seal=prior['seal']
        eventhash=prior['events']
    else:
        raw=extract()
        seal=digest('s135-seal.json')
        eventhash=digest('s135-events.npz')
    b=io.BytesIO()
    np.save(b,ranks(raw),allow_pickle=False)
    output('s135-ranks.npy',b.getvalue(),check)
    data=dict(code=code,seal=seal,events=eventhash,observations=digest('s135-observations.npz'),
              ranks=digest('s135-ranks.npy'))
    output('s135-lock.json',encode(data),check)
    print('PASS S135 lock',digest('s135-lock.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
