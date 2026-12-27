"""S59. Freeze anonymized energy projections and a separate truth file."""
import sys,json,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s59_broadband import controls
from s59_source import render,crop,rng,sha,code,TAPS,DEN,MAP,VIEWS,CASES
BANK=ROOT/'s59-bank.npz'
NATIVE=ROOT/'s59-native.json'
KEY=ROOT/'s59-truth.json'
SEAL=ROOT/'s59-seal.json'
S52='5a623ea06c5d13cfb93ca54b2940693f05f43acaa4ea22a138e4aff1f592633c'


def pins():
    assert code(ROOT/'s52_collect.py')=='f593e16981d1cd0c7b563ce125c18260fe57274d43f6eeb08faca980950fd757'
    assert code(ROOT/'s52_source.py')=='675cd31c8ac4b994837425b1f0ed56e754cb229ce2305e527f0a833774f7207d'
    from s52_collect import prepare,FIR
    prior,h,a=prepare()
    assert sha(ROOT/'s52-seal.json')==S52 and sha(ROOT/'s44-acoustic.npz')==MAP
    assert np.array_equal(TAPS,FIR)
    last=json.loads((ROOT/'s52-seal.json').read_text())
    old={q['input'] for q in last['ids']}
    assert len(old)==768 and prior.isdisjoint(old)
    prior.update(old)
    assert len(prior)==21298
    assert sha(ROOT/'s54-seal.json')=='aa318c9e85a826853ac69f5ae2816c2d3f1a5c9ea8db6951ac86e78ccf536137'
    older=json.loads((ROOT/'s54-seal.json').read_text())
    recent={q['input'] for q in older['inputs']}
    assert len(recent)==576 and prior.isdisjoint(recent)
    prior.update(recent)
    assert len(prior)==21874
    assert sha(ROOT/'s55-seal.json')=='bfa1b8eccac0ba9f18baba240dc9e1e488a24b07befdedcc529d3b5b4a5a58f8'
    s55=json.loads((ROOT/'s55-seal.json').read_text())
    panel={q['input'] for q in s55['inputs']}
    assert len(panel)==768 and panel.isdisjoint(prior)
    prior.update(panel)
    assert len(prior)==22642
    assert sha(ROOT/'s56-seal.json')=='c5ce00515362c90433370c28b3af2e35c672eae0572cb79e519d593f1d5505ec'
    inventory=json.loads((ROOT/'s56-seal.json').read_text())
    latest={q['input'] for q in inventory['inputs']}
    assert len(latest)==864 and latest.isdisjoint(prior)
    prior.update(latest)
    assert len(prior)==23506
    assert sha(ROOT/'s58-seal.json')=='d72ad5cc83a55ffda060a4f97cf88050de92bee0ae45ef3b1ba19687d131bf1d'
    s58=json.loads((ROOT/'s58-seal.json').read_text())
    before={q['input'] for q in s58['inputs']}
    assert len(before)==480 and before.isdisjoint(prior)
    prior.update(before)
    assert len(prior)==23986
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as w:
        assert np.array_equal(h[:,3],w['C'][:,0]) and np.array_equal(a[:,0],w['A'][:,0])
    return prior,h[:,3]


def main():
    start=time.monotonic()
    assert not any(p.exists() for p in (BANK,KEY,SEAL,NATIVE))
    prior,h=pins()
    from s52_collect import clock,Encoder,observed,digest
    grids=np.stack([clock(bool(k))[1][-459:] for k in range(2)])
    assert grids.shape==(2,459) and np.all(grids[0]-grids[1]==3000000)
    scripts={p.name:code(p) for p in sorted(ROOT.glob('s59_*.py'))}
    model=Encoder('cuda')
    def features(batch,early):
        checks=[digest(model.adapter.codec_input(x).tobytes()) for x in batch]
        feats,t=observed(model,batch,early,checks)
        assert np.array_equal(t[-459:],grids[int(early)])
        return feats['H'][:,-459:].astype(np.float64),checks
    eng,_,_=render(24)
    demo=np.stack([crop(eng,c,0) for c in (0,1)])
    f0,ids0=features(demo,False)
    second=demo.copy()
    second[1]=crop(eng,8,1)
    f1,ids1=features(second,False)
    assert ids0[0]==ids1[0] and ids0[1]!=ids1[1] and np.array_equal(f0[0],f1[0])
    seen={digest(x.tobytes()) for x in [*demo,second[1]]}
    processed=set(ids0+ids1)
    assert len(seen)==len(processed)==3 and seen.isdisjoint(prior)
    print('Engineering batch, pins and clocks passed',flush=True)
    order=rng(24,59).permutation(864).reshape(24,9,4)
    data=np.full((864,2,459),np.nan)
    ticks=np.empty((864,459),np.int64)
    truth=[None]*864
    hashes=[None]*864
    native=[None]*864
    fallback=[]
    worst=0.
    for d in range(24):
        wave,info,extra=render(d)
        fallback.extend((d,x) for x in extra)
        for c,k in np.ndindex(9,2):
            batch=np.stack([crop(wave,c,2*k+j) for j in range(2)])
            hh,codec=features(batch,bool(k))
            for j,x in enumerate(batch):
                v=k*2+j
                row=int(order[d,c,v])
                fp=digest(x.tobytes())
                assert fp not in seen and fp not in prior and codec[j] not in processed
                seen.add(fp)
                processed.add(codec[j])
                assert truth[row] is None
                truth[row]=dict(row=row,draw=d,case=CASES[c],view=VIEWS[v],**info[c])
                hashes[row]=dict(input=fp,codec=codec[j])
                ticks[row]=grids[k]
                data[row,1],native[row]=controls(x,grids[k],(16000,9000)[k])
                proj=hh[j]@h
                alt=np.einsum('ij,j->i',hh[j],h,optimize=False)
                worst=max(worst,float(abs(alt-proj).max()))
                assert worst<1e-8
                data[row,0]=proj
        assert time.monotonic()-start<3600
        if d==0 or d%6==5:
            print('Draws',d+1,'unique',len(seen)-3,'elapsed',round(time.monotonic()-start,2),flush=True)
    assert np.isfinite(data).all() and len(seen)==len(processed)==867
    assert scripts=={p.name:code(p) for p in sorted(ROOT.glob('s59_*.py'))}
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    with BANK.open('xb') as f:
        np.savez_compressed(f,tracks=data,ticks=ticks)
    with KEY.open('x') as f:
        json.dump(truth,f,separators=(',',':'))
    with NATIVE.open('x') as f:
        json.dump(native,f,separators=(',',':'))
    stamp=dict(native=sha(NATIVE),fallback=fallback,bank=sha(BANK),truth=sha(KEY),scripts=scripts,prior=len(prior),maps=MAP,
               inputs=hashes,projection_error=worst,seconds=time.monotonic()-start)
    assert stamp['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed 864 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        if sys.argv[1:]==['--toy']:
            p,h=pins()
            print('PASS pinned inventory and projection shapes',len(p),h.shape)
        else:
            main()
