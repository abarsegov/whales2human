"""Independent renderings of spectral sequences with matched reversal controls."""
from pathlib import Path
import sys
import time
import json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from s12_collect import digest,prepare
from s4_engine import Encoder,require,FIR
from s4_collect import DIGESTS
import s24_source as src
from s22_fit import FIT,AXES,sha,code as script_hash,MANIFESTS

CACHE=ROOT/'s24_cache'
SOURCE='f64769e194392bb2c8608b8a96ab19facd17f15c23c314da80fd94b3d6251eda'
OLD='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
HISTORY='2c325699cf9e5864553cbaf2b114ac9bf5410eb924148ade3ad2b08a8fdb93b9'
CAL=(('query','null'),('blank',))
TEST=(('query','forward'),('third','reverse'),('null','blank'),('forward_B','third_B'),
      ('forward_early','third_early'),('qnoise','tnoise'),('snoise',))


def main():
    start=time.monotonic()
    require(__debug__,'source assertions disabled')
    code=digest(Path(__file__).read_text('utf8').encode())
    for n,h in {**DIGESTS,'s12_collect.py':OLD,'s24_source.py':SOURCE}.items():
        require(digest((ROOT/n).read_text('utf8').encode())==h,n)
    require(np.array_equal(FIR,src.FIR),'filter')
    fit=json.loads(FIT.read_text())
    require(fit['axes']==sha(AXES)=='30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff' and fit['code']==script_hash(ROOT/'s22_fit.py')
            and fit['manifests']==MANIFESTS,'training drift')
    prior=set()
    for study,expected in {**MANIFESTS,'s15':HISTORY,'s22':'d63b1c2c53a50280695ded2e06bef6ba6fe02b2fda26de909a7580a24ef17557'}.items():
        file=ROOT/(study+'_cache')/'complete.json'
        require(sha(file)==expected,'manifest')
        prior.update(e['input'] for e in json.loads(file.read_text()))
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'existing archive')
    eng=src.records(48)
    batch=np.stack([prepare(eng,c)[0] for c in ('query','forward')])
    model=Encoder('cuda')
    a,b=model.encode(batch),model.encode(batch)
    require(all(np.array_equal(a[k],b[k]) for k in ('H','D')),'repeatability')
    print('Engineering inputs and repeatability passed',flush=True)
    seen=set()
    draws=set()
    archive=[]
    size=0
    for i in range(48):
        r=src.records(i)
        matched=r['query']['matched']
        require(matched not in draws,'duplicate draw')
        draws.add(matched)
        known={}
        for names in CAL if i<24 else TEST:
            group=[prepare(r,c) for c in names]
            batch=np.stack([item[0] for item in group])
            feats=model.encode(batch,names[0].endswith('_early'))
            for ix,c in enumerate(names):
                x,p,interior=group[ix]
                require(r[c.split('_')[0]]['matched']==matched,'nuisance mismatch')
                if c.endswith('_early'):
                    require(known[c.split('_')[0]]==interior,'crop mismatch')
                ck=digest(x.tobytes())
                require(ck not in seen and ck not in prior,'duplicate input')
                seen.add(ck)
                known[c]=interior
                arrays={'P':p,**{arm:feats[arm][ix] for arm in ('H','D')}}
                require(all(arrays[k].shape==(40,d) and np.isfinite(arrays[k]).all()
                            for k,d in [('P',1),('H',1280),('D',32)]),'features')
                file=CACHE/f'{i:02d}-{c}.npz'
                with file.open('xb') as f:
                    np.savez(f,**arrays)
                size+=file.stat().st_size
                archive.append(dict(draw=i,case=c,code=code,matched=matched,input=ck,
                                    interior=interior,energy=r['energy_error'],
                                    spectrum=r['spectrum_error'],sha=digest(file.read_bytes())))
        require(time.monotonic()-start<3600 and size<500*2**20,'resource limit')
        if i in (11,23,29,35,41,47):
            print('draws',i+1,'inputs',len(archive),'seconds',round(time.monotonic()-start,1),
                  'MiB',size//2**20,flush=True)
    require(len(archive)==384 and len(draws)==48,'coverage')
    (CACHE/'complete.json').write_text(json.dumps(archive,indent=2)+'\n',encoding='utf8')
    stamp=dict(manifest=sha(CACHE/'complete.json'),source=SOURCE,fit=sha(FIT),
               code=code,seconds=time.monotonic()-start)
    require(stamp['seconds']<3600,'collection budget')
    with (CACHE/'s24.json').open('x') as f:
        json.dump(stamp,f,indent=2)
    print('S24 collection complete')


if __name__=='__main__':
    main()
