"""S112 lock of one-recording projections. Only training needs matched grouping."""
import sys,time
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,WIDTH,TICK,sources,index,digest,encode,output

def layout(bank,z,saved):
    n=960 if bank==102 else 480
    assert len(z.files)==8*n
    times=np.full((n,2,30),-1,dtype=np.int64)
    counts=np.zeros((n,2),dtype=np.int32)
    keep=np.zeros(n,dtype=bool)
    for i in range(n):
        for j,channel in enumerate(('wh','ac')):
            t=z[f'{i}_{channel}']
            assert t.ndim==1 and t.dtype==np.int64 and len(t)<=30 and (np.diff(t)>0).all()
            counts[i,j]=len(t)
            times[i,j,:len(t)]=t
    blocks=[]
    for rendering in index(bank).transpose(0,3,1,2).reshape(48,5,-1):
        accepted=[]
        for ids in sorted(map(tuple,rendering.tolist())):
            rows=list(ids)
            m=int(counts[rows].min())
            if m<10 or counts[rows].max()!=m:
                continue
            if np.ptp(times[rows,:,:m].reshape(-1,m),axis=0).max()>70*TICK:
                continue
            assert m==30
            keep[rows]=True
            accepted.append(rows)
        assert len(accepted)==4
        blocks.append(accepted)
    saved[f'times{bank}']=times
    saved[f'counts{bank}']=counts
    saved[f'keep{bank}']=keep
    return np.array(blocks) if bank==102 else np.flatnonzero(keep)


def extract(z,c,b,tag,ids):
    width=WIDTH[tag]
    chunks=2 if tag in 'HD' else 1
    out=np.empty((len(ids),30,width*chunks))
    for n,i in enumerate(ids):
        out[n,:,:width]=z[f'{i}_{tag}']
        if chunks==2:
            out[n,:,width:]=c[f'{b}_{i}_{tag}']
    assert np.isfinite(out).all()
    out-=out.mean(axis=1,keepdims=True)
    return out


def train(x):
    # rendering, version, placement, event, feature
    k=x.shape[-1]
    each=x.size//(k*4)
    stack=x.reshape(-1,k)
    avg=x.mean(axis=2).reshape(-1,k)
    t=stack.T@stack/(4*each)
    a=(4*(avg.T@avg/each)-t)/3
    ridge=float(np.trace(t)/k)
    assert ridge>0 and np.isfinite(ridge)
    values,vecs=eigh(a,t+ridge*np.eye(k),driver='gvd')
    top=float(values[-1])
    gap=top-float(values[-2])
    assert top>0 and np.isfinite(values).all() and gap>1.e-9*abs(values).max()
    v=vecs[:,-1]
    v=v*np.sign(v[np.argmax(abs(v))])/np.linalg.norm(v)
    unreg=float((v@a@v)/(v@t@v))
    assert 0<unreg<=1+1.e-9
    return v,dict(leading=top,ridge=ridge,gap=gap,unpenalized=unreg)


def predict(y,v):
    u=y@v
    rms=np.sqrt(np.mean(u*u,axis=-1,keepdims=True))
    assert rms.min()>1e-12 and np.isfinite(u).all()
    return u/rms


def main(check):
    start=time.process_time()
    files,bulk=sources(True)
    if not check:
        output('s112-start.json',encode(dict(files=files,bulk=bulk)),False)
    saved={}
    report={}
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as tr, np.load(
            ROOT/'s99-events.npz',allow_pickle=False) as te, np.load(
            ROOT/'s107-cache.npz',allow_pickle=False) as cache:
        groups=layout(102,tr,saved)
        active=layout(99,te,saved)
        assert groups.shape==(48,4,4) and len(active)==384 and len(cache.files)==2880
        for tag in 'HDUT':
            width=WIDTH[tag]
            y=extract(te,cache,99,tag,active)
            if tag=='T':
                scores=np.zeros((480,30))
                scores[active]=predict(y,np.ones(1))
                saved['T']=scores
                continue
            x=extract(tr,cache,102,tag,groups.ravel())
            scales=[]
            for j in range(0,x.shape[-1],width):
                piece=x[:,:,j:j+width]
                scale=float(np.linalg.norm(piece)/np.sqrt(len(x)*30))
                assert scale>1.e-12
                scales.append(scale)
                piece/=scale
                y[:,:,j:j+width]/=scale
            x=x.reshape(48,4,4,30,-1)
            for arm in (('B','H') if tag=='H' else (tag,)):
                if arm!='B':
                    x-=x.mean(axis=1,keepdims=True)
                v,info=train(x)
                scores=np.zeros((480,30))
                scores[active]=predict(y,v)
                saved[arm]=scores
                saved['axis'+arm]=v
                report[arm]=dict(scales=scales,**info)
            del x,y
    assert (files,bulk)==sources(False)
    path=ROOT/'s112-blind.npz'
    if check:
        with np.load(path,allow_pickle=False) as ref:
            assert set(saved)==set(ref.files) and all(np.array_equal(t,ref[n]) for n,t in saved.items())
    else:
        with path.open('xb') as f:
            np.savez_compressed(f,**saved)
    doc=dict(files=files,bulk=bulk,fit=report,projections=digest(path.name))
    output('s112-lock.json',encode(doc),check)
    cpu=time.process_time()-start
    assert cpu<1800
    print('PASS S112 projection lock',digest('s112-lock.json'),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
