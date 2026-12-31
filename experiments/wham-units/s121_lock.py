"""S121 label-free reconstruction and calibration. No law or delay lookup."""
from pathlib import Path
import sys,io,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,ARMS,read,digest,output,tab,encode,sources
PRIOR='95426aebc10837b79365fe11136f742ffba04330358dc48c883c019396d90357'
AXIS='1e5344ff0edbebf98228d1acca691b117099a914007e9f251d5899d967c2addf'
MODES='GCRZ'
CODE=['s121-plan.md','s121_lock.py','s121_score.py','s121_examples.py']


def pins(large):
    assert digest('s112-lock.json')==AXIS and digest('s120-ledger.json')==PRIOR
    spec=read('s112-lock.json')
    prev=read('s120-ledger.json')
    assert prev['prior']==digest('s119-ledger.json')
    assert read('s119-ledger.json')['lock']==digest('s119-lock.json')
    assert read('s119-lock.json')['code']['s119_core.py']==digest('s119_core.py')
    assert prev['code']['s120_core.py']==digest('s120_core.py')
    assert prev['outputs']['s120-gates.json']==digest('s120-gates.json')
    gate=read('s120-gates.json')
    assert not gate['release'] and not gate['adequate']
    assert spec['projections']==digest('s112-blind.npz')
    assert sources(large)==(spec['files'],spec['bulk'])
    assert ARMS=='HBDUT'
    return dict(axis=AXIS,prior=PRIOR,code={n:digest(n) for n in CODE})


def fmt(a):
    buf=io.BytesIO()
    np.save(buf,a,allow_pickle=False)
    return buf.getvalue()


def extract(p):
    fit=read('s112-lock.json')['fit']
    out=np.zeros((5,1440,30))
    with np.load(ROOT/'s107-cache.npz',allow_pickle=False) as c:
        for bank,start in [(102,0),(99,960)]:
            with np.load(ROOT/f's{bank}-events.npz',allow_pickle=False) as z:
                active=np.flatnonzero(p[f'keep{bank}'])
                for i in active:
                    for tag,arms in [('H','HB'),('D','D'),('U','U')]:
                        x=z[f'{i}_{tag}']
                        parts=[x]
                        if tag in 'HD':
                            parts.append(c[f'{bank}_{i}_{tag}'])
                        for a in arms:
                            scales=fit[a]['scales']
                            assert len(parts)==len(scales) and min(scales)>0
                            full=np.hstack([u/s for u,s in zip(parts,scales)])
                            out[ARMS.index(a),start+i]=full@p['axis'+a]
                    out[4,start+i]=z[f'{i}_T'].reshape(30)
    return out


def moments(x):
    center=x.mean(axis=-1,keepdims=True)
    delta=x-center
    spread=np.sqrt(np.mean(delta**2,axis=-1,keepdims=True))
    assert spread.min()>1.e-12
    return center,delta,spread


def adjust(x,b):
    center,delta,s= moments(x)
    return x,delta,center+delta*b/s,delta/s


def ranks(train,test):
    a=np.sort(train.ravel())
    left=np.searchsorted(a,test,'left')
    right=np.searchsorted(a,test,'right')
    return left+right-a.size,int(((test<a[0])|(test>a[-1])).sum())


def calibrate(x,y):
    b=np.sqrt(np.mean(moments(x)[2]**2))
    values=[]
    stats=[]
    for mode,tr,te in zip(MODES,adjust(x,b),adjust(y,b)):
        nums,outside=ranks(tr,te)
        values.append(nums)
        v=dict(mode=mode,train=tr.size,transfer=te.size,outside=outside)
        for label,t in [('train',tr),('test',te)]:
            u,_,s=moments(t)
            v[label+'_within']=np.sqrt(np.mean(s*s))
            v[label+'_between']=u.std()
        stats.append(v)
    return np.stack(values),stats


def main(check):
    start=time.process_time()
    log=pins(not check)
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        if check:
            raw=np.load(ROOT/'s121-raw.npy',allow_pickle=False)
        else:
            raw=extract(p)
            output('s121-raw.npy',fmt(raw),False)
        train,test=p['keep102'],p['keep99']
        assert raw.shape==(5,1440,30) and np.isfinite(raw).all()
        assert train.sum()==768 and test.sum()==384
        assert (raw[:,~np.r_[train,test]]==0).all()
        codes=np.zeros((5,4,480,30),np.int32)
        errors={}
        rows=[]
        for i,a in enumerate(ARMS):
            x=raw[i,:960][train]
            y=raw[i,960:][test]
            assert x.size==23040 and y.size==11520
            _,delta,s=moments(y)
            err=float(abs(delta/s-p[a][test]).max())
            assert err<1.e-7,(a,err)
            errors[a]=err
            v,details=calibrate(x,y)
            assert abs(v).max()<=23040
            codes[i][:,test]=v
            rows.extend(dict(arm=a,**r) for r in details)
    output('s121-ranks.npy',fmt(codes),check)
    output('s121-scales.csv',tab(rows),check)
    log.update(errors=errors,raw=digest('s121-raw.npy'),ranks=digest('s121-ranks.npy'),
               scales=digest('s121-scales.csv'))
    output('s121-lock.json',encode(log),check)
    elapsed=time.process_time()-start
    assert elapsed<1200
    print('PASS S121 global calibration lock',digest('s121-lock.json'),'worst',max(errors.values()),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
