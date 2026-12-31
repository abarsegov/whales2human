"""Single frozen S91 pass, with full non-noise frames and per-draw checkpoints."""
from pathlib import Path
import sys,json,time,shutil
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s91_source import sha,panel,SHIFTS,frames,grid,order,origin,DEN
from s91_preflight import PRE,previous,manifest,digest,inventory

from s91_checks import verify_clock,verify_layout
from s59_source import RATE
SEAL=ROOT/'s91-seal.json'
TRUTH=ROOT/'s91-truth.json'
LIMIT=1500


def capture(x,hf,df,h,ticks,offset,keep):
    from s61_features import features
    track,wh,_,ac,_,err=features(x,hf,df,h,ticks,offset)
    out=dict(track=track,wh=np.asarray(wh,np.int64),ac=np.asarray(ac,np.int64))
    if keep:
        out.update(h=hf.astype('f4'),d=df.astype('f4'),x=x)
        assert np.array_equal(out['h'],hf) and np.array_equal(out['d'],df)
    return out,float(max(err))


def main():
    start=time.monotonic()
    assert not SEAL.exists() and not TRUTH.exists() and not any(ROOT.glob('s91-chunk-*'))
    mark=manifest()
    with (ROOT/'s91-start.json').open('x') as f:
        json.dump(dict(preflight=sha(PRE),start=time.time()),f)
    import s4_engine
    from s52_collect import clock,Encoder,observed,digest as hashbytes
    from s59_source import MAP
    _,_,_,h=previous()
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    assert all(verify_clock(k,grid(k)) for k in SHIFTS)
    model=Encoder('cuda')
    def features_model(batch,s):
        converted=np.stack([model.adapter.codec_input(x) for x in batch])
        checks=[hashbytes(x.tobytes()) for x in converted]
        early=False
        raw={}
        def record(module,args,out):
            assert not raw
            raw['H']=out[1][9].detach().cpu().numpy().copy()
            raw['D']=args[0].transpose(1,2).contiguous().detach().cpu().numpy().copy()
        handle=model.coarse.register_forward_hook(record)
        try:
            feats,t=observed(model,batch,early,checks)
        finally:
            handle.remove()
        old,_=clock(early)
        new=frames(s)
        assert np.array_equal(origin(s)*DEN+(2*new+1)*768*RATE,grid(s))
        for a in ('H','D'):
            assert raw[a][:,old].tobytes()==feats[a].tobytes()
        return tuple(raw[a][:,new].astype(np.float64) for a in ('H','D')),checks,converted
    tech=panel(24)[0]
    a,b,c=tech[0,0,0],tech[1,0,0],tech[0,1,1]
    f0,ids0,_=features_model(np.stack([a,b]),0)
    f1,ids1,_=features_model(np.stack([a,c]),0)
    assert [[digest(v),u] for v,u in zip((a,b,c),ids0+[ids1[1]])]==mark['engineering']
    assert ids0[0]==ids1[0] and all(np.array_equal(x[0],y[0]) for x,y in zip(f0,f1))
    print('Batch invariance and clocks verified',round(time.monotonic()-start,2),flush=True)
    index=order()
    seen=set()
    truth=[]
    files={}
    layouts=[]
    worst=0.
    inv=inventory()
    for d in range(20):
        from s91_source import settings
        inp=ROOT/f's90-chunk-{d:02d}.npz'
        dest=ROOT/f's91-chunk-{d:02d}.npz'
        assert sha(inp)==inv[inp.name]['sha256']
        with inp.open('rb') as src,dest.open('xb') as target:
            shutil.copyfileobj(src,target)
        files[dest.name]=sha(dest)
        assert files[dest.name]==inv[inp.name]['sha256']
        truth.append(settings(d))
        seen.update(index[d].ravel().tolist())
    layouts.extend(mark['layouts'][:320])
    assert len(seen)==640
    print('Reused 20 exact checkpoint copies. Fresh inference begins at draw index 20.',flush=True)
    for d in range(20,24):
        waves,meta,err=panel(d)
        assert err<=mark['magnitudeError']
        truth.append(meta)
        store=dict(projection=h)
        for c in range(4):
            converted=[]
            for j,k in enumerate(SHIFTS):
                assert time.monotonic()-start<LIMIT-3
                group=[]
                for off in (0,2):
                    batch=waves[c,j,off:off+2]
                    (hh,dd),ids,y=features_model(batch,k)
                    group.extend(y)
                    for r,x in enumerate(batch):
                        idx=int(index[d,c,j,r+off])
                        assert idx not in seen and [digest(x),ids[r]]==mark['pairs'][idx]
                        seen.add(idx)
                        data,e=capture(x,hh[r],dd[r],h,grid(k),origin(k),c!=3)
                        worst=max(worst,e)
                        store.update({str(idx)+'_'+n:v for n,v in data.items()})
                converted.append(group)
            for r in range(4):
                layouts.append(verify_layout(np.asarray(converted)[:,r],SHIFTS,True))
        path=ROOT/f's91-chunk-{d:02d}.npz'
        with path.open('xb') as f:
            np.savez(f,**store)
        files[path.name]=sha(path)
        print('Draws',d+1,'sealed rows',len(seen),'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(seen)==768 and manifest()==mark and layouts==mark['layouts']
    assert all(sha(ROOT/k)==v for k,v in files.items())
    with TRUTH.open('x',encoding='utf8',newline='') as f:
        json.dump(dict(settings=truth,index=index.tolist()),f)
    seal=dict(preflight=sha(PRE),truth=sha(TRUTH),files=files,freshError=worst,reused=20,fresh=4,seconds=time.monotonic()-start)
    assert seal['seconds']<LIMIT
    with SEAL.open('x',encoding='utf8',newline='') as f:
        json.dump(seal,f,indent=2)
    print('PASS 768 anonymous rows',sha(SEAL),'seconds',round(seal['seconds'],2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()

