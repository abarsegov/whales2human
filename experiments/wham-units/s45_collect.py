"""S45. Capture frozen projections before looking at any paired effects."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import LOCK,TRAIN,MODEL,MAP,sha,code
from s44_collect import capture,clock,Encoder,DIGESTS,FIR,inventory,PAIR,DEN,digest
from s44_acoustic import powers
from s45_source import render,crop
import s45_source as src
TRACKS=ROOT/'s45-tracks.npz'
SEAL=ROOT/'s45-seal.json'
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
    return prior,h,ac


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    start=time.monotonic()
    assert not SEAL.exists() and not TRACKS.exists()
    prior,h,ac=prepare()
    sources={p.name:code(p) for p in sorted(ROOT.glob('s45_*.py'))}
    times=np.stack([clock(False)[1][1:],clock(True)[1]])
    assert times.shape==(2,459) and np.all(times[0]-times[1]==3000000)
    assert np.array_equal(abs(times[0,:,None]-times[1,None,:])<=12288000,np.eye(459,dtype=bool))
    model=Encoder('cuda')
    eng=render(24)[0]
    batch=np.stack([crop(eng[j,0],0) for j in (0,7)])
    a,g=capture(model,batch,False)
    b,u=capture(model,batch,False)
    assert np.array_equal(g,u) and all(np.array_equal(a[k],b[k]) for k in a)
    print('Engineering and clock checks passed',flush=True)
    before=len(prior)
    seen={digest(x.tobytes()) for x in batch}
    assert len(seen)==2 and prior.isdisjoint(seen)
    ids=[]
    worst=energy=0.
    tracks=np.full((24,9,2,6,459),np.nan)
    for d in range(0,24,2):
        current=[]
        for i in (d,d+1):
            waves,err=render(i)
            current.append(waves)
            energy=max(energy,err)
        for j in range(9):
            for v in range(2):
                batch=np.stack([crop(w[j,v],v) for w in current])
                for row,x in enumerate(batch):
                    fp=digest(x.tobytes())
                    assert fp not in prior and fp not in seen
                    seen.add(fp)
                    ids.append(dict(draw=d+row,j=j,v=v,input=fp))
                feats,t=capture(model,batch,bool(v))
                assert np.array_equal(t[-459:],times[v])
                hh=feats['H'][:,-459:].astype(np.float64)
                out=hh@h
                alt=np.einsum('btk,kd->btd',hh,h,optimize=False)
                worst=max(worst,float(abs(alt-out).max()))
                assert worst<1.e-8
                loc=np.rint(times[v]/DEN).astype(int)
                for row,w in enumerate(current):
                    p=powers(w[j,v],loc)@ac
                    assert np.isnan(tracks[d+row,j,v]).all()
                    tracks[d+row,j,v]=np.column_stack((out[row,:,:3],p[:,1],out[row,:,3],p[:,0])).T
        if d%6==4:
            print('Draws',d+2,'unique',len(ids),'elapsed',round(time.monotonic()-start,2),flush=True)
        assert time.monotonic()-start<3600
    assert len(ids)==432 and len(seen)==434 and np.isfinite(tracks).all()
    assert sources=={p.name:code(p) for p in sorted(ROOT.glob('s45_*.py'))}
    assert sha(LOCK)==FIT and sha(ROOT/'s44-acoustic.npz')==MAP
    with TRACKS.open('xb') as f:
        np.savez_compressed(f,tracks=tracks,ticks=times)
    meta=dict(fit=FIT,maps=MAP,sources=sources,prior=before,ids=ids,tracks=sha(TRACKS),
              projection_error=worst,energy_error=energy,seconds=time.monotonic()-start)
    assert meta['seconds']<3600
    with SEAL.open('x') as f:
        json.dump(meta,f,indent=2,allow_nan=False)
    print('Sealed 432 inputs',sha(SEAL),flush=True)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
