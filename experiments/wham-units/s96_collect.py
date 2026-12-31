"""Single frozen S96 pass, with all frames and per-draw checkpoints."""
from pathlib import Path
import sys,json,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s96_source import sha,panel,SHIFTS,frames,grid,order,origin,DEN
from s96_preflight import PRE,previous,manifest,digest,checked

from s89_checks import verify_clock,verify_layout
from s59_source import RATE
SEAL=ROOT/'s96-seal.json'
TRUTH=ROOT/'s96-truth.json'
LIMIT=3600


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
    assert not SEAL.exists() and not TRUTH.exists() and not any(ROOT.glob('s96-chunk-*'))
    mark=manifest()
    with (ROOT/'s96-start.json').open('x') as f:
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
    a,b,c=tech[0,0,0],tech[2,0,0],tech[0,1,1]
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
    for d in range(24):
        waves,meta,err=panel(d)
        assert err<=mark['magnitudeError']
        truth.append(meta)
        store=dict(projection=h)
        for c in range(4):
            converted=[]
            for j,k in enumerate(SHIFTS):
                assert time.monotonic()-start<LIMIT-3
                batch=waves[c,j]
                (hh,dd),ids,y=features_model(batch,k)
                converted.append(y)
                for r,x in enumerate(batch):
                    idx=int(index[d,c,j,r])
                    assert idx not in seen and [digest(x),ids[r]]==mark['pairs'][idx]
                    seen.add(idx)
                    data,e=capture(x,hh[r],dd[r],h,grid(k),origin(k),True)
                    if c==1 and not any(meta[r]['bridge']):
                        prior=str(index[d,0,j,r])+'_'
                        assert all(np.array_equal(v,store[prior+n]) for n,v in data.items())
                    worst=max(worst,e)
                    store.update({str(idx)+'_'+n:v for n,v in data.items()})
            for r in (0,1):
                layouts.append(checked(np.asarray(converted)[:,r],d,c,r,'collection',
                    np.stack([model.adapter.resample(x) for x in waves[c,:,r]])))
        path=ROOT/f's96-chunk-{d:02d}.npz'
        with path.open('xb') as f:
            np.savez(f,**store)
        files[path.name]=sha(path)
        print('Draws',d+1,'sealed rows',len(seen),'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(seen)==384 and manifest()==mark and layouts==mark['layouts']
    assert all(sha(ROOT/k)==v for k,v in files.items())
    with TRUTH.open('x',encoding='utf8',newline='') as f:
        json.dump(dict(settings=truth,index=index.tolist()),f)
    seal=dict(preflight=sha(PRE),truth=sha(TRUTH),files=files,error=worst,seconds=time.monotonic()-start)
    assert seal['seconds']<LIMIT
    with SEAL.open('x',encoding='utf8',newline='') as f:
        json.dump(seal,f,indent=2)
    print('PASS 384 anonymous rows',sha(SEAL),'seconds',round(seal['seconds'],2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
