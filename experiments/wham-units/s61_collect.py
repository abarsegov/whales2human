"""S61. Extract fixed contrasts from local frozen weights on synthetic crops."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s61_source import render,crop,MAP,DEN,TAPS,VIEWS,CASES,code,sha,rng
from s61_features import features
from s58_verify import grid
BANK=ROOT/'s61-bank.npz'
KEY=ROOT/'s61-truth.json'
SEAL=ROOT/'s61-seal.json'


def pins():
    assert code(ROOT/'s59_collect.py')=='d63b21148b6544a62b672ae1fc260b2949a44f475f24107e95080059220910f2'
    from s59_collect import pins as engine
    prior,h=engine()
    seal=ROOT/'s59-seal.json'
    assert sha(seal)=='1a141695dcf2ca36d5321dbdc02f911ee89a9d057530fa7b051b7cf22ae7860b'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==864 and recent.isdisjoint(prior)
    prior.update(recent)
    assert len(prior)==24850 and h.shape==(1280,)
    return prior,h


def fill(batch,storage,row,x,H,D,h,ticks,origin):
    track,times,(gH,gD),bt,b,err=features(x,H,D,h,ticks,origin)
    storage['ticks'][row]=ticks
    storage['tracks'][row]=track
    batch[row]=(np.asarray(times,np.int64),gH.ravel(),gD.ravel(),np.asarray(bt,np.int64),b)
    return err


def pack(batch,storage):
    assert all(v is not None for v in batch)
    for i,name in enumerate(('times','H','D','native','B')):
        vals=[r[i] for r in batch]
        storage[name]=np.concatenate(vals)
        storage[name+'_ptr']=np.r_[0,np.cumsum([len(q) for q in vals])].astype(np.int64)
    assert all(np.isfinite(x).all() for x in storage.values())


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    grids=np.stack([clock(bool(k))[1][-459:] for k in range(2)])
    assert grids.shape==(2,459) and np.all(grids[0]-grids[1]==3000000)
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s61_*.py'))}
    model=Encoder('cuda')
    def features_model(batch,early):
        checks=[digest(model.adapter.codec_input(x).tobytes()) for x in batch]
        feats,t=observed(model,batch,early,checks)
        assert np.array_equal(t[-459:],grids[int(early)])
        return (feats['H'][:,-459:].astype(np.float64),feats['D'][:,-459:].astype(np.float64)),checks
    eng,_,_=render(24)
    demo=np.stack([crop(eng,c,0) for c in (0,1)])
    f0,ids0=features_model(demo,False)
    second=demo.copy()
    second[1]=crop(eng,6,1)
    f1,ids1=features_model(second,False)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and clocks passed',flush=True)
    order=rng(24,61).permutation(672).reshape(24,7,4)
    truth=[None]*672
    hashes=[None]*672
    store={'tracks':np.full((672,459),np.nan),'ticks':np.zeros((672,459),np.int64)}
    rows=[None]*672
    worst=np.zeros(3)
    clean=0.
    schedules=set()
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        sig=tuple(info[0]['samples'])
        assert sig not in schedules
        schedules.add(sig)
        for c,k in np.ndindex(7,2):
            batch=np.stack([crop(wave,c,2*k+j) for j in range(2)])
            (hh,dd),codec=features_model(batch,bool(k))
            for j,x in enumerate(batch):
                v=k*2+j
                row=int(order[d,c,v])
                fp=digest(x.tobytes())
                assert fp not in seen and fp not in prior and codec[j] not in processed
                assert np.array_equal(grids[k],grid(VIEWS[v]))
                seen.add(fp)
                processed.add(codec[j])
                assert truth[row] is None
                truth[row]=dict(row=row,draw=d,case=CASES[c],view=VIEWS[v],**info[c])
                hashes[row]=dict(input=fp,codec=codec[j])
                errors=fill(rows,store,row,x,hh[j],dd[j],h,grids[k],(16000,9000)[k])
                worst=np.maximum(worst,errors)
        assert time.monotonic()-start<3600
        if d==0 or d%6==5:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(seen)==len(processed)==675
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s61_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    assert stamp['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 672 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        if sys.argv[1:]==['--toy']:
            p,h=pins()
            print('PASS pinned inventory and projection shapes',len(p),h.shape)
        else:
            main()
