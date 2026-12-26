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
import s26_source as src
from s22_fit import FIT,AXES,sha,code as script_hash,MANIFESTS

CACHE=ROOT/'s26_cache'
SOURCE='b83da06027aed31318d947562c8f505387149a9ca055922de377af4b63de94c8'
OLD='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
HISTORY='2c325699cf9e5864553cbaf2b114ac9bf5410eb924148ade3ad2b08a8fdb93b9'
CAL=(('query','null'),('blank',))
TEST=(('query','forward'),('third','reverse'),('null','blank'),('forward_B','third_B'),
      ('forward_early','third_early'),('qnoise','tnoise'),('snoise',),('orphan',))


def main():
    start=time.monotonic()
    require(__debug__,'source assertions disabled')
    code=digest(Path(__file__).read_text('utf8').encode())
    for n,h in {**DIGESTS,'s12_collect.py':OLD,'s26_source.py':SOURCE}.items():
        require(digest((ROOT/n).read_text('utf8').encode())==h,n)
    require(np.array_equal(FIR,src.FIR),'filter')
    fit=json.loads(FIT.read_text())
    require(fit['axes']==sha(AXES)=='30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff' and fit['code']==script_hash(ROOT/'s22_fit.py')
            and fit['manifests']==MANIFESTS,'training drift')
    prior=set()
    for study,expected in {**MANIFESTS,'s15':HISTORY,'s24':'a697bb363d707bd90ff06501b89e781c273f8d312900d69ae8236a5cc8874357','s22':'d63b1c2c53a50280695ded2e06bef6ba6fe02b2fda26de909a7580a24ef17557'}.items():
        file=ROOT/(study+'_cache')/'complete.json'
        require(sha(file)==expected,'manifest')
        prior.update(e['input'] for e in json.loads(file.read_text()))
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'existing archive')
    eng=src.records(48,'Real')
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
        for panel in ('Real','Binary'):
            r=src.records(i,panel)
            if panel=='Real':
                paired=(r['geometry'],r['truth'])
                noise={}
            else:
                require(paired==(r['geometry'],r['truth']),'pair geometry')
            if i>=24:
                for name in ('qnoise','tnoise','snoise'):
                    val=digest(prepare(r,name)[0].tobytes())
                    require(noise.setdefault(name,val)==val,'unpaired noise')
            matched=r['query']['matched']
            require(matched not in draws,'duplicate draw')
            draws.add(matched)
            known={}
            for names in CAL if i<24 else TEST:
                if panel=='Binary':
                    names=tuple(c for c in names if not c.endswith('noise'))
                    if not names:
                        continue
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
                    file=CACHE/f'{panel}-{i:02d}-{c}.npz'
                    with file.open('xb') as f:
                        np.savez(f,**arrays)
                    size+=file.stat().st_size
                    archive.append(dict(panel=panel,geometry=r['geometry'],draw=i,case=c,code=code,matched=matched,input=ck,
                                        interior=interior,energy=r['energy_error'],
                                        spectrum=r['spectrum_error'],sha=digest(file.read_bytes())))
        require(time.monotonic()-start<3600 and size<500*2**20,'resource limit')
        if i in (11,23,29,35,41,47):
            print('draws',i+1,'inputs',len(archive),'seconds',round(time.monotonic()-start,1),
                  'MiB',size//2**20,flush=True)
    require(len(archive)==744 and len(draws)==96,'coverage')
    (CACHE/'complete.json').write_text(json.dumps(archive,indent=2)+'\n',encoding='utf8')
    stamp=dict(manifest=sha(CACHE/'complete.json'),source=SOURCE,fit=sha(FIT),
               code=code,seconds=time.monotonic()-start)
    require(stamp['seconds']<3600,'collection budget')
    with (CACHE/'s26.json').open('x') as f:
        json.dump(stamp,f,indent=2)
    print('S26 collection complete')


if __name__=='__main__':
    main()
