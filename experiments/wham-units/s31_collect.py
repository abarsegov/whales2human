"""S31. Seal training offsets, then capture raw linear projections on new inputs."""
from pathlib import Path
import sys
import json
import time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s28_collect import (previous,clock,capture,Encoder,DIGESTS,FIR,FIT,TRAIN,STAMP,CACHE,
                         RATE,DEN,ADVANCE,CUT,digest,sha,code)
import s31_source as src

PROBES=('H','HR','D')
VIEWS=('A','B','E','R')
REF=ROOT/'s31-ref.json'
RAW=ROOT/'s31-raw.npz'
SEAL=ROOT/'s31-seal.json'
SOURCE='9fe0a8cb6c72bbaf68dd6820864029e73dca803d93a8b202ebd67bbeabfc15fa'
PIN='a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29'


def training():
    assert sha(TRAIN)=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    assert sha(STAMP)=='e5f48e4cc1185e478c2db6f26b31a90dfbf16860d681dc7f54e45dfc63fedd74'
    assert sha(FIT)==PIN
    with np.load(FIT,allow_pickle=False) as f:
        w={k:f[k] for k in (*PROBES,'bias')}
    before=previous()
    last=ROOT/'s29-seal.json'
    assert sha(last)=='49a45df6afe6cc749baaa1848ff4efbc06779b08aa6890ce62364c5fa9dab63a'
    recent=json.loads(last.read_text())
    assert len(recent['entries'])==504
    before.update(r['input'] for r in recent['entries'])
    more=ROOT/'s30-seal.json'
    assert sha(more)=='c4a5196a49e1f4a0913d2a4f27fec4049474a60c6ca5da11a352faec7aadea07'
    before.update(r['input'] for r in json.loads(more.read_text())['entries'])
    train=json.loads(TRAIN.read_text())['training']
    for row in [*train,*json.loads(STAMP.read_text())['test']]:
        before.add(row['input'])
    values=[]
    for i,r in enumerate(train):
        assert i==r['draw'] and r['case']=='Train' and r['view']=='A'
        path=CACHE/r['file']
        assert sha(path)==r['sha']
        with np.load(path,allow_pickle=False) as f:
            values.append(np.stack([f[k[0]].astype(float)@w[k] for k in PROBES],axis=1))
    z=np.vstack(values)
    assert z.shape==(5520,3,2) and np.isfinite(z).all()
    ref=z.mean(0)
    pinned=ROOT/'s29-ref.json'
    assert sha(pinned)==recent['ref']
    assert np.array_equal(ref,json.loads(pinned.read_text())['ref'])
    stamp=dict(training=sha(TRAIN),fit=PIN,ref=ref.tolist(),bias=w['bias'].tolist(),
               source=SOURCE,code=code(Path(__file__)))
    with REF.open('x') as f:
        json.dump(stamp,f,indent=2)
    return before,w,sha(REF)


def records(i):
    waves,fp,error=src.render(i)
    views=('A','B','E','R')
    for c in src.cases(i):
        for view in views:
            pressure=waves[c][{'A':0,'B':1,'E':0,'R':2}[view]]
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
                      interior=digest(middle.tobytes()))
            yield x,p,info


def main():
    start=time.monotonic()
    assert not any(f.exists() for f in (RAW,SEAL,REF))
    for name,pin in {**DIGESTS,'s31_source.py':SOURCE,
                     's28_collect.py':'381237bffca6efe33f178c06f07a0cadf7a281df4e2256d00d753e00427f7f04'}.items():
        assert code(ROOT/name)==pin
    assert np.array_equal(src.FIR,FIR) and ADVANCE==7000
    prior,w,fixed=training()
    print('References sealed',fixed,flush=True)
    model=Encoder('cuda')
    eng=src.render(44)[0]
    batch=np.stack([eng[c][0][RATE:11*RATE] for c in ('Plus','Minus')])
    a,t=capture(model,batch,False)
    b,u=capture(model,batch,False)
    assert np.array_equal(t,u) and all(np.array_equal(a[k],b[k]) for k in a)
    print('Engineering pair and pooling agree',flush=True)
    pending={False:[],True:[]}
    rows=[]
    raw=np.full((720,4,230,2),np.nan)
    order=[(i,c,v) for i in range(44) for c in src.cases(i) for v in VIEWS]
    assert len(set(order))==len(order)==720
    draws,middle={},{}
    ticks=np.stack([clock(v==2)[1] for v in range(4)])
    worst=0.
    for i in range(44):
        for x,p,r in records(i):
            assert r['input'] not in prior and draws.setdefault(i,r['matched'])==r['matched']
            prior.add(r['input'])
            if r['view'] in ('A','E'):
                assert middle.setdefault((i,r['case']),r['interior'])==r['interior']
            early=r['view']=='E'
            pending[early].append((x,p,r))
            if len(pending[early])!=2:
                continue
            pair=pending[early]
            pending[early]=[]
            feats,grid=capture(model,np.stack([e[0] for e in pair]),early)
            for j,(_,power,meta) in enumerate(pair):
                idx=order.index((meta['draw'],meta['case'],meta['view']))
                assert np.array_equal(grid,ticks[VIEWS.index(meta['view'])])
                row=raw[idx]
                assert np.isnan(row).all()
                for n,key in enumerate(PROBES):
                    z=feats[key[0]][j].astype(np.float64)
                    proj=z@w[key]
                    alt=np.einsum('tk,kd->td',z,w[key],optimize=False)
                    centered=(z-z.mean(0))@w[key]+w['bias']
                    local=proj-proj.mean(0)+w['bias']
                    worst=max(worst,float(abs(proj-alt).max()),float(abs(centered-local).max()))
                    assert worst<1e-8
                    row[n]=proj
                row[3]=power
                rows.append(meta)
        if (i+1)%6==0:
            print('draws',i+1,'records',len(rows),'seconds',round(time.monotonic()-start,1),flush=True)
        assert time.monotonic()-start<3600
    assert all(not q for q in pending.values()) and np.isfinite(raw).all()
    assert len(rows)==720 and len(set(draws.values()))==44 and len(middle)==180
    rows.sort(key=lambda r:order.index((r['draw'],r['case'],r['view'])))
    assert [(r['draw'],r['case'],r['view']) for r in rows]==order
    assert sha(REF)==fixed and sha(FIT)==PIN
    with RAW.open('xb') as f:
        np.savez_compressed(f,raw=raw,ticks=ticks)
    stamp=dict(ref=fixed,raw=sha(RAW),entries=rows,projection_error=worst,
               seconds=time.monotonic()-start,bytes=RAW.stat().st_size)
    assert stamp['bytes']<64*2**20 and stamp['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed S31',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1,user_api='blas'):
        main()
