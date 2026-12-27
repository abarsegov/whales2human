"""S65. Collect WhAM block 10 and codec contrasts on four synthetic crops."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_source import render,crop,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid
from s65_clocks import verify_clock,verify_crops
from s61_features import features,weights
from s61_audit import contrast
BANK=ROOT/'s65-bank.npz'
KEY=ROOT/'s65-truth.json'
SEAL=ROOT/'s65-seal.json'
N=1728


def pins():
    for n,h in [('s64_collect.py','45c70ffd0962bc891b641f22217636d9717278e647b25cfa1b898b3ec102ddef'),
                ('s64_source.py','adb2be87291246fcdb581933d3ddedd5145a988ecbe3b761b67c3cfe0c7abc28')]:
        assert code(ROOT/n)==h,n
    from s64_collect import pins as previous
    prior,h=previous()
    seal=ROOT/'s64-seal.json'
    assert sha(seal)=='db789642209703aaec461189bef875fff71f13f6985c0d27b5feab8d9cb857f6'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==1152 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==28306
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
    batch[row]=(np.asarray(times,np.int64),gH.ravel(),gD.ravel(),np.asarray(bt,np.int64),b,*extras)
    return (*err,e)


def pack(batch,storage):
    assert all(v is not None for v in batch)
    for i,name in enumerate(('times','H','D','native','B','J','K')):
        vals=[r[i] for r in batch]
        storage[name]=np.concatenate(vals)
        storage[name+'_ptr']=np.r_[0,np.cumsum([len(q) for q in vals])].astype(np.int64)
    assert all(np.isfinite(x).all() for x in storage.values())


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        verify_clock(s,grid(s))
        # The legacy flag selects only the frame indices. Correct the origin.
        early=s>=6966
        idx,ticks=clock(early)
        assert np.array_equal(idx[-459:],np.arange(58,517)+25*int(early))
        assert np.array_equal(ticks[-459:]+(7000*int(early)-s)*DEN,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s65_*.py'))}
    model=Encoder('cuda')
    def features_model(batch,s):
        checks=[digest(model.adapter.codec_input(x).tobytes()) for x in batch]
        early=s>=6966
        feats,t=observed(model,batch,early,checks)
        assert np.array_equal(t[-459:]+(7000*int(early)-s)*DEN,grid(s))
        return (feats['H'][:,-459:].astype(np.float64),feats['D'][:,-459:].astype(np.float64)),checks
    eng,_,_=render(24)
    demo=np.stack([crop(eng,c,0,7105) for c in (0,1)])
    f0,ids0=features_model(demo,7105)
    second=demo.copy()
    second[1]=crop(eng,5,1,7105)
    f1,ids1=features_model(second,7105)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and six clocks passed',flush=True)
    order=rng(24,65).permutation(N).reshape(24,6,6,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    triples=order.reshape(24,6,3,2,2).transpose(0,1,3,4,2).reshape(-1,3)
    store['triples']=triples[rng(24,66).permutation(576)]
    rows=[None]*N
    worst=np.zeros(4)
    clean=0.
    from s61_source import parameters as one
    from s62_source import parameters as two
    from s63_source import parameters as three
    from s64_source import parameters as four
    schedules={tuple(f(i)[0]) for f in (one,two,three,four) for i in range(24)}
    assert len(schedules)==96
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        sig=tuple(info[0]['samples'])
        assert sig not in schedules
        schedules.add(sig)
        for c in range(6):
            y=np.stack([[crop(wave,c,r,s) for r in (0,1)] for s in SHIFTS])
            for r in (0,1):
                assert verify_crops(y[:,r])==15
            for k,s in enumerate(SHIFTS):
                (hh,dd),codec=features_model(y[k],s)
                for j,x in enumerate(y[k]):
                    row=int(order[d,c,k,j])
                    fp=digest(x.tobytes())
                    assert fp not in seen and fp not in prior and codec[j] not in processed
                    seen.add(fp)
                    processed.add(codec[j])
                    assert truth[row] is None
                    truth[row]=dict(row=row,draw=d,case=CASES[c],receiver=j,shift=s,**info[INDEX[c]])
                    hashes[row]=dict(input=fp,codec=codec[j])
                    errors=measure(rows,store,row,x,hh[j],dd[j],h,grid(s),RATE-s)
                    worst=np.maximum(worst,errors)
        assert time.monotonic()-start<3600
        if d==0 or d%4==3:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(seen)==len(processed)==N+3
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s65_*.py'))}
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
    print('Sealed 1728 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        if sys.argv[1:]==['--toy']:
            p,h=pins()
            print('PASS pinned inventory and projection shapes',len(p),h.shape)
        else:
            main()
