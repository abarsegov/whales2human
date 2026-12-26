"""Synthetic transition collection and exact twin identity audit."""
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
import s14_source as src

CACHE=ROOT/'s14_cache'
SOURCE='bdb60f0785e34803294ef17a01c8b4cfda4de59803e014dec1fa04031975fb65'
OLD='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
MAPS='e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4'
CAL=(('broad','flat'),('noise',))
TEST=(('sharp','broad'),('flat','noise'),('sharp_B','broad_B'),('sharp_early','broad_early'))


def check_pair(r):
    require(r['clearance']>0 and r['energy_error']<1e-10,'source invariants')
    identities=[]
    for k in ('a','b'):
        x,y=r['sharp'][k],r['twin'][k]
        require(x.tobytes()==y.tobytes() and x.tobytes()!=r['broad'][k].tobytes(),'twin')
        identities.append(digest(x.tobytes()))
    return identities


def main():
    start=time.monotonic()
    require(__debug__,'source assertions disabled')
    code=digest(Path(__file__).read_text('utf8').encode())
    for n,h in {**DIGESTS,'s12_collect.py':OLD,'s14_source.py':SOURCE}.items():
        require(digest((ROOT/n).read_text('utf8').encode())==h,n)
    require(np.array_equal(FIR,src.FIR),'filter')
    require(digest((ROOT/'s13-maps.npz').read_bytes())==MAPS,'fixed S13 maps')
    prior=set()
    for run in ('s12_cache','s13_cache'):
        ledger=json.loads((ROOT/run/'complete.json').read_text())
        require(len(ledger)==216,'prior coverage')
        prior.update(e['input'] for e in ledger)
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'existing archive')
    eng=src.records(43)
    check_pair(eng)
    batch=np.stack([prepare(eng,c)[0] for c in ('sharp','broad')])
    model=Encoder('cuda')
    a,b=model.encode(batch),model.encode(batch)
    require(all(np.array_equal(a[k],b[k]) for k in ('H','D')),'repeatability')
    print('Engineering twins and repeatability passed',flush=True)
    seen=set()
    draws=set()
    archive=[]
    size=0
    for i in range(43):
        r=src.records(i)
        twins=check_pair(r)
        matched=r['sharp']['matched']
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
                                    interior=interior,energy=r['energy_error'],twins=twins,
                                    clearance=r['clearance'],sha=digest(file.read_bytes())))
        require(time.monotonic()-start<3600 and size<500*2**20,'resource limit')
        if i in (9,18,24,30,36,42):
            print('draws',i+1,'inputs',len(archive),'seconds',round(time.monotonic()-start,1),
                  'MiB',size//2**20,flush=True)
    require(len(archive)==249 and len(draws)==43,'coverage')
    (CACHE/'complete.json').write_text(json.dumps(archive,indent=2)+'\n',encoding='utf8')
    print('S14 collection complete')


if __name__=='__main__':
    main()
