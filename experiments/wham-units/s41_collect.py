"""S41. Seal training offsets, then capture raw linear projections on new inputs."""
from pathlib import Path
import sys
import json
import time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s41_source as src
import s41_acoustic as acoustic
from s28_collect import (previous,clock as lateclock,Encoder,DIGESTS,FIR,FIT,TRAIN,STAMP,CACHE,
                         RATE,DEN,ADVANCE,CUT,digest,sha,code)

PROBES=('H','HR','D')
VIEWS=src.VIEWS
REF=ROOT/'s41-ref.json'
RAW=ROOT/'s41-raw.npz'
SEAL=ROOT/'s41-seal.json'
SOURCE='258e90b4e501d626bb6eccda85595eee1b1ec224814ffbd26a30afb9595ef7b6'
PIN='a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29'


def training():
    assert sha(TRAIN)=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    assert sha(STAMP)=='e5f48e4cc1185e478c2db6f26b31a90dfbf16860d681dc7f54e45dfc63fedd74'
    assert sha(FIT)==PIN
    with np.load(FIT,allow_pickle=False) as f:
        w={k:f[k] for k in (*PROBES,'bias')}
    before=previous()
    last=ROOT/'s29-seal.json'
    assert sha(last)=='49a45df6afe6cc749baaa1848ff4efbc06779b08aa6890ce62364c5fa9dab63a'
    recent=json.loads(last.read_text())
    assert len(recent['entries'])==504
    before.update(r['input'] for r in recent['entries'])
    more=ROOT/'s30-seal.json'
    assert sha(more)=='c4a5196a49e1f4a0913d2a4f27fec4049474a60c6ca5da11a352faec7aadea07'
    before.update(r['input'] for r in json.loads(more.read_text())['entries'])
    last=ROOT/'s31-seal.json'
    assert sha(last)=='5d9b83bc8465cc8f4f1f072bc3279398078d9131cb6a3af0914e3002d9467ec8'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s32-seal.json'
    assert sha(last)=='a45d54e988d29c608b4cd92db16bdca8087bb225fc0fa3607ccffb5581b22a21'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s33-seal.json'
    assert sha(last)=='8f18394836aeca152bf0b4b0cd07a07ddbe30055d12ae52737bad5c489885ba7'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s34-seal.json'
    assert sha(last)=='e3a55a9cd179459b06c6add9a4cfd13ffd2097df4cd9290d5b722592608d960f'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s36-seal.json'
    assert sha(last)=='bed83687b3eb70dd226678c8d24c142b43803f96be74804ef1b592266e06da34'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s37-seal.json'
    assert sha(last)=='6c10c94aaeb6428a90e079a4a3d7e530866c01a8fce3138035f7a1a022c0a58e'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s38-seal.json'
    assert sha(last)=='e1c5a57db8308fd25fcac7790ce139c3d963694f19502a2feebb658783cf7795'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    last=ROOT/'s39-seal.json'
    assert sha(last)=='2c47cff14b306dfd8eee8b5405fbb4a007977ae84c4c5dd9b7c60fa692d292d9'
    before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    for policy,pin in [('intact','ff1d08be0054c0980321d1efdc3d33c058ae85e8e52f23c833878ddadd26384e'),
                       ('projected','b0d32b662c837aab1852f70c82b43eb394d7092c996cf22630dac478229cd496')]:
        last=ROOT/('s40-'+policy)/'s40-seal.json'
        assert sha(last)==pin
        before.update(r['input'] for r in json.loads(last.read_text())['entries'])
    train=json.loads(TRAIN.read_text())['training']
    for row in [*train,*json.loads(STAMP.read_text())['test']]:
        before.add(row['input'])
    values=[]
    for i,r in enumerate(train):
        assert i==r['draw'] and r['case']=='Train' and r['view']=='A'
        path=CACHE/r['file']
        assert sha(path)==r['sha']
        with np.load(path,allow_pickle=False) as f:
            values.append(np.stack([f[k[0]].astype(float)@w[k] for k in PROBES],axis=1))
    z=np.vstack(values)
    assert z.shape==(5520,3,2) and np.isfinite(z).all()
    ref=z.mean(0)
    pinned=ROOT/'s29-ref.json'
    assert sha(pinned)==recent['ref']
    assert np.array_equal(ref,json.loads(pinned.read_text())['ref'])
    # Reconstruct the old reference exactly. Replace the codec slot by the frozen acoustic probe.
    w['A'],ref[2],abias=acoustic.frozen()
    assert np.array_equal(w['bias'],abias)
    stamp=dict(noise=src.POLICY,calibration=sha(acoustic.PIN),training=sha(TRAIN),fit=PIN,ref=ref.tolist(),bias=w['bias'].tolist(),
               source=SOURCE,code=code(Path(__file__)))
    with REF.open('x') as f:
        json.dump(stamp,f,indent=2)
    return before,w,sha(REF)


def clock(early):
    raw=(RATE-int(early)*ADVANCE)*DEN+(2*np.arange(575)+1)*768*RATE
    idx=np.flatnonzero((raw>=2*RATE*DEN)&(raw<10*RATE*DEN))
    return idx,raw[idx]


def capture(model,batch,early):
    # Observe the exact call performed by the unmodified pinned encoder.
    buf={}
    def get_frames(module,args,out):
        assert not buf
        buf['H']=out[1][9].detach().cpu().numpy().copy()
        buf['D']=args[0].transpose(1,2).contiguous().detach().cpu().numpy().copy()
    handle=model.coarse.register_forward_hook(get_frames)
    try:
        old=model.encode(batch,early)
    finally:
        handle.remove()
    idx,ticks=clock(early)
    groups=model.bins[int(early)]
    tail,end=lateclock(early)
    assert np.array_equal(tail,np.concatenate(groups))
    assert np.array_equal(idx[-230:],tail) and np.array_equal(ticks[-230:],end)
    assert len(ticks)==460-int(early) and (ticks<6*RATE*DEN).sum()==230-int(early)
    for key,d in [('H',1280),('D',32)]:
        x=buf[key]
        assert x.shape==(2,575,d) and x.dtype==np.float32 and np.isfinite(x).all()
        assert np.array_equal(np.stack([x[:,g].mean(1) for g in groups],axis=1),old[key])
        buf[key]=x[:,idx,:].copy()
    return buf,ticks


def records(i,W):
    waves,fp,error=src.render(i)
    views=VIEWS
    for c in src.CASES:
        for view in views:
            pressure=waves[c][{'A':0,'B':1,'E':0,'F':1}[view]]
            start=RATE-int(view in ('E','F'))*ADVANCE
            _,ticks=clock(view in ('E','F'))
            centers=np.rint(ticks/DEN).astype(int)
            power=acoustic.powers(pressure,centers)
            est=power@W
            assert np.isfinite(est).all()
            # The following separate comparator is the only path given a frequency split.
            low=power[:,64:152].sum(1)
            high=power[:,152:241].sum(1)
            p=np.column_stack((low+high,low-high))
            for half in (slice(None,-230),slice(-230,None)):
                p[half]/=p[half,0].mean()
            x=pressure[start:start+CUT].copy()
            middle=pressure[2*RATE:10*RATE]
            offset=2*RATE-start
            assert np.array_equal(middle,x[offset:offset+8*RATE])
            assert np.isfinite(p).all() and abs(p[:,0].mean()-1)<1e-12
            info=dict(draw=i,case=c,view=view,matched=fp,energy=error,input=digest(x.tobytes()),
                      interior=digest(middle.tobytes()),full=digest(pressure[:11*RATE].tobytes()))
            yield x,np.column_stack((est,p)),info


def main():
    start=time.monotonic()
    assert not any(f.exists() for f in (RAW,SEAL,REF))
    for name,pin in {**DIGESTS,'s41_source.py':SOURCE,
                     's28_collect.py':'381237bffca6efe33f178c06f07a0cadf7a281df4e2256d00d753e00427f7f04'}.items():
        assert code(ROOT/name)==pin
    assert np.array_equal(src.FIR,FIR) and ADVANCE==7000
    prior,w,fixed=training()
    print('References sealed',fixed,flush=True)
    model=Encoder('cuda')
    eng=src.render(24)[0]
    batch=np.stack([eng[c][0][RATE:11*RATE] for c in ('Binary','M2')])
    a,t=capture(model,batch,False)
    b,u=capture(model,batch,False)
    assert np.array_equal(t,u) and all(np.array_equal(a[k],b[k]) for k in a)
    print('Engineering pair and pooling agree',flush=True)
    rows=[]
    raw=np.full((960,4,460,2),np.nan)
    ticks=np.full((4,460),-1,dtype=np.int64)
    for v in range(4):
        grid=clock(v>=2)[1]
        ticks[v,:len(grid)]=grid
    worst=0.
    seen={}
    for i in range(24):
        recs=list(records(i,w['A']))
        assert len(recs)==40 and len(set(r['matched'] for _,_,r in recs))==1
        for k in range(0,len(recs),2):
            pair=recs[k:k+2]
            early=(k%4==2)
            assert [r['view'] for _,_,r in pair]==list(VIEWS[k%4:k%4+2])
            prior_ids=[seen.get(r['input']) for _,_,r in pair]
            assert (prior_ids[0] is None)==(prior_ids[1] is None)
            if prior_ids[0] is None:
                feats,grid=capture(model,np.stack([e[0] for e in pair]),early)
            for j,(_,power,meta) in enumerate(pair):
                idx=len(rows)
                assert meta['input'] not in prior
                if early:
                    assert rows[idx-2]['interior']==meta['interior']
                    assert rows[idx-2]['full']==meta['full']
                row=raw[idx]
                assert np.isnan(row).all()
                origin=seen.setdefault(meta['input'],idx)
                meta['origin']=origin
                if origin!=idx:
                    other=rows[origin]
                    assert (i,meta['view'])==(other['draw'],other['view'])
                    assert {meta['case'],other['case']} in ({'Binary','Flip'},{'Uniform','Random'})
                    assert np.array_equal(pair[j][0],recs[origin-i*40][0])
                    assert np.array_equal(power[:,:2],raw[origin,2,:len(power)])
                    assert np.array_equal(power[:,2:],raw[origin,3,:len(power)])
                    row[:]=raw[origin]
                else:
                    assert np.array_equal(grid,ticks[VIEWS.index(meta['view']),:len(grid)])
                    row[:,len(grid):,:]=0.
                    for n,key in enumerate(PROBES[:2]):
                        z=feats[key[0]][j].astype(np.float64)
                        proj=z@w[key]
                        alt=np.einsum('tk,kd->td',z,w[key],optimize=False)
                        centered=(z-z.mean(0))@w[key]+w['bias']
                        local=proj-proj.mean(0)+w['bias']
                        worst=max(worst,float(abs(proj-alt).max()),float(abs(centered-local).max()))
                        assert worst<1e-8
                        row[n,:len(grid)]=proj
                    row[2,:len(grid)]=power[:,:2]
                    row[3,:len(grid)]=power[:,2:]
                rows.append(meta)
        if (i+1)%6==0:
            print('draws',i+1,'inputs',len(rows),'unique',len(seen),'seconds',round(time.monotonic()-start,1),flush=True)
        assert time.monotonic()-start<3600
    assert len(rows)==960 and np.isfinite(raw).all()
    assert all(r['origin']==i-36 for i,r in enumerate(rows) if r['case']=='Flip')
    assert [(r['draw'],r['case'],r['view']) for r in rows]==[(i,c,v) for i in range(24) for c in src.CASES for v in VIEWS]
    assert len({r['matched'] for r in rows})==24
    assert sha(REF)==fixed and sha(FIT)==PIN
    with RAW.open('xb') as f:
        np.savez_compressed(f,raw=raw,ticks=ticks)
    stamp=dict(noise=src.POLICY,ref=fixed,raw=sha(RAW),entries=rows,projection_error=worst,
               seconds=time.monotonic()-start,bytes=RAW.stat().st_size)
    assert stamp['bytes']<64*2**20 and stamp['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed S41',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1,user_api='blas'):
        main()
