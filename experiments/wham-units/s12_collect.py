"""S12 matched collection on the frozen W v1.1 extractor."""
import sys
from pathlib import Path
import json
import time
from hashlib import sha256
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from s4_engine import Encoder,require,ADVANCE,RATE,CUT,FIR
from s4_collect import DIGESTS
import s12_source as src

CACHE=ROOT/'s12_cache'
SOURCE='8c7a0f2d9370e2d4a09456ec238687a4f772b0490f9fc07b459b50c0438a719b'
CASES=src.FAMILIES+('binary_B','phase_B','binary_early','phase_early')


def digest(data):
    return sha256(data).hexdigest()


def controls(i):
    v=src.latent(i)
    x,y=v['binary'],v['phase']
    require(x.shape==y.shape==(40,) and (x>0).sum()==20 and
            len(np.unique(x))==2 and np.count_nonzero(x!=np.roll(x,1))==8,'binary')
    require(all(np.max(np.abs(z))<=.95+1e-14 for z in v.values()),'contrast')
    require(np.array_equal(np.sort(x),np.sort(v['shuffle'])),'shuffle')
    def ac(z):
        return np.asarray([z@np.roll(z,k) for k in range(40)])
    spectral=float(np.max(abs(abs(np.fft.rfft(x))-abs(np.fft.rfft(y)))))
    circular=float(np.max(abs(ac(x)-ac(y))))
    require(max(spectral,circular)<1e-10,'power match')
    records={c:src.record(i,c) for c in src.FAMILIES}
    require(len({item['matched'] for item in records.values()})==1,'draw drift')
    error=0.
    for channel in ('a','b'):
        for case,r in records.items():
            data=r[channel]
            require(data.shape==(11*RATE,) and np.isfinite(data).all() and
                    np.abs(data).max()<1,'invalid pressure')
            if case=='noise':
                continue
            ref=records['noise']['energy_'+channel]+src._rng_gain(i)**2
            energy=np.square(data.reshape(110,1600)).sum(axis=1)
            error=max(error,float(np.max(abs(energy-ref)/ref)))
    require(error<1e-10,'energy drift')
    return records,dict(spectrum=spectral,circular=circular,energy=error)


def prepare(records,case):
    c=case.split('_')[0]
    key='b' if case.endswith('_B') else 'a'
    pressure=records[c][key]
    delta=ADVANCE if case.endswith('_early') else 0
    start=RATE-delta
    x=pressure[start:start+CUT]
    interior=x[5*RATE+delta:9*RATE+delta]
    require(len(x)==CUT and np.array_equal(interior,pressure[6*RATE:10*RATE]),'clock')
    power=abs(np.fft.rfft(interior.reshape(40,1600),axis=1))**2
    f=np.fft.rfftfreq(1600,d=1/RATE)
    low=power[:,(f>=2000)&(f<4750)].sum(1)
    high=power[:,(f>=4750)&(f<=7500)].sum(1)
    require(np.all(low+high>0),'zero power')
    return x,((low-high)/(low+high))[:,None],digest(interior.tobytes())


def main():
    start=time.monotonic()
    code=digest(Path(__file__).read_text('utf8').encode())
    for name,h in {**DIGESTS,'s12_source.py':SOURCE}.items():
        require(digest((ROOT/name).read_text('utf8').encode())==h,name)
    require(RATE==16000 and np.array_equal(src.FIR,FIR) and
            800-400-192>=0 and 800+400+192<1600,'support')
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'existing archive')
    eng,_=controls(24)
    batch=np.stack([prepare(eng,c)[0] for c in ('binary','phase')])
    model=Encoder('cuda')
    a,b=model.encode(batch),model.encode(batch)
    require(all(np.array_equal(a[k],b[k]) for k in ('H','D')),'repeatability')
    print('Engineering input and bit repeatability passed',flush=True)
    seen=set()
    draws=set()
    archive=[]
    size=0
    for i in range(24):
        records,err=controls(i)
        matched=records['binary']['matched']
        require(matched not in draws,'draw repeated')
        draws.add(matched)
        data={c:prepare(records,c) for c in CASES}
        for c in ('binary','phase'):
            require(data[c][2]==data[c+'_early'][2],'shift')
        for names in (CASES[:2],CASES[2:4],CASES[4:5],CASES[5:7],CASES[7:9]):
            batch=np.stack([data[c][0] for c in names])
            require(len(set(c.endswith('_early') for c in names))==1,'mixed crop')
            feats=model.encode(batch,names[0].endswith('_early'))
            for ix,c in enumerate(names):
                x,p,interior=data[c]
                ck=digest(x.tobytes())
                require(ck not in seen,'duplicate input')
                seen.add(ck)
                arrays={'P':p,**{arm:feats[arm][ix] for arm in ('H','D')}}
                require(all(arrays[k].shape==(40,d) and np.isfinite(arrays[k]).all()
                            for k,d in [('P',1),('H',1280),('D',32)]),'features')
                file=CACHE/f'{i:02d}-{c}.npz'
                with file.open('xb') as f:
                    np.savez(f,**arrays)
                size+=file.stat().st_size
                archive.append(dict(draw=i,case=c,code=code,matched=matched,input=ck,
                                    interior=interior,errors=err,sha=digest(file.read_bytes())))
        require(time.monotonic()-start<3600 and size<500*2**20,'resource limit')
        if (i+1)%4==0:
            print('draws',i+1,'inputs',len(archive),'seconds',round(time.monotonic()-start,1),
                  'MiB',size//2**20,flush=True)
    require(len(archive)==216 and len(draws)==24,'coverage')
    (CACHE/'complete.json').write_text(json.dumps(archive,indent=2)+'\n',encoding='utf8')
    print('S12 collection complete')


if __name__=='__main__':
    main()
