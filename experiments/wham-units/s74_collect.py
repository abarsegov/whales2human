"""S74. Collect WhAM block 10 and codec contrasts at three whole-record phase settings."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s74_source import render,place,edges,frames,origin,cycle,BASE,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid
from s74_checks import verify_clock,verify_layout
from s74_phase_check import verify_cycle
from s74_bands import native4
from s61_features import features,weights
from s61_audit import contrast
BANK=ROOT/'s74-bank.npz'
KEY=ROOT/'s74-truth.json'
SEAL=ROOT/'s74-seal.json'
N=2304
LIMIT=3600


def pins():
    for n,h in [('s73_collect.py','ab1f06ee6c39b3653ca447fcaeccbf86a958970aec3f67cc027740f6dca2286b'),
                ('s73_source.py','eb3f2b2b6e82f253b9eeb27b177754013db1020a30f0bfbde2d3db7532432163'),
                ('s73_bands.py','b514051ca4fa77ffcfafbb12971e8f765d8b138710ee20d257387f3dd9d32950')]:
        assert code(ROOT/n)==h,n
    from s73_collect import pins as previous
    prior,h=previous()
    seal=ROOT/'s73-seal.json'
    assert sha(seal)=='d227f97905264e1d46ec51ef2c8121eaa36ff543c5c738e8cbb007c62d262496'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==3456 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==47890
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
    assert len(set(ids))==96
    buf={k:store[k][ids] for k in ('tracks','ticks','latent')}
    pack([rows[j] for j in ids],buf)
    buf['ids']=ids
    buf['checks']=worst
    buf['magnitude']=np.asarray(clean)
    buf['seconds']=np.asarray(time.monotonic()-start)
    buf['inputs']=np.asarray(json.dumps([hashes[j] for j in ids]))
    buf['truth']=np.asarray(json.dumps([truth[j] for j in ids]))
    path=ROOT/f's74-draw-{d:02d}.npz'
    with path.open('xb') as file:
        np.savez_compressed(file,**buf)
    with np.load(path,allow_pickle=False) as saved:
        assert set(saved.files)==set(buf) and all(np.array_equal(saved[k],v) for k,v in buf.items())
    return sha(path)


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    assert not any(ROOT.glob('s74-draw-*'))
    assert not any((ROOT/('s74-'+x)).exists() for x in ('predictions.npz','locked.json','results.json'))
    saved=[]
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s74_*.py'))}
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
    second[1]=place(eng,3,1,edges(24,1),64)
    f1,ids1,_=features_model(second,64)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and four clocks passed',flush=True)
    order=rng(24,74).permutation(N).reshape(24,4,2,3,2,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    store['latent']=np.empty((N,459,32),np.float32)
    groups=order.transpose(0,1,2,5,3,4).reshape(-1,3,2)
    store['groups']=groups[rng(24,75).permutation(384)]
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
    from s70_source import parameters as ten
    schedules.update(tuple(ten(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==264
    from s71_source import parameters as eleven
    schedules.update(tuple(eleven(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==312
    from s72_source import parameters as twelve
    schedules.update(tuple(twelve(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==360
    from s73_source import parameters as thirteen
    schedules.update(tuple(thirteen(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==408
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
        for c in range(4):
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
                        row=int(order[d,c,j%2,ph,j//2,r])
                        fp=digest(x.tobytes())
                        assert fp not in seen and fp not in prior and codec[r] not in processed
                        seen.add(fp)
                        processed.add(codec[r])
                        assert truth[row] is None
                        truth[row]=dict(row=row,draw=d,case=CASES[c],receiver=r,shift=k,phase=ph,
                                        **info[r][INDEX[c]])
                        hashes[row]=dict(input=fp,codec=codec[r])
                        store['latent'][row]=dd[r]
                        assert np.array_equal(store['latent'][row],dd[r])
                        errors=measure(rows,store,row,x,hh[r],dd[r],h,grid(k),origin(k))
                        worst=np.maximum(worst,errors)
            for buf in buffers:
                layouts.append(verify_layout(buf,SHIFTS,True))
        saved.append(checkpoint(d,order[d],rows,store,truth,hashes,worst,clean,start))
        assert time.monotonic()-start<LIMIT
        if d==0 or d%4==3:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(schedules)==456 and len(layouts)==192 and rotation<1.e-10
    assert len(seen)==len(processed)==N+3
    assert saved==[sha(ROOT/f's74-draw-{d:02d}.npz') for d in range(24)]
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s74_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    stamp.update(checkpoints=saved,layouts=layouts,rotation=rotation)
    assert stamp['seconds']<LIMIT
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 2304 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required, no arguments')
    with threadpool_limits(limits=1):
        main()
