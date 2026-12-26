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
import s15_source as src

CACHE=ROOT/'s15_cache'
SOURCE='809fd87e42d82e04c33d500979342b111812e49b4c72884aa59f06fd56ad4066'
OLD='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
MAPS='e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4'
CAL=(('query','null'),)
TEST=CAL+(('forward','reverse'),('forward_B','reverse_B'),
          ('forward_early','reverse_early'),('qnoise','tnoise'))


def main():
    start=time.monotonic()
    require(__debug__,'source assertions disabled')
    code=digest(Path(__file__).read_text('utf8').encode())
    for n,h in {**DIGESTS,'s12_collect.py':OLD,'s15_source.py':SOURCE}.items():
        require(digest((ROOT/n).read_text('utf8').encode())==h,n)
    require(np.array_equal(FIR,src.FIR),'filter')
    require(digest((ROOT/'s13-maps.npz').read_bytes())==MAPS,'fixed S13 maps')
    prior=set()
    for run in ('s12_cache','s13_cache','s14_cache'):
        ledger=json.loads((ROOT/run/'complete.json').read_text())
        require(len(ledger)==(249 if run=='s14_cache' else 216),'prior coverage')
        prior.update(e['input'] for e in ledger)
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'existing archive')
    eng=src.records(43)
    batch=np.stack([prepare(eng,c)[0] for c in ('query','forward')])
    model=Encoder('cuda')
    a,b=model.encode(batch),model.encode(batch)
    require(all(np.array_equal(a[k],b[k]) for k in ('H','D')),'repeatability')
    print('Engineering inputs and repeatability passed',flush=True)
    seen=set()
    draws=set()
    archive=[]
    size=0
    for i in range(43):
        r=src.records(i)
        matched=r['query']['matched']
        require(matched not in draws,'duplicate draw')
        draws.add(matched)
        known={}
        for names in CAL if i<19 else TEST:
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
        if i in (9,18,24,30,36,42):
            print('draws',i+1,'inputs',len(archive),'seconds',round(time.monotonic()-start,1),
                  'MiB',size//2**20,flush=True)
    require(len(archive)==278 and len(draws)==43,'coverage')
    (CACHE/'complete.json').write_text(json.dumps(archive,indent=2)+'\n',encoding='utf8')
    print('S15 collection complete')


if __name__=='__main__':
    main()
