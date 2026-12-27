"""S70. Collect WhAM block 10 and codec contrasts on eight synthetic crops."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_source import render,crop,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid
from s69_clocks import verify_clock,verify_crops
from s70_bands import native4
from s61_features import features,weights
from s61_audit import contrast
BANK=ROOT/'s70-bank.npz'
KEY=ROOT/'s70-truth.json'
SEAL=ROOT/'s70-seal.json'
N=1920
LIMIT=3600


def pins():
    for n,h in [('s69_collect.py','87d0f5017ccae7261a131fcf85d57343f4ef0389302b08f65c879f07e9eccc15'),
                ('s69_source.py','43f57a4fd2afaac185d6383eede0e7d5069c97107d952e55da90ec4fb314bd05'),
                ('s69_clocks.py','4720b5eb5aa52d76aeb573a30c600a0ade1b5a055fbb58fbaaeae6414f2b2c58'),
                ('s69_bands.py','586f52801e12ab4d1d38957db59269cf431a00c31bce09b4c323ff9b165a5002')]:
        assert code(ROOT/n)==h,n
    from s69_collect import pins as previous
    prior,h=previous()
    seal=ROOT/'s69-seal.json'
    assert sha(seal)=='a583563aebacf44389beca183f1db744ce3af6f52e7c9f444f3ecd4a2ccb508f'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==1920 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==36754
    return prior,h


def measure(batch,storage,row,x,H,D,h,ticks,origin):
    track,times,(gH,gD),bt,b,err=features(x,H,D,h,ticks,origin)
    w=weights(ticks,bt)
    extras=[]
    e=0.
    for f in (H,D):
        c=w@f
        other=contrast(f,ticks,bt)
        e=max(e,float(np.max(abs(c-other),initial=0)))
        extras.append((c@c.T).ravel())
    assert e<1.e-8
    storage['ticks'][row]=ticks
    storage['tracks'][row]=track
    u=native4(x,bt,origin)
    batch[row]=(np.asarray(times,np.int64),gH.ravel(),gD.ravel(),np.asarray(bt,np.int64),b,*extras,(u@u.T).ravel())
    return (*err,e)


def pack(batch,storage):
    assert all(v is not None for v in batch)
    for i,name in enumerate(('times','H','D','native','B','J','K','U')):
        vals=[r[i] for r in batch]
        storage[name]=np.concatenate(vals)
        storage[name+'_ptr']=np.r_[0,np.cumsum([len(q) for q in vals])].astype(np.int64)
    assert all(np.isfinite(x).all() for x in storage.values())


def checkpoint(d,indices,rows,store,truth,hashes,worst,clean,start):
    ids=indices.ravel()
    assert len(set(ids))==80
    buf={k:store[k][ids] for k in ('tracks','ticks')}
    pack([rows[j] for j in ids],buf)
    buf['ids']=ids
    buf['checks']=worst
    buf['magnitude']=np.asarray(clean)
    buf['seconds']=np.asarray(time.monotonic()-start)
    buf['inputs']=np.asarray(json.dumps([hashes[j] for j in ids]))
    buf['truth']=np.asarray(json.dumps([truth[j] for j in ids]))
    path=ROOT/f's70-draw-{d:02d}.npz'
    with path.open('xb') as file:
        np.savez_compressed(file,**buf)
    with np.load(path,allow_pickle=False) as saved:
        assert set(saved.files)==set(buf) and all(np.array_equal(saved[k],v) for k,v in buf.items())
    return sha(path)


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    assert not any(ROOT.glob('s70-draw-*'))
    assert not any((ROOT/('s70-'+x)).exists() for x in ('predictions.npz','locked.json','results.json'))
    saved=[]
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        verify_clock(s,grid(s))
        # Check the legacy reference slice, then reindex by five steps.
        early=s>=6966
        idx,ticks=clock(early)
        assert np.array_equal(idx[-459:],np.arange(58,517)+25*int(early))
        assert np.array_equal(ticks[-459:]+(7000*int(early)-s)*DEN+int(s not in (0,7105))*5*1536*RATE,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s70_*.py'))}
    model=Encoder('cuda')
    def features_model(batch,s):
        checks=[digest(model.adapter.codec_input(x).tobytes()) for x in batch]
        early=s>=6966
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
        new=old[-459:]+5*int(s not in (0,7105))
        assert np.array_equal((RATE-s)*DEN+(2*new+1)*768*RATE,grid(s))
        for a in ('H','D'):
            assert raw[a][:,old].tobytes()==feats[a].tobytes()
        return tuple(raw[a][:,new].astype(np.float64) for a in ('H','D')),checks
    eng,_,_=render(24)
    demo=np.stack([crop(eng,c,0,7105) for c in (0,1)])
    f0,ids0=features_model(demo,7105)
    second=demo.copy()
    second[1]=crop(eng,4,1,7105)
    f1,ids1=features_model(second,7105)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and eight clocks passed',flush=True)
    order=rng(24,70).permutation(N).reshape(24,5,8,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    pairs=order.reshape(24,5,2,4,2).transpose(0,1,4,3,2).reshape(-1,4,2)
    store['bundles']=pairs[rng(24,71).permutation(240)]
    rows=[None]*N
    worst=np.zeros(4)
    clean=0.
    from s61_source import parameters as one
    from s62_source import parameters as two
    from s63_source import parameters as three
    from s64_source import parameters as four
    from s65_source import parameters as five
    from s66_source import parameters as six
    from s67_source import parameters as seven
    from s68_source import parameters as eight
    from s69_source import parameters as nine
    schedules={tuple(f(i)[0]) for f in (one,two,three,four,five,six,seven,eight,nine) for i in range(24)}
    assert len(schedules)==216
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        for rendering in info:
            sig=tuple(rendering[0]['samples'])
            assert sig not in schedules
            schedules.add(sig)
        for c in range(5):
            y=np.stack([[crop(wave,c,r,s) for r in (0,1)] for s in SHIFTS])
            for r in (0,1):
                assert verify_crops(y[:,r])==28
            for k,s in enumerate(SHIFTS):
                assert time.monotonic()-start<LIMIT-4
                (hh,dd),codec=features_model(y[k],s)
                for j,x in enumerate(y[k]):
                    row=int(order[d,c,k,j])
                    fp=digest(x.tobytes())
                    assert fp not in seen and fp not in prior and codec[j] not in processed
                    seen.add(fp)
                    processed.add(codec[j])
                    assert truth[row] is None
                    truth[row]=dict(row=row,draw=d,case=CASES[c],receiver=j,shift=s,**info[j][c])
                    hashes[row]=dict(input=fp,codec=codec[j])
                    errors=measure(rows,store,row,x,hh[j],dd[j],h,grid(s),RATE-s)
                    worst=np.maximum(worst,errors)
        saved.append(checkpoint(d,order[d],rows,store,truth,hashes,worst,clean,start))
        assert time.monotonic()-start<LIMIT
        if d==0 or d%4==3:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(schedules)==264
    assert len(seen)==len(processed)==N+3
    assert saved==[sha(ROOT/f's70-draw-{d:02d}.npz') for d in range(24)]
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s70_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    stamp.update(checkpoints=saved)
    assert stamp['seconds']<LIMIT
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 1920 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required, no arguments')
    with threadpool_limits(limits=1):
        main()
