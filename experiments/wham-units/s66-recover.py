"""S66R. Single recovery after the interrupted collection. Archive each draw before continuing."""
import json,time,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s66_collect import (render,crop,MAP,DEN,RATE,SHIFTS,INDEX,CASES,code,sha,rng,grid,
                         verify_clock,verify_crops,pins,measure,pack,BANK,KEY,SEAL,N)

SPENT=1680
LIMIT=3600-SPENT


def checkpoint(d,indices,rows,store,truth,hashes,worst,clean,start):
    ids=indices.ravel()
    assert len(set(ids))==72
    buf={k:store[k][ids] for k in ('tracks','ticks')}
    pack([rows[j] for j in ids],buf)
    buf['ids']=ids
    buf['checks']=worst
    buf['magnitude']=np.asarray(clean)
    buf['seconds']=np.asarray(time.monotonic()-start)
    buf['inputs']=np.asarray(json.dumps([hashes[j] for j in ids]))
    buf['truth']=np.asarray(json.dumps([truth[j] for j in ids]))
    path=ROOT/f's66r-draw-{d:02d}.npz'
    with path.open('xb') as file:
        np.savez_compressed(file,**buf)
    with np.load(path,allow_pickle=False) as saved:
        assert set(saved.files)==set(buf) and all(np.array_equal(saved[k],v) for k,v in buf.items())
    return sha(path)


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL))
    assert not any(ROOT.glob('s66r-draw-*'))
    assert not any((ROOT/('s66-'+x)).exists() for x in ('predictions.json','locked.json','results.json'))
    recovery=code(Path(__file__))
    saved=[]
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    for s in SHIFTS:
        verify_clock(s,grid(s))
        # The legacy flag selects only the frame indices. Correct the origin.
        early=s>=6966
        idx,ticks=clock(early)
        assert np.array_equal(idx[-459:],np.arange(58,517)+25*int(early))
        assert np.array_equal(ticks[-459:]+(7000*int(early)-s)*DEN,grid(s))
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s66_*.py'))}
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
    second[1]=crop(eng,8,1,7105)
    f1,ids1=features_model(second,7105)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and all(np.array_equal(a[0],b[0]) for a,b in zip(f0,f1))
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and four clocks passed',flush=True)
    order=rng(24,66).permutation(N).reshape(24,9,4,2)
    truth=[None]*N
    hashes=[None]*N
    store={'tracks':np.full((N,459),np.nan),'ticks':np.zeros((N,459),np.int64)}
    pairs=order.reshape(24,9,2,2,2).transpose(0,1,3,4,2).reshape(-1,2)
    store['pairs']=pairs[rng(24,67).permutation(864)]
    rows=[None]*N
    worst=np.zeros(4)
    clean=0.
    from s61_source import parameters as one
    from s62_source import parameters as two
    from s63_source import parameters as three
    from s64_source import parameters as four
    from s65_source import parameters as five
    schedules={tuple(f(i)[0]) for f in (one,two,three,four,five) for i in range(24)}
    assert len(schedules)==120
    for d in range(24):
        wave,info,error=render(d)
        clean=max(clean,error)
        sig=tuple(info[0]['samples'])
        assert sig not in schedules
        schedules.add(sig)
        for c in range(9):
            y=np.stack([[crop(wave,c,r,s) for r in (0,1)] for s in SHIFTS])
            for r in (0,1):
                assert verify_crops(y[:,r])==6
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
                    truth[row]=dict(row=row,draw=d,case=CASES[c],receiver=j,shift=s,**info[INDEX[c]])
                    hashes[row]=dict(input=fp,codec=codec[j])
                    errors=measure(rows,store,row,x,hh[j],dd[j],h,grid(s),RATE-s)
                    worst=np.maximum(worst,errors)
        saved.append(checkpoint(d,order[d],rows,store,truth,hashes,worst,clean,start))
        assert time.monotonic()-start<LIMIT
        if d==0 or d%4==3:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert len(seen)==len(processed)==N+3
    assert recovery==code(Path(__file__))
    assert saved==[sha(ROOT/f's66r-draw-{d:02d}.npz') for d in range(24)]
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s66_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    pack(rows,store)
    with BANK.open('xb') as f:
        np.savez_compressed(f,**store)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    stamp=dict(bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,checks=worst.tolist(),magnitude=clean,seconds=time.monotonic()-start)
    stamp.update(recovery=recovery,checkpoints=saved,initial_upper_seconds=SPENT)
    assert stamp['seconds']<LIMIT
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 1728 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required, no arguments')
    with threadpool_limits(limits=1):
        main()
