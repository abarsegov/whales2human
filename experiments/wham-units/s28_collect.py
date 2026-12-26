"""S28. Native frozen frames and one training-only ridge fit per probe."""
import sys
import time
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits
from s4_engine import Encoder,require,FIR,CUT,RATE,ADVANCE
from s4_collect import DIGESTS
from s22_fit import sha,code,MANIFESTS
from s12_collect import digest
import s28_source as src

CACHE=ROOT/'s28_cache'
FIT=ROOT/'s28-fit.npz'
TRAIN=ROOT/'s28-train.json'
STAMP=ROOT/'s28-seal.json'
SOURCE='80ea0a74dc826e44b114cf58025fed6b70e717def6adcd4fde6189793aa7f09f'
HISTORY='2c325699cf9e5864553cbaf2b114ac9bf5410eb924148ade3ad2b08a8fdb93b9'
DEN=88200


def previous():
    prior=set()
    for study,expected in {**MANIFESTS,'s26':'83083485f21d0453878ef97e15ac6d0b5616478340cac326e13a2ea6a3772356','s15':HISTORY,'s24':'a697bb363d707bd90ff06501b89e781c273f8d312900d69ae8236a5cc8874357','s22':'d63b1c2c53a50280695ded2e06bef6ba6fe02b2fda26de909a7580a24ef17557'}.items():
        file=ROOT/(study+'_cache')/'complete.json'
        require(sha(file)==expected,'manifest')
        prior.update(e['input'] for e in json.loads(file.read_text()))
    archive=ROOT/'s27-data.npz'
    assert sha(archive)=='813299e060131e31f1a5987e0d889cc6cffaab5c692555a8a5994340e562dc59'
    with np.load(archive,allow_pickle=False) as ar:
        prior.update(ar['input'].ravel())
    return prior


def clock(early):
    raw=(RATE-int(early)*ADVANCE)*DEN+(2*np.arange(575)+1)*768*RATE
    idx=np.flatnonzero((raw>=6*RATE*DEN)&(raw<10*RATE*DEN))
    return idx,raw[idx]


def capture(model,batch,early):
    # Observe the exact call performed by the unmodified pinned encoder.
    buf={}
    def get_frames(module,args,out):
        assert not buf
        buf['H']=out[1][9].detach().cpu().numpy().copy()
        buf['D']=args[0].transpose(1,2).contiguous().detach().cpu().numpy().copy()
    handle=model.coarse.register_forward_hook(get_frames)
    try:
        old=model.encode(batch,early)
    finally:
        handle.remove()
    idx,ticks=clock(early)
    groups=model.bins[int(early)]
    assert np.array_equal(idx,np.concatenate(groups))
    for key,d in [('H',1280),('D',32)]:
        x=buf[key]
        assert x.shape==(2,575,d) and x.dtype==np.float32 and np.isfinite(x).all()
        assert np.array_equal(np.stack([x[:,g].mean(1) for g in groups],axis=1),old[key])
        buf[key]=x[:,idx,:].copy()
    return buf,ticks


def records(i):
    waves,fp,error=src.render(i)
    views=('A',) if i<24 else ('A','B','E')
    for c in (('Train',) if i<24 else src.CASES):
        for view in views:
            pressure=waves[c][int(view=='B')]
            start=RATE-int(view=='E')*ADVANCE
            _,ticks=clock(view=='E')
            centers=np.rint(ticks/DEN).astype(int)
            segments=pressure[centers[:,None]+np.arange(-256,256)]
            power=abs(np.fft.rfft(segments,axis=1))**2
            low=power[:,64:152].sum(1)
            high=power[:,152:241].sum(1)
            p=np.column_stack((low+high,low-high))/(low+high).mean()
            x=pressure[start:start+CUT].copy()
            middle=pressure[6*RATE:10*RATE]
            offset=6*RATE-start
            assert np.array_equal(middle,x[offset:offset+4*RATE])
            assert np.isfinite(p).all() and abs(p[:,0].mean()-1)<1e-12
            info=dict(draw=i,case=c,view=view,matched=fp,energy=error,input=digest(x.tobytes()),
                      interior=digest(middle.tobytes()),file=f'{i:02d}-{c}-{view}.npz')
            yield x,p,info


def collect(model,indices,start,prior):
    rows=[]
    seen={}
    middle={}
    pending={False:[],True:[]}
    for i in indices:
        for item in records(i):
            x,p,r=item
            assert r['input'] not in prior and seen.setdefault(i,r['matched'])==r['matched']
            prior.add(r['input'])
            if r['view']!='B':
                assert middle.setdefault((i,r['case']),r['interior'])==r['interior']
            early=r['view']=='E'
            pending[early].append(item)
            if len(pending[early])!=2:
                continue
            pair=pending[early]
            pending[early]=[]
            feats,ticks=capture(model,np.stack([k[0] for k in pair]),early)
            for j,(_,power,info) in enumerate(pair):
                path=CACHE/info['file']
                with path.open('xb') as f:
                    np.savez(f,H=feats['H'][j],D=feats['D'][j],P=power,ticks=ticks)
                info['sha']=sha(path)
                rows.append(info)
        if i in (11,23,29,35,41,47):
            print('through draw',i,'batch inputs',len(rows),'seconds',round(time.monotonic()-start,2),flush=True)
        assert time.monotonic()-start<3600
    assert all(not g for g in pending.values()) and len(set(seen.values()))==len(indices)
    return rows


def fit(train):
    start=time.process_time()
    xx={'H':[],'D':[]}
    y=[]
    ry=[]
    assert [r['draw'] for r in train]==list(range(24))
    for r in train:
        path=CACHE/r['file']
        assert r['case']=='Train' and r['view']=='A' and r['sha']==sha(path)
        with np.load(path,allow_pickle=False) as f:
            for a in xx:
                z=f[a].astype(float)
                xx[a].append(z-z.mean(0))
            y.append(f['P'])
            ry.append(np.roll(y[-1],len(y[-1])//2,axis=0))
    y,ry=map(np.vstack,(y,ry))
    maps={'bias':y.mean(0)}
    checks={}
    for a in ('H','HR','D'):
        X=np.vstack(xx[a[0]])
        target=ry if a=='HR' else y
        gram=X.T@X
        reg=.1*np.trace(gram)/gram.shape[0]
        gram+=np.eye(len(gram))*reg
        rhs=X.T@(target-maps['bias'])
        maps[a]=np.linalg.solve(gram,rhs)
        err=np.linalg.norm(gram@maps[a]-rhs)/np.linalg.norm(rhs)
        assert reg>0 and err<1e-8 and np.isfinite(maps[a]).all()
        checks[a]=dict(ridge=reg,residual=err)
    with FIT.open('xb') as f:
        np.savez(f,**maps)
    meta=dict(training=train,fit=sha(FIT),checks=checks,frames=len(y),
              cpu=time.process_time()-start,source=SOURCE,code=code(Path(__file__)))
    assert meta['cpu']<120
    with TRAIN.open('x') as f:
        json.dump(meta,f,indent=2)
    return sha(TRAIN),meta['fit']


def main():
    start=time.monotonic()
    require(__debug__,'assertions required')
    for n,h in {**DIGESTS,'s28_source.py':SOURCE}.items():
        assert code(ROOT/n)==h,n
    assert np.array_equal(FIR,src.FIR) and ADVANCE==7000
    assert not any(x.exists() for x in (CACHE,FIT,TRAIN,STAMP))
    prior=previous()
    CACHE.mkdir()
    model=Encoder('cuda')
    sample=src.render(48)[0]
    batch=np.stack([sample[c][0,RATE:11*RATE] for c in ('Binary','Spread')])
    a,t=capture(model,batch,False)
    b,u=capture(model,batch,False)
    assert np.array_equal(t,u) and all(np.array_equal(a[k],b[k]) for k in a)
    print('Native frames match the S4 pool, repeated pair agrees',flush=True)
    train=collect(model,range(24),start,prior)
    training,fit_hash=fit(train)
    print('Sealed fits',fit_hash,flush=True)
    test=collect(model,range(24,48),start,prior)
    assert len(train)==24 and len(test)==288 and sha(TRAIN)==training and sha(FIT)==fit_hash
    assert len(set(x['matched'] for x in train+test))==48
    size=sum(x.stat().st_size for x in [*CACHE.iterdir(),TRAIN,FIT])
    meta=dict(test=test,training=training,fit=fit_hash,seconds=time.monotonic()-start,bytes=size)
    assert meta['seconds']<3600 and size<490*2**20
    with STAMP.open('x') as f:
        json.dump(meta,f,indent=2)
    print('S28 complete',sha(STAMP),size)


if __name__=='__main__':
    with threadpool_limits(limits=1,user_api='blas'):
        main()
