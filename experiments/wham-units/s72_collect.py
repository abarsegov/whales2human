"""S72. Collect WhAM block 10 and codec contrasts at exact returns and signed rotations."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s72_source import render,place,edges,frames,origin,SETS,SLOTS,FAMILIES,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid
from s72_checks import verify_clock,verify_layout
from s72_bands import native4
from s61_features import features,weights
from s61_audit import contrast
BANK=ROOT/'s72-bank.npz'
KEY=ROOT/'s72-truth.json'
SEAL=ROOT/'s72-seal.json'
N=2688
LIMIT=4200


def pins():
    for n,h in [('s71_collect.py','a4446dcdbc0dc2b8e8960872bc70d88f50206bacfb67f8f6e6eecdb63fae8771'),
                ('s71_source.py','26a46c5c186ee408579a1360a7c1c0875aeba2da79b61bc053e0d5cefebf2d3b'),
                ('s71_bands.py','12e72caa50942b8a583167c809a540532a7b62e99f9945949479e8bed3996bf1')]:
        assert code(ROOT/n)==h,n
    from s71_collect import pins as previous
    prior,h=previous()
    seal=ROOT/'s71-seal.json'
    assert sha(seal)=='385f7b35f0cef30e53b33fee99371c5c6f7dc27ad7f234806e3f08021b67c3ed'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==3072 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==41746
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
    assert len(set(ids))==112
    buf={k:store[k][ids] for k in ('tracks','ticks','latent')}
    pack([rows[j] for j in ids],buf)
    buf['ids']=ids
    buf['checks']=worst
    buf['magnitude']=np.asarray(clean)
    buf['seconds']=np.asarray(time.monotonic()-start)
    buf['inputs']=np.asarray(json.dumps([hashes[j] for j in ids]))
    buf['truth']=np.asarray(json.dumps([truth[j] for j in ids]))
    path=ROOT/f's72-draw-{d:02d}.npz'
    with path.open('xb') as file:
        np.savez_compressed(file,**buf)
    with np.load(path,allow_pickle=False) as saved:
        assert set(saved.files)==set(buf) and all(np.array_equal(saved[k],v) for k,v in buf.items())
    return sha(path)


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    assert not any(ROOT.glob('s72-draw-*'))
    assert not any((ROOT/('s72-'+x)).exists() for x in ('predictions.npz','locked.json','results.json'))
    saved=[]
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        assert verify_clock(s,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s72_*.py'))}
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
    demo=np.stack([place(eng,c,0,packets,101) for c in (0,1)])
    f0,ids0,_=features_model(demo,101)
    second=demo.copy()
    second[1]=place(eng,3,1,edges(24,1),101)
    f1,ids1,_=features_model(second,101)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and eight clocks passed',flush=True)
    order=rng(24,72).permutation(N).reshape(24,28,2,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    store['latent']=np.empty((N,459,32),np.float32)
    pairs=order.transpose(0,1,3,2).reshape(-1,2)
    store['pairs']=pairs[rng(24,73).permutation(1344)]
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
    layouts=[]
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        for rendering in info:
            sig=tuple(rendering[0]['samples'])
            assert sig not in schedules
            schedules.add(sig)
        packets=[edges(d,r) for r in (0,1)]
        sources={0:wave,3:render(d,3)[0],-3:render(d,-3)[0]}
        for c in range(4):
            for family in (FAMILIES if c!=3 else FAMILIES[:1]):
                ks=[SETS[i][0]+p for i in family for p in (0,27)]
                rotation=SETS[family[0]][1]
                assert all(SETS[i][1]==rotation for i in family)
                source=sources[rotation]
                y=np.stack([[place(source,c,r,packets[r],s) for s in ks] for r in (0,1)])
                for samples in y:
                    assert verify_layout(samples,ks)=={'different':0,'worst':0.}
                buffers=np.empty((2,len(ks),441000),np.float32)
                for pos,s in enumerate(ks):
                    ix=family[pos//2]
                    slot=SLOTS.index((c,ix))
                    assert time.monotonic()-start<LIMIT-4
                    batch=y[:,pos]
                    (hh,dd),codec,buffers[:,pos]=features_model(batch,s)
                    for j,x in enumerate(batch):
                        row=int(order[d,slot,pos%2,j])
                        fp=digest(x.tobytes())
                        assert fp not in seen and fp not in prior and codec[j] not in processed
                        seen.add(fp)
                        processed.add(codec[j])
                        assert truth[row] is None
                        truth[row]=dict(row=row,draw=d,case=CASES[c],receiver=j,shift=s,variant=ix,
                                        rotation=rotation,**info[j][INDEX[c]])
                        hashes[row]=dict(input=fp,codec=codec[j])
                        store['latent'][row]=dd[j]
                        assert np.array_equal(store['latent'][row],dd[j])
                        errors=measure(rows,store,row,x,hh[j],dd[j],h,grid(s),origin(s))
                        worst=np.maximum(worst,errors)
                for buf in buffers:
                    layouts.append(verify_layout(buf,ks,True))
        saved.append(checkpoint(d,order[d],rows,store,truth,hashes,worst,clean,start))
        assert time.monotonic()-start<LIMIT
        if d==0 or d%4==3:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(schedules)==360 and len(layouts)==480
    assert len(seen)==len(processed)==N+3
    assert saved==[sha(ROOT/f's72-draw-{d:02d}.npz') for d in range(24)]
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s72_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    stamp.update(checkpoints=saved,layouts=layouts)
    assert stamp['seconds']<LIMIT
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 2688 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required, no arguments')
    with threadpool_limits(limits=1):
        main()
