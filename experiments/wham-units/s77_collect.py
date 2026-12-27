"""S77. Collect WhAM block 10 and codec contrasts at three whole-record phase settings."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s77_source import render,place,edges,frames,origin,cycle,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid
from s77_checks import verify_clock,verify_layout
from s77_phase_check import verify_cycle
from s77_bands import native4
from s61_features import features,weights
from s61_audit import contrast
BANK=ROOT/'s77-bank.npz'
KEY=ROOT/'s77-truth.json'
SEAL=ROOT/'s77-seal.json'
N=4032
LIMIT=6900


VECTOR_FIELDS=('fH','fD','fJ','fK','fU')


def pins():
    for n,h in [('s76_collect.py','945a3aa5bbc802acb25ca9d9975a68fc24db0c3798812a996f313bfc1121b407'),
                ('s76_source.py','f659f550ffe034f1fb12e1aaf9062d65da3fc7d7e53f2e5a6ba994b599c5b39b'),
                ('s76_bands.py','1c7e44cdb72552ee7c572e72dc90ba8a81e4ccf414f26b6ebee862def0c02146')]:
        assert code(ROOT/n)==h,n
    from s76_collect import pins as previous
    prior,h=previous()
    seal=ROOT/'s76-seal.json'
    assert sha(seal)=='c631dbc6fe19e5f965fbafe0702532ff269b656d3e4df9a306e86fd5beb72908'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==3456 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==55954
    return prior,h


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
    assert len(set(ids))==168
    buf={k:store[k][ids] for k in ('tracks','ticks','latent')}
    pack([rows[j] for j in ids],buf)
    buf['ids']=ids
    buf['checks']=worst
    buf['magnitude']=np.asarray(clean)
    buf['seconds']=np.asarray(time.monotonic()-start)
    buf['inputs']=np.asarray(json.dumps([hashes[j] for j in ids]))
    buf['truth']=np.asarray(json.dumps([truth[j] for j in ids]))
    path=ROOT/f's77-draw-{d:02d}.npz'
    with path.open('xb') as file:
        np.savez_compressed(file,**buf)
    with np.load(path,allow_pickle=False) as saved:
        assert set(saved.files)==set(buf) and all(np.array_equal(saved[k],v) for k,v in buf.items())
    return sha(path)


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    assert not any(ROOT.glob('s77-draw-*'))
    assert not any((ROOT/('s77-'+x)).exists() for x in ('predictions.npz','locked.json','results.json'))
    saved=[]
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s77_*.py'))}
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
    print('Engineering batch, pins and four clocks passed',flush=True)
    order=rng(24,79).permutation(N).reshape(24,7,3,4,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    store['latent']=np.empty((N,459,32),np.float32)
    groups=order.transpose(0,1,4,2,3).reshape(-1,3,4)
    store['groups']=groups[rng(24,80).permutation(336)]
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
    from s74_source import parameters as fourteen
    schedules.update(tuple(fourteen(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==456
    from s75_source import parameters as fifteen
    schedules.update(tuple(fifteen(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==504
    from s76_source import parameters as sixteen
    schedules.update(tuple(sixteen(i,v)[0]) for i in range(24) for v in (0,1))
    assert len(schedules)==552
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
        for c in range(7):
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
    assert len(schedules)==600 and len(layouts)==336 and rotation<1.e-10
    assert len(seen)==len(processed)==N+3
    assert saved==[sha(ROOT/f's77-draw-{d:02d}.npz') for d in range(24)]
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s77_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    stamp.update(qr=qr,checkpoints=saved,layouts=layouts,rotation=rotation)
    assert stamp['seconds']<LIMIT
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 4032 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required, no arguments')
    with threadpool_limits(limits=1):
        main()
