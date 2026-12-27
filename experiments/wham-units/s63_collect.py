"""S63. Extract fixed contrasts from local frozen weights on synthetic crops."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_source import render,crop,MAP,DEN,TAPS,VIEWS,CASES,code,sha,rng
from s61_features import features
from s61_collect import fill,pack
from s58_verify import grid
BANK=ROOT/'s63-bank.npz'
KEY=ROOT/'s63-truth.json'
SEAL=ROOT/'s63-seal.json'


def pins():
    for filename,pin in {
        's61_collect.py':'ad9da73a29dbe699dde042d76ad5b6bc8be095b1f87f7ad525c29664503d470f',
        's61_features.py':'6d9187109b7d5eaa34b0a72b6fab6dd86d6b23f8101af6a1a8a321daddd26516',
        's61_source.py':'2a3c9bcaa95988133d7e063e4f9f9767d3715aac8949ea38f4e3b028caad97e7',
        's61_audit.py':'5c979a4fa272bb73176ee26ed66d4be584667a511d4c8b241a2a8eb0ebe50b16',
        's61_predict.py':'c034a972fc9159cd1b8538d9f93f3ec91a297c6565fbff10d51af67e38f25e06'
    }.items():
        assert code(ROOT/filename)==pin
    from s61_collect import pins as previous
    prior,h=previous()
    seal=ROOT/'s61-seal.json'
    assert sha(seal)=='23b6022168fdebb8ab461da490d3d8e927b39f5bad7b1b3012516d44edc38247'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==672 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==25522
    assert code(ROOT/'s62_collect.py')=='7972778f7c45930207cbefb6b2f2b6ff63698c0b61ed3b7e3620144f33c17e5a'
    assert code(ROOT/'s62_source.py')=='c3b66f255d02687a033f61eca7f207afaad02cbddfd74623e9533234420701e8'
    seal=ROOT/'s62-seal.json'
    assert sha(seal)=='c79ca3e38c4e46ee840ba516dabd8c75ef07b6ec589a92d6926562c9c150ee6f'
    recent={q['input'] for q in json.loads(seal.read_text())['inputs']}
    assert len(recent)==864 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==26386
    return prior,h


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    grids=np.stack([clock(bool(k))[1][-459:] for k in range(2)])
    assert grids.shape==(2,459) and np.all(grids[0]-grids[1]==3000000)
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s63_*.py'))}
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
    second[1]=crop(eng,7,1)
    f1,ids1=features_model(second,False)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and clocks passed',flush=True)
    order=rng(24,63).permutation(768).reshape(24,8,4)
    truth=[None]*768
    hashes=[None]*768
    store={'tracks':np.full((768,459),np.nan),'ticks':np.zeros((768,459),np.int64)}
    rows=[None]*768
    worst=np.zeros(3)
    clean=0.
    from s61_source import parameters as old
    schedules={tuple(old(i)[0]) for i in range(24)}
    from s62_source import parameters as last
    schedules.update(tuple(last(i)[0]) for i in range(24))
    assert len(schedules)==48
    store['groups']=order.reshape(-1,4)[rng(24,64).permutation(192)]
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        sig=tuple(info[0]['samples'])
        assert sig not in schedules
        schedules.add(sig)
        for c,k in np.ndindex(8,2):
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
    assert len(seen)==len(processed)==771
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s63_*.py'))}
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
    print('Sealed 768 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        if sys.argv[1:]==['--toy']:
            p,h=pins()
            print('PASS pinned inventory and projection shapes',len(p),h.shape)
        else:
            main()
