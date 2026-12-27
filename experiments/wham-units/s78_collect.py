"""S78. Collect WhAM block 10 and codec contrasts at three whole-record phase settings."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s78_source import render,place,edges,frames,origin,cycle,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid
from s78_checks import verify_clock,verify_layout
from s78_phase_check import verify_cycle
from s78_bands import native4
from s61_features import features,weights
from s61_audit import contrast
BANK=ROOT/'s78-bank.npz'
KEY=ROOT/'s78-truth.json'
SEAL=ROOT/'s78-seal.json'
N=5184
LIMIT=8400


VECTOR_FIELDS=('fH','fD','fJ','fK','fU')


def pins():
    for n,h in [('s77_collect.py','fcc85bb250f9b34875fd028492671fcad06ede2269447a89446e73aff294671d'),
                ('s77_source.py','778d6aab84404d3e17bac195e19662b9426c112a112e902dadcf91ed20a094b7'),
                ('s77_bands.py','afaba44e81701a756fb17fa7bd59aa98e551d5efa5bbd699dee96a41819aa6c5')]:
        assert code(ROOT/n)==h,n
    from s77_collect import pins as previous
    prior,h=previous()
    skip=ROOT/'s77-exclusions.json'
    assert sha(skip)=='e85f13b60f840175b2a2882191a6f9a48965ec87a79fa606ad5bc82fbc0975dc'
    recent=set(json.loads(skip.read_text())['inputs'])
    assert len(recent)==3240 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==59194
    return prior,h


def schedules_old():
    import importlib
    def source(k):
        return importlib.import_module('s%d_source'%k).parameters
    old={tuple(source(k)(d)[0]) for d in range(24) for k in range(61,70)}
    old.update(tuple(source(k)(d,r)[0]) for d in range(24) for r in (0,1) for k in range(70,77))
    assert len(old)==552
    old.update(tuple(s) for s in json.loads((ROOT/'s77-exclusions.json').read_text())['schedules'])
    assert len(old)==600
    return old


def measure(batch,storage,row,x,H,D,h,ticks,origin):
    track,times,(gH,gD),bt,b,err=features(x,H,D,h,ticks,origin)
    vectors=[]
    e=0.
    for ts in (times,bt):
        w=weights(ticks,ts)
        for f in (H,D):
            c=w@f
            other=contrast(f,ticks,ts)
            e=max(e,float(np.max(abs(c-other),initial=0)))
            vectors.append(c)
    assert e<1.e-8
    for v,g in zip(vectors,(gH,gD)):
        np.testing.assert_allclose(v@v.T,g,rtol=1.e-9,atol=1.e-8)
    storage['ticks'][row]=ticks
    storage['tracks'][row]=track
    u=native4(x,bt,origin)
    vectors.append(u)
    extras=[(v@v.T).ravel() for v in vectors[2:]]
    batch[row]=[np.asarray(times,np.int64),gH.ravel(),gD.ravel(),np.asarray(bt,np.int64),b,*extras,*vectors]
    return (*err,e)


def compact(rows,ids):
    # A common orthogonal change of coordinates for the quartet.
    assert len(ids)==4 and len(set(ids))==4
    err=0.
    for field in range(8,13):
        parts=[rows[i][field] for i in ids]
        full=np.vstack(parts)
        if field in (8,10):
            small=np.linalg.qr(full.T,mode='r').T
        else:
            small=full
        a=full@full.T
        b=small@small.T
        np.testing.assert_allclose(b,a,rtol=1.e-9,atol=1.e-8)
        err=max(err,float(np.max(abs(a-b),initial=0)))
        j=0
        for i,v in zip(ids,parts):
            rows[i][field]=small[j:j+len(v)].flatten()
            j+=len(v)
        assert j==len(small)
    return err


def pack(batch,storage):
    assert all(v is not None for v in batch)
    for i,name in enumerate(('times','H','D','native','B','J','K','U',*VECTOR_FIELDS)):
        vals=[r[i] for r in batch]
        storage[name]=np.concatenate(vals)
        storage[name+'_ptr']=np.r_[0,np.cumsum([len(q) for q in vals])].astype(np.int64)
    assert all(np.isfinite(x).all() for x in storage.values())


def checkpoint(d,indices,rows,store,truth,hashes,worst,clean,start):
    ids=indices.ravel()
    assert len(set(ids))==216
    buf={k:store[k][ids] for k in ('tracks','ticks','latent')}
    pack([rows[j] for j in ids],buf)
    buf['ids']=ids
    buf['checks']=worst
    buf['magnitude']=np.asarray(clean)
    buf['seconds']=np.asarray(time.monotonic()-start)
    buf['inputs']=np.asarray(json.dumps([hashes[j] for j in ids]))
    buf['truth']=np.asarray(json.dumps([truth[j] for j in ids]))
    path=ROOT/f's78-draw-{d:02d}.npz'
    with path.open('xb') as file:
        np.savez_compressed(file,**buf)
    with np.load(path,allow_pickle=False) as saved:
        assert set(saved.files)==set(buf) and all(np.array_equal(saved[k],v) for k,v in buf.items())
    return sha(path)


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    assert not any(ROOT.glob('s78-draw-*'))
    assert not any((ROOT/('s78-'+x)).exists() for x in ('predictions.npz','locked.json','results.json'))
    saved=[]
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s78_*.py'))}
    from s78_preflight import manifest
    stamp_path=ROOT/'s78-preflight.json'
    input_hash=sha(stamp_path)
    audit=manifest()
    assert audit['scripts']==scripts and audit['prior']==len(prior)
    model=Encoder('cuda')
    def features_model(batch,s):
        converted=np.stack([model.adapter.codec_input(x) for x in batch])
        checks=[digest(x.tobytes()) for x in converted]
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
    eng,_,_=render(24)
    packets=edges(24,0)
    demo=np.stack([place(eng,c,0,packets,64) for c in (0,1)])
    f0,ids0,_=features_model(demo,64)
    second=demo.copy()
    second[1]=place(eng,4,1,edges(24,1),64)
    f1,ids1,_=features_model(second,64)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    assert seen==set(audit['engineering']['native']) and processed==set(audit['engineering']['codec'])
    print('Engineering batch, pins and four clocks passed',flush=True)
    order=rng(24,81).permutation(N).reshape(24,9,3,4,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    store['latent']=np.empty((N,459,32),np.float32)
    groups=order.transpose(0,1,4,2,3).reshape(-1,3,4)
    store['groups']=groups[rng(24,82).permutation(432)]
    rows=[None]*N
    worst=np.zeros(4)
    clean=0.
    schedules=schedules_old()
    qr=0.
    layouts=[]
    rotation=0.
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        for rendering in info:
            sig=tuple(rendering[0]['samples'])
            assert sig not in schedules
            schedules.add(sig)
        packets=[edges(d,r) for r in (0,1)]
        for c in range(9):
            original=np.stack([[place(wave,c,r,packets[r],k) for k in SHIFTS] for r in (0,1)])
            for a in original:
                assert verify_layout(a,SHIFTS)==dict(different=0,worst=0.)
            buffers=np.empty((2,4,441000),np.float32)
            for j,k in enumerate(SHIFTS):
                batch=np.stack([cycle(x) for x in original[:,j]])
                for x in batch:
                    rotation=max(rotation,verify_cycle(*x))
                for ph in range(3):
                    assert time.monotonic()-start<LIMIT-4
                    samples=batch[:,ph].copy()
                    (hh,dd),codec,converted=features_model(samples,k)
                    if ph==0:
                        buffers[:,j]=converted
                    for r,x in enumerate(samples):
                        row=int(order[d,c,ph,j,r])
                        fp=digest(x.tobytes())
                        assert fp not in seen and fp not in prior and codec[r] not in processed
                        seen.add(fp)
                        processed.add(codec[r])
                        assert truth[row] is None
                        truth[row]=dict(row=row,draw=d,case=CASES[c],receiver=r,shift=k,phase=ph,
                                        **info[r][INDEX[c]])
                        hashes[row]=dict(input=fp,codec=codec[r])
                        assert hashes[row]==audit['inputs'][row]
                        store['latent'][row]=dd[r]
                        assert np.array_equal(store['latent'][row],dd[r])
                        errors=measure(rows,store,row,x,hh[r],dd[r],h,grid(k),origin(k))
                        worst=np.maximum(worst,errors)
            for ph,r in np.ndindex(3,2):
                qr=max(qr,compact(rows,order[d,c,ph,:,r]))
            for buf in buffers:
                layouts.append(verify_layout(buf,SHIFTS,True))
        saved.append(checkpoint(d,order[d],rows,store,truth,hashes,worst,clean,start))
        assert time.monotonic()-start<LIMIT
        if d==0 or d%4==3:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(schedules)==648 and len(layouts)==432 and rotation<1.e-10
    assert len(seen)==len(processed)==N+3
    assert saved==[sha(ROOT/f's78-draw-{d:02d}.npz') for d in range(24)]
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s78_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    assert sha(stamp_path)==input_hash and hashes==audit['inputs'] and layouts==audit['layouts']
    stamp['preflight']=input_hash
    stamp.update(qr=qr,checkpoints=saved,layouts=layouts,rotation=rotation)
    assert stamp['seconds']<LIMIT
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 5184 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required, no arguments')
    with threadpool_limits(limits=1):
        main()
