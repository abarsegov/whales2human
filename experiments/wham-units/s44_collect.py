"""S44. Seal training offsets, then capture raw linear projections on new inputs."""
from pathlib import Path
import sys
import json
import time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s44_source as src
import s44_acoustic as acoustic
from s28_collect import (clock as lateclock,Encoder,DIGESTS,FIR,TRAIN,
                         RATE,DEN,ADVANCE,CUT,digest,sha,code)
from s43_pair import inventory,PAIR

PROBES=('C','S','Z')
VIEWS=src.VIEWS
REF=ROOT/'s44-ref.json'
RAW=ROOT/'s44-raw.npz'
SEAL=ROOT/'s44-seal.json'
SOURCE='b2d7944b9808b1acf14d8163af31b083fb5c9495324f1e9e894ec40bbf187775'
PIN='a10d22b1f8b19ac87f50df4648a2116beeb1507e0df0d889f98755893857d292'


def training():
    assert sha(TRAIN)=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    assert sha(acoustic.PIN)==PIN
    wa,ra,ba=acoustic.frozen()
    with np.load(acoustic.MODEL,allow_pickle=False) as f:
        w={k:f[k] for k in (*PROBES,'bias','A')}
        ref=f['ref']
    assert np.array_equal(wa,w['A']) and np.array_equal(ra,ref[2]) and np.array_equal(ba,w['bias'])
    before=inventory()
    last=ROOT/'s43-seal.json'
    assert sha(last)=='580278184295666e0294f8ad79dd0ec9b85900f5f92b01cfb49e77e3f7549ce1'
    earlier=json.loads(last.read_text())['entries']
    assert len(earlier)==960
    before.update(r['input'] for r in earlier)
    pair=json.loads(PAIR.read_text())
    assert sha(PAIR)==json.loads(acoustic.PIN.read_text())['pairing']
    assert code(ROOT/'s43_pair.py')==pair['code']
    for row in pair['rows']:
        assert row['A'] in before and row['F'] not in before
        before.add(row['F'])
    assert np.array_equal(w['C'][:,0],w['Z'][:,0]) and np.array_equal(w['S'][:,0],w['Z'][:,0])
    stamp=dict(noise=src.POLICY,calibration=sha(acoustic.PIN),training=sha(TRAIN),fit=sha(acoustic.MODEL),ref=ref.tolist(),bias=w['bias'].tolist(),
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
            x=pressure[start:start+CUT].copy()
            middle=pressure[2*RATE:10*RATE]
            offset=2*RATE-start
            assert np.array_equal(middle,x[offset:offset+8*RATE])
            info=dict(draw=i,case=c,view=view,matched=fp,energy=error,input=digest(x.tobytes()),
                      interior=digest(middle.tobytes()),full=digest(pressure[:11*RATE].tobytes()))
            yield x,est,info


def main():
    start=time.monotonic()
    assert not any(f.exists() for f in (RAW,SEAL,REF))
    for name,pin in {**DIGESTS,'s44_source.py':SOURCE,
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
                    row[:]=raw[origin]
                else:
                    assert np.array_equal(grid,ticks[VIEWS.index(meta['view']),:len(grid)])
                    row[:,len(grid):,:]=0.
                    for n,key in zip((0,1,3),PROBES):
                        z=feats['H'][j].astype(np.float64)
                        proj=z@w[key]
                        alt=np.einsum('tk,kd->td',z,w[key],optimize=False)
                        centered=(z-z.mean(0))@w[key]+w['bias']
                        local=proj-proj.mean(0)+w['bias']
                        worst=max(worst,float(abs(proj-alt).max()),float(abs(centered-local).max()))
                        assert worst<1e-8
                        row[n,:len(grid)]=proj
                    row[2,:len(grid)]=power[:,:2]
                    assert np.array_equal(row[0,:,0],row[1,:,0]) and np.array_equal(row[0,:,0],row[3,:,0])
                rows.append(meta)
        if (i+1)%6==0:
            print('draws',i+1,'inputs',len(rows),'unique',len(seen),'seconds',round(time.monotonic()-start,1),flush=True)
        assert time.monotonic()-start<3600
    assert len(rows)==960 and np.isfinite(raw).all()
    assert all(r['origin']==i-36 for i,r in enumerate(rows) if r['case']=='Flip')
    assert [(r['draw'],r['case'],r['view']) for r in rows]==[(i,c,v) for i in range(24) for c in src.CASES for v in VIEWS]
    assert len({r['matched'] for r in rows})==24
    assert sha(REF)==fixed and sha(acoustic.PIN)==PIN
    with RAW.open('xb') as f:
        np.savez_compressed(f,raw=raw,ticks=ticks)
    stamp=dict(noise=src.POLICY,ref=fixed,raw=sha(RAW),entries=rows,projection_error=worst,
               seconds=time.monotonic()-start,bytes=RAW.stat().st_size)
    assert stamp['bytes']<64*2**20 and stamp['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('Sealed S44',sha(SEAL),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1,user_api='blas'):
        main()
