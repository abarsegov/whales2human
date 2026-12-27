"""S52. Seal frozen responses for local and exterior crossings before profiling."""
import sys,time,json,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import LOCK,TRAIN,MODEL,MAP,sha,code
from s44_collect import capture,clock,Encoder,DIGESTS,FIR,inventory,PAIR,DEN,digest
from s44_acoustic import powers
from s52_source import render,crop
import s52_source as src
TRACKS=ROOT/'s52-tracks.npz'
SEAL=ROOT/'s52-seal.json'
FIT='33d1525cd73b173a1cf9506c09687d35a7a26b8e8bb4d7a16531182d163ecef6'


def prepare():
    for n,p in {**DIGESTS,**{"s44_collect.py":"c1f3998ed846b8227acaf326ef5bdfa2d073835f6541762986c84a67f9584ad6","s43_pair.py":"9eb2b26a0ec5d5cb03a70398fd41fbfb75c62a3371de8c6df99d9cd863410c52","s44_acoustic.py":"57d20de3f765ed5afa50bdc7a152b0e8946b1577da664e5f35b9261b6c0503d7","s28_collect.py":"381237bffca6efe33f178c06f07a0cadf7a281df4e2256d00d753e00427f7f04"}}.items():
        assert code(ROOT/n)==p,n
    assert DEN==88200 and np.array_equal(src.FIR,FIR)
    assert sha(LOCK)==FIT
    stamp=json.loads(LOCK.read_text())
    assert sha(MODEL)==stamp['model'] and sha(TRAIN)==stamp['training']
    assert code(ROOT/'s45_fit.py')==stamp['source']
    assert sha(ROOT/'s44-acoustic.npz')==MAP and sha(PAIR)=='f8ec4663cbeae1edbbcedfbd422f6002525ac692bb81fbca1a85d55f50621a43'
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as w:
        assert np.array_equal(w['C'][:,0],w['Z'][:,0]) and np.array_equal(w['S'][:,0],w['Z'][:,0])
        h=np.stack([w['C'][:,1],w['Z'][:,1],w['S'][:,1],w['C'][:,0]],1)
        ac=w['A']
    prior=inventory()
    for n,p in [('s43','580278184295666e0294f8ad79dd0ec9b85900f5f92b01cfb49e77e3f7549ce1'),
                ('s44','d55bcaac7ae465b2ef0adb32dc411adf613b7f6df85eeca93e2cf2d218864ed3')]:
        path=ROOT/(n+'-seal.json')
        assert sha(path)==p
        stamps=json.loads(path.read_text())['entries']
        assert len(stamps)==960
        prior.update(r['input'] for r in stamps)
    for row in json.loads(PAIR.read_text())['rows']:
        assert row['A'] in prior and row['F'] not in prior
        prior.add(row['F'])
    path=ROOT/'s45-seal.json'
    assert sha(path)=='cb62cd3aa7bf7f6d52ab3d928b02c23b1e3a0854e7352702073816b7062aead3'
    past=json.loads(path.read_text())['ids']
    assert len(past)==432 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    path=ROOT/'s46-seal.json'
    assert sha(path)=='036cfc0b81248c190584d382eb5cd2895d29a536eec4eb8079c3ac1a7867bb86'
    past=json.loads(path.read_text())['ids']
    assert len(past)==480 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    path=ROOT/'s47-seal.json'
    assert sha(path)=='585b0767892002facdd362a5b13d961fcdecfe1cbbea3d1afab59a5c0ae94d15'
    past=json.loads(path.read_text())['ids']
    assert len(past)==384 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    path=ROOT/'s48-seal.json'
    assert sha(path)=='1160dc1f42be8ff1c5dbd26ec1b4c940c4a1ac8db16bd9ecd050bf7da1217699'
    past=json.loads(path.read_text())['ids']
    assert len(past)==768 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    assert len(prior)==18226
    path=ROOT/'s49-seal.json'
    assert sha(path)=='7f0f3156f26d5cfd38eac13244c6aa1928481a8094c663afc396cdb142632fb2'
    past=json.loads(path.read_text())['ids']
    assert len(past)==768 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    assert len(prior)==18994
    path=ROOT/'s50-seal.json'
    assert sha(path)=='361de2a4a5a256d032626c22e01b62275d3b9cb10ee2dad25a4ca351a814f0e4'
    past=json.loads(path.read_text())['ids']
    assert len(past)==768 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    assert len(prior)==19762
    path=ROOT/'s51-seal.json'
    assert sha(path)=='69b7a424358ddfcc0ccf3862905da47c6d8949e2d4fece925bac83f8b5c8085f'
    past=json.loads(path.read_text())['ids']
    assert len(past)==768 and set(r['input'] for r in past).isdisjoint(prior)
    prior.update(r['input'] for r in past)
    assert len(prior)==20530
    return prior,h,ac


def inspect_inputs(model,waves,refs):
    audit={}
    for c,v,e in np.ndindex(2,2,2):
        origin=16000-7000*v
        idx=np.concatenate([np.arange(((int(k)-origin-3040)*441+159)//160,
                                      (int(k)-origin-800)*441//160+1) for k in refs])
        for j in (6,0,2,4):
            version=j+e
            x=crop(waves[c,version,v],v)
            y=model.adapter.codec_input(x)
            assert y.dtype==np.float32 and y.shape==(441000,) and np.isfinite(y).all()
            peak=int(np.argmax(abs(y)))
            level=float(abs(y[peak]))
            assert abs(level-.99)<=1e-6 and abs(peak-(24000-origin)*441/160)<=8
            # A peak at .99 and RMS strictly below the nominal .05 require limiting.
            assert np.sqrt(np.mean(y.astype(float)**2))<.05
            view=y[idx].astype(float)
            if j==6:
                base=view
            diff=view-base
            err=float(abs(diff).max())
            rel=float(np.linalg.norm(diff)/np.linalg.norm(base))
            assert max(err,rel)<=1e-9,(c,v,version,err,rel)
            audit[c,version,v]=dict(codec=digest(y.tobytes()),peak=peak,peak_level=level,
                                    neq=int(np.count_nonzero(diff)),max_abs=err,rel=rel)
    assert len(audit)==32 and len({w['codec'] for w in audit.values()})==32
    return audit


def observed(model,batch,early,expected):
    # Observe tensor bytes at the entry to the unmodified bound codec method.
    original=model.codec.encode
    assert 'encode' not in vars(model.codec)
    calls=[]
    def checked(y,rate):
        assert rate==44100 and tuple(y.shape)==(2,1,441000)
        actual=[digest(a.tobytes()) for a in y.detach().cpu().numpy()]
        assert actual==expected
        calls.append(1)
        return original(y,rate)
    holder=[]
    def remember(module,args):
        assert not holder
        holder.append(args[0].detach().cpu().numpy().copy(order='K'))
    handle=model.coarse.register_forward_pre_hook(remember)
    model.codec.encode=checked
    try:
        feats,t=capture(model,batch,early)
    finally:
        handle.remove()
        del model.codec.encode
    assert calls==[1] and model.codec.encode==original
    feats['U'],=holder
    assert feats['U'].shape==(2,32,575)
    return feats,t


def fingerprints(x):
    assert x.dtype==np.float32 and x.shape==(575,32) and np.isfinite(x).all()
    return np.frombuffer(b''.join(hashlib.sha256(f.tobytes()).digest() for f in x),
                         dtype=np.uint8).reshape((575,32))


def direct(model,u,v,h):
    import torch
    seen=[]
    def check(_,args):
        actual=args[0].detach().cpu().numpy()
        assert not seen and actual.dtype==u.dtype and actual.shape==u.shape
        assert actual.tobytes()==u.tobytes()
        for row in actual:
            seen.append(np.frombuffer(hashlib.sha256(fingerprints(row.T).tobytes()).digest(),np.uint8))
    handle=model.coarse.register_forward_pre_hook(check)
    try:
        with torch.inference_mode():
            x=torch.from_numpy(u).to(model.device)
            _,blocks=model.coarse(x,return_activations=True)
            resp=blocks[9].detach().cpu().numpy()
    finally:
        handle.remove()
    assert len(seen)==2 and resp.shape==(2,575,1280)
    raw=resp[:,clock(bool(v))[0],:][:,-459:].astype(np.float64)@h
    return raw[:,:,0],np.stack(seen)


def crossed(local,solo,v,targets):
    ticks=(16000-7000*v)*DEN+(2*np.arange(575)+1)*768*16000
    delta=ticks[:,None]-targets[None,:]*DEN
    changed=np.zeros(575,bool)
    for x in (local,solo):
        changed|=np.any(x[0].view(np.uint32)!=x[1].view(np.uint32),axis=0)
    assert changed.any() and local.strides==solo.strides
    for m,(lo,hi) in enumerate(((-190,-50),(-320,300))):
        mask=changed|np.any((delta>=lo*16*DEN)&(delta<=hi*16*DEN),axis=1)
        assert mask.any() and not mask.all()
        for arm in range(2):
            a,b=(local,solo) if arm==0 else (solo,local)
            out=np.empty_like(solo,order='K')
            out[:,:,mask]=a[:,:,mask]
            out[:,:,~mask]=b[:,:,~mask]
            assert out.strides==solo.strides
            assert out[0,:,~mask].tobytes()==out[1,:,~mask].tobytes()
            yield m,arm,mask,out


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    start=time.monotonic()
    assert not SEAL.exists() and not TRACKS.exists()
    prior,h,ac=prepare()
    sources={p.name:code(p) for p in sorted(ROOT.glob('s52_*.py'))}
    times=np.stack([clock(False)[1][1:],clock(True)[1]])
    assert times.shape==(2,459) and np.all(times[0]-times[1]==3000000)
    assert np.array_equal(abs(times[0,:,None]-times[1,None,:])<=12288000,np.eye(459,dtype=bool))
    model=Encoder('cuda')
    eng,refs,_=render(24)
    smoke=inspect_inputs(model,eng,refs)
    batch=np.stack([crop(eng[0,j,0],0) for j in (0,3)])
    a,g=observed(model,batch,False,[smoke[0,j,0]['codec'] for j in (0,3)])
    second=batch.copy()
    second[1]=crop(eng[1,1,0],0)
    assert not np.array_equal(batch[1],second[1])
    b,u=observed(model,second,False,[smoke[c,j,0]['codec'] for c,j in ((0,0),(1,1))])
    assert np.array_equal(g,u) and all(np.array_equal(a[k][0],b[k][0]) for k in a)
    print('Engineering and clock checks passed',flush=True)
    before=len(prior)
    seen={digest(x.tobytes()) for x in batch}
    seen.add(digest(second[1].tobytes()))
    assert len(seen)==3 and prior.isdisjoint(seen)
    ids=[]
    worst=0.
    energy=[]
    tracks=np.full((24,2,8,2,6,459),np.nan)
    upstream=np.empty((24,2,8,2,575,32),np.uint8)
    masks=np.empty((24,2,2,2,575),bool)
    patch_ids=np.empty((24,2,2,2,2,2,32),np.uint8)
    patch=np.full((24,2,2,2,2,2,459),np.nan)
    replay_error=0.
    replays=hybrids=0
    seen_codec=set(q['codec'] for q in smoke.values())
    targets=np.empty((24,5),np.int64)
    for d in range(24):
        waves,targets[d],err=render(d)
        energy.append(err)
        audit=inspect_inputs(model,waves,targets[d])
        new={w['codec'] for w in audit.values()}
        assert new.isdisjoint(seen_codec)
        seen_codec.update(new)
        bank={}
        for c,first in np.ndindex(2,4):
            for v in range(2):
                batch=np.stack([crop(waves[c,p,v],v) for p in (first*2,first*2+1)])
                for p,x in enumerate(batch,first*2):
                    fp=digest(x.tobytes())
                    assert fp not in prior and fp not in seen
                    seen.add(fp)
                    ids.append(dict(draw=d,c=c,p=p,v=v,input=fp,**audit[c,p,v]))
                expected=[a['codec'] for a in ids[-2:]]
                feats,t=observed(model,batch,bool(v),expected)
                assert np.array_equal(t[-459:],times[v])
                bank[c,first,v]=feats["U"]
                hh=feats['H'][:,-459:].astype(np.float64)
                out=hh@h
                alt=np.einsum('btk,kd->btd',hh,h,optimize=False)
                worst=max(worst,float(abs(alt-out).max()))
                assert worst<1.e-8
                loc=np.rint(times[v]/DEN).astype(int)
                for k,p in enumerate((first*2,first*2+1)):
                    z=feats['U'][k].T
                    assert z[clock(bool(v))[0][-459:]].tobytes()==feats['D'][k,-459:].tobytes()
                    upstream[d,c,p,v]=fingerprints(z)
                    spec=powers(waves[c,p,v],loc)@ac
                    assert np.isnan(tracks[d,c,p,v]).all()
                    tracks[d,c,p,v]=np.column_stack((out[k,:,:3],spec[:,1],out[k,:,3],spec[:,0])).T
        for c,v in np.ndindex(2,2):
            local,solo=bank[c,0,v],bank[c,3,v]
            control,_=direct(model,solo,v,h)
            replays+=2
            diff=abs(control-tracks[d,c,6:8,v,0]).max()
            assert diff<=1.e-8
            replay_error=max(replay_error,float(diff))
            for m,arm,mask,u in crossed(local,solo,v,targets[d]):
                if arm==0:
                    masks[d,c,m,v]=mask
                else:
                    assert np.array_equal(mask,masks[d,c,m,v])
                y,fp=direct(model,u,v,h)
                patch[d,c,m,arm,:,v]=y
                patch_ids[d,c,m,arm,:,v]=fp
                hybrids+=2
        if d==0 or d%6==5:
            print('Draws',d+1,'unique',len(ids),'elapsed',round(time.monotonic()-start,2),flush=True)
        assert time.monotonic()-start<3600
    assert replays==192 and hybrids==768 and np.isfinite(patch).all()
    assert len(ids)==768 and len(seen)==771 and np.isfinite(tracks).all()
    assert sources=={p.name:code(p) for p in sorted(ROOT.glob('s52_*.py'))}
    assert sha(LOCK)==FIT and sha(ROOT/'s44-acoustic.npz')==MAP
    with TRACKS.open('xb') as f:
        np.savez_compressed(f,tracks=tracks,ticks=times,targets=targets,upstream=upstream,
                            patch=patch,patch_ids=patch_ids,masks=masks)
    meta=dict(fit=FIT,maps=MAP,sources=sources,prior=before,ids=ids,tracks=sha(TRACKS),
              projection_error=worst,replay_error=replay_error,replays=replays,hybrids=hybrids,
              energy_error=energy,seconds=time.monotonic()-start)
    assert meta['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(meta,f,indent=2,allow_nan=False)
    print('Sealed 768 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
