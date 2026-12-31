"""Lock similarities at all positions before inspecting site contrasts."""
from pathlib import Path
import numpy as np
import sys,time
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s137_common import ROOT,index,pins,output,encode,read,digest,tab,US
import s136_fit as prior


def guard():
    lock=read('s137-lock.json')
    assert lock['code']==pins() and lock['events']==digest('s137-events.npz')
    assert lock['seal']==digest('s137-seal.json')
    seal=read('s137-seal.json')
    assert seal['truth']==digest('s137-truth.json') and seal['preflight']==digest('s137-preflight.json')
    truth=read('s137-truth.json')
    ids=index()
    assert np.array_equal(truth['index'],ids)
    rows=[]
    with np.load(ROOT/'s137-events.npz',allow_pickle=False) as z:
        assert len(z.files)==2304
        for i,c,r in np.ndindex(36,2,2):
            expected=np.array(truth['settings'][i][r]['samples'])*88200
            times=[]
            for j in range(2):
                n=int(ids[i,c,j,r])
                for a in ('wh','ac'):
                    t=z[f'{n}_{a}']
                    assert t.shape==(30,) and np.all(np.diff(t)>0)
                    err=int(np.max(abs(t-expected)))
                    assert err<=35*US
                    times.append(t)
                    rows.append(dict(row=i,panel='BI'[c],record=r,slot=n,ms=30*j,detector=a,
                                  count=len(t),max_error_ticks=err))
            assert np.ptp(np.stack(times),axis=0).max()<=70*US
    return rows


def versions(typ,ids):
    a=prior.views(0,ids[0],typ)
    blocks=[]
    with np.load(ROOT/'s135-events.npz',allow_pickle=False) as b, np.load(ROOT/'s137-events.npz',allow_pickle=False) as e:
        keys={'H':['H','HS'],'D':['D','DS'],'U':['U'],'T':['wh']}[typ]
        for label in keys:
            rows=[bank[str(n)+'_'+label].reshape(30,-1)
                  for bank,layout in ((b,ids[1]),(e,index().swapaxes(2,3))) for n in layout.flat]
            x=np.stack(rows).astype(float).reshape(60,2,2,2,30,-1)
            assert np.isfinite(x).all()
            if typ=='T':
                x/=prior.TIME
            else:
                x-=x.mean(axis=-2,keepdims=True)
                x/=np.sqrt((x[:12]**2).sum(axis=-1).mean())*np.sqrt(len(keys))
            blocks.append(x)
    f=np.concatenate(blocks,axis=-1)
    del blocks,rows,x
    def outputs(z,side):
        test=z[12:].reshape(-1,z.shape[-1])
        def pack(y):
            return y.reshape(len(z)-12,2,2,2,30,-1)
        if typ=='T':
            return dict(T=pack(test))
        filt=prior.projector(z[:12].mean(3).reshape(1440,-1))
        y=prior.unit(test@filt.T)
        result={typ:pack(y)}
        if typ=='H':
            result['C']=pack(prior.unit(test))
            result['R']=pack(y[:,prior.shuffle_columns()] if side else y)
        return result
    return outputs(a,0),outputs(f,1)


def paired(a,b,timing):
    z=-abs(a[...,0]-b[...,0]) if timing else (a*b).sum(-1)
    assert np.isfinite(z).all()
    return np.rint(z*prior.SCALE).astype('<i4')


def compare():
    base,ids,_=prior.inputs()
    assert base==read('s136-lock.json')['inputs']
    archive=np.load(ROOT/'s136-matrices.npy',allow_pickle=False)
    assert archive.shape==(6,2,2,2,360,360)
    data=np.empty((6,36,2,2,2,30,2,2),dtype='<i4')
    for family in ('H','D','U','T'):
        a,f=versions(family,ids)
        for method in a:
            p=prior.METHODS.index(method)
            for c,r,j in np.ndindex(2,2,2):
                left=np.argsort(prior.scramble(0,c,r,1-j))
                right=np.argsort(prior.scramble(1,c,r,j))
                home=archive[p,c,r,1-j,left,right].reshape(12,30)
                b=f[method][:,c,r,j]
                for donor in (0,1):
                    ref=a[method][:,c,r^donor,1-j]
                    old=paired(ref,b[:12],method=='T')
                    if donor==0:
                        assert np.array_equal(old,home)
                    data[p,:,c,r,j,:,0,donor]=np.repeat(old,3,axis=0)
                    data[p,:,c,r,j,:,1,donor]=paired(np.repeat(ref,3,axis=0),b[12:],method=='T')
        del a,f
    return data


def main():
    tic=time.process_time()
    rows=guard()
    data=compare()
    output('s137-detectors.csv',tab(rows))
    output('s137-similarity.npy',prior.array(data))
    lock=dict(lock=digest('s137-lock.json'),baseline=digest('s136-lock.json'),
              detectors=digest('s137-detectors.csv'),similarity=digest('s137-similarity.npy'),
              methods=prior.METHODS,shape=list(data.shape),scale=prior.SCALE)
    output('s137-match.json',encode(lock))
    print('PASS S137 all-position lock',digest('s137-match.json'),'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
