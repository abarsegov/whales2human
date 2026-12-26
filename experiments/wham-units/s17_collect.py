"""Matched factorial collection on the locked S13 adapter and timing support."""
import sys
import json
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from s4_engine import Encoder,FIR,require
from s4_collect import DIGESTS
from s12_collect import prepare,digest
import s17_source as src

CACHE=ROOT/'s17_cache'
SOURCE='a13a915e7e18e89a1461274220cc5ce98ccf4a82c60db715be44aa3ee3ab507a'
COLLECT='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
MAPS='e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4'
GROUPS=[(g+'_'+f+'_pos',g+'_'+f+'_neg') for g in ('grid','free') for f in ('old','new')]
GROUPS.append(('grid_noise','free_noise'))


def paired(pressure):
    return prepare({'item':{'a':pressure}},'item')


def main():
    t=time.monotonic()
    require(__debug__ and np.array_equal(src.FIR,FIR),'source checks')
    for n,h in {**DIGESTS,'s12_collect.py':COLLECT,'s17_source.py':SOURCE}.items():
        require(digest((ROOT/n).read_text('utf8').encode())==h,n)
    require(digest((ROOT/'s13-maps.npz').read_bytes())==MAPS,'S13 coefficients')
    code=digest(Path(__file__).read_text('utf8').encode())
    CACHE.mkdir(exist_ok=True)
    require(not list(CACHE.iterdir()),'existing archive')
    older=set()
    for n in (12,13,14,15):
        manifest=json.loads((ROOT/f's{n}_cache'/'complete.json').read_text())
        older.update(e['input'] for e in manifest)
    eng=src.records(24)['waves']
    batch=np.stack([paired(eng[k])[0] for k in ('grid_old_pos','free_new_neg')])
    model=Encoder('cuda')
    a,b=model.encode(batch),model.encode(batch)
    require(all(np.array_equal(a[k],b[k]) for k in ('H','D')),'repeatability')
    print('Engineering checks passed',flush=True)
    seen=set()
    draws=set()
    archive=[]
    size=0
    for i in range(24):
        r=src.records(i)
        require(r['matched'] not in draws and 0<=r['error']<1e-10,'parameters')
        draws.add(r['matched'])
        for names in GROUPS:
            group=[paired(r['waves'][c]) for c in names]
            x=np.stack([entry[0] for entry in group])
            feats=model.encode(x)
            for ix,c in enumerate(names):
                wave,p,inside=group[ix]
                ck=digest(wave.tobytes())
                require(ck not in older and ck not in seen,'duplicate input')
                seen.add(ck)
                arrays={'P':p,'H':feats['H'][ix],'D':feats['D'][ix]}
                require(all(arrays[k].shape==(40,d) and np.isfinite(arrays[k]).all()
                            for k,d in [('P',1),('H',1280),('D',32)]),'features')
                file=CACHE/f'{i:02d}-{c}.npz'
                with file.open('xb') as f:
                    np.savez(f,**arrays)
                size+=file.stat().st_size
                archive.append(dict(draw=i,case=c,code=code,matched=r['matched'],input=ck,
                                    interior=inside,energy=float(r['error']),empty=r['empty'],
                                    sha=digest(file.read_bytes())))
        require(time.monotonic()-t<3600 and size<500*2**20,'resource limit')
        if (i+1)%4==0:
            print('draws',i+1,'inputs',len(archive),'seconds',round(time.monotonic()-t,1),
                  'MiB',size//2**20,flush=True)
    require(len(archive)==240 and len(draws)==24,'coverage')
    (CACHE/'complete.json').write_text(json.dumps(archive,indent=2)+'\n',encoding='utf8')
    print('S17 collection complete')


if __name__=='__main__':
    main()
