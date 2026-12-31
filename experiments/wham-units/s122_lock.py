"""S122 fit exactly two ordered directions, with independent split fits."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,digest,read,output,encode,index
from s112_lock import layout
from s121_lock import fmt,ranks,pins as previously
PRIOR='595b32390543dc69175b8128d75dc92ccb5643cba2ca0c25533e231d422f885d'
CODE=['s122-plan.md','s122_lock.py','s122_score.py','s122_examples.py']
ARMS=['H1','H2','E2','L2','B2','D2']


def pins(large):
    assert digest('s121-ledger.json')==PRIOR
    prev=read('s121-ledger.json')
    assert prev['lock']==digest('s121-lock.json')
    lock=read('s121-lock.json')
    assert all(lock[n]==v for n,v in previously(large).items())
    for n,h in [('s121-raw.npy',lock['raw']),('s121-ranks.npy',lock['ranks']),
                ('s121-gates.json',prev['outputs']['s121-gates.json'])]:
        assert digest(n)==h
    verdict=read('s121-gates.json')
    assert verdict['folded'] and not verdict['signed'] and not verdict['mechanism']
    return dict(previous=PRIOR,code={n:digest(n) for n in CODE})


def pencil(a,b):
    k=len(a)
    values,v=eigh(a,b,subset_by_index=[k-3,k-1],driver='gvx')
    vals=values[::-1]
    assert vals[0]>0 and np.isfinite(vals).all()
    gap=min(vals[:-1]-vals[1:])/abs(vals[0])
    assert gap>1.e-9,gap
    vec=v[:,::-1][:,:2].T.copy()
    vec/=np.linalg.norm(vec,axis=1)[:,None]
    vec*=np.sign(vec[np.arange(2),abs(vec).argmax(1)])[:,None]
    return vec,vals,float(gap)


def cosine(a,b):
    return float((a@b)/(np.linalg.norm(a)*np.linalg.norm(b)))


def alignment(a,b):
    return 1 if cosine(a,b)>=0 else -1


def fit(x,matched):
    # Input is already copied, in rendering, version, placement, event, feature order.
    n=x.shape[-1]
    assert x.shape[1:4]==(4,4,30)
    x-=x.mean(3,keepdims=True)
    scales=[]
    for piece in np.split(x,2,axis=-1):
        s=float(np.linalg.norm(piece)/np.sqrt(piece.size/piece.shape[-1]))
        assert s>1.e-12
        scales.append(s)
        piece/=s
    if matched:
        x-=x.mean(1,keepdims=True)
    flat=x.reshape(-1,n)
    group=x.mean(2).reshape(-1,n)
    t=(flat.T@flat)/len(flat)
    a=(4*(group.T@group)/len(group)-t)/3
    ridge=float(np.trace(t)/n)
    vec,vals,gap=pencil(a,t+ridge*np.eye(n))
    report=dict(scales=scales,ridge=ridge,values=vals.tolist(),gap=gap)
    return vec,report


def coeff(v,rec):
    return v/np.repeat(rec['scales'],v.shape[-1]//2)


def source(p):
    axes=np.zeros((5,2,2560))
    raw=np.zeros((6,1440,30))
    info=[]
    with np.load(ROOT/'s107-cache.npz',allow_pickle=False) as c, np.load(
            ROOT/'s102-events.npz',allow_pickle=False) as tr, np.load(ROOT/'s99-events.npz',allow_pickle=False) as te:
        save={}
        groups=layout(102,tr,save)
        transfer=layout(99,te,save)
        assert groups.shape==(48,4,4) and len(transfer)==384
        assert all(np.array_equal(p[k],v) for k,v in save.items())
        active=np.r_[groups.ravel(),960+transfer]
        assert len(np.unique(active))==len(active)==1152
        for tag,width in [('H',1280),('D',32)]:
            data=np.empty((len(active),30,2*width))
            for i,key in enumerate(active):
                z,bank,j=(tr,102,key) if key<960 else (te,99,key-960)
                data[i,:,:width]=z[f'{j}_{tag}']
                data[i,:,width:]=c[f'{bank}_{j}_{tag}']
            assert np.isfinite(data).all()
            grouped=data[:768].reshape(48,4,4,30,-1)
            configs=[(0,48,True),(0,24,True),(24,48,True),(0,48,False)] if tag=='H' else [(0,48,True)]
            for lo,hi,matched in configs:
                i=len(info)
                v,rec=fit(grouped[lo:hi].copy(),matched)
                if i in (1,2):
                    v[1]*=alignment(coeff(axes[0,1],info[0]),coeff(v[1],rec))
                axes[i,:,:2*width]=v
                info.append(rec)
                if i in (0,3,4):
                    a={0:'H',3:'B',4:'D'}[i]
                    assert abs(v[0]-p['axis'+a]).max()<1e-7
                if i==0:
                    raw[0,active]=data@coeff(v[0],rec)
                raw[i+1,active]=data@coeff(v[1],rec)
            del data,grouped
    assert abs(raw[0]-np.load(ROOT/'s121-raw.npy',allow_pickle=False)[0]).max()<1e-7
    return raw,axes,info


def lock(p,raw,axes,info):
    assert raw.shape==(6,1440,30) and axes.shape==(5,2,2560)
    assert np.isfinite(raw).all() and np.isfinite(axes).all()
    train=p['keep102']
    active=p['keep99']
    assert train.sum()==768 and active.sum()==384
    assert (raw[:,~np.r_[train,active]]==0).all()
    codes=np.zeros((6,480,30),np.int32)
    first=np.zeros(960,bool)
    first[index(102)[:12].ravel()]=True
    n=[]
    for i,arm in enumerate(ARMS):
        keep=train.copy()
        if arm=='E2':
            keep&=first
        if arm=='L2':
            keep&=~first
        x=raw[i,:960][keep]
        y=raw[i,960:][active]
        assert x.size==(11520 if i in (2,3) else 23040)
        assert x.std()>0 and y.std()>0
        v,_=ranks(x,y)
        codes[i,active]=v
        n.append(x.size)
    old=np.load(ROOT/'s121-ranks.npy',allow_pickle=False)[0,0]
    assert np.array_equal(old,codes[0])
    c=[coeff(axes[i,1],info[i]) for i in range(3)]
    metric=dict(early=cosine(c[0],c[1]),late=cosine(c[0],c[2]),halves=cosine(c[1],c[2]))
    return codes,n,metric


def main(check):
    start=time.process_time()
    log=pins(not check)
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        if check:
            raw=np.load(ROOT/'s122-raw.npy',allow_pickle=False)
            axes=np.load(ROOT/'s122-axes.npy',allow_pickle=False)
            info=read('s122-fit.json')
        else:
            raw,axes,info=source(p)
            output('s122-raw.npy',fmt(raw),False)
            output('s122-axes.npy',fmt(axes),False)
            output('s122-fit.json',encode(info),False)
        codes,n,metric=lock(p,raw,axes,info)
    output('s122-ranks.npy',fmt(codes),check)
    log.update(training=n,cosines=metric,files={k:digest(k) for k in
               ['s122-raw.npy','s122-axes.npy','s122-fit.json','s122-ranks.npy']})
    output('s122-lock.json',encode(log),check)
    elapsed=time.process_time()-start
    assert elapsed<2200
    print('PASS S122 second axis lock',digest('s122-lock.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
