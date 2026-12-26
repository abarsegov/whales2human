"""Observe full code streams and the exact four consumed by the pinned S4 forward pass."""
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
from unittest.mock import patch
from threadpoolctl import threadpool_limits
import s27_source as src
from s22_fit import FIT,AXES,sha,code as script_hash,MANIFESTS


DATA=ROOT/'s27-data.npz'
STAMP=ROOT/'s27-seal.json'
SOURCE='53d4e135d06480f18a4c19701d57002f75b0c94c5e5f89b3dcdbb3a7c5caa125'
OLD='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'
HISTORY='2c325699cf9e5864553cbaf2b114ac9bf5410eb924148ade3ad2b08a8fdb93b9'


def capture(model,batch,early=False):
    """Observe the unmodified codec boundary and check the streams passed on."""
    seen={}
    enc=model.codec.encode
    embedding=model.coarse.embedding
    project=embedding.from_codes

    def encode(x,sr):
        assert not seen and sr==44100
        seen['raw32']=x.detach().cpu().numpy().copy()
        output=enc(x,sr)
        seen['codes']=output['codes'].detach().cpu().numpy().copy()
        return output

    def from_codes(x,codec):
        assert 'd' not in seen and codec is model.codec
        assert np.array_equal(x.detach().cpu().numpy(),seen['codes'][:,:4])
        d=project(x,codec)
        seen['d']=digest(d.detach().cpu().numpy().tobytes())
        return d

    with patch.object(model.codec,'encode',new=encode),patch.object(embedding,'from_codes',new=from_codes):
        feats=model.encode(batch,early)
    assert set(seen)=={'raw32','codes','d'}
    x,codes=seen['raw32'],seen['codes']
    assert x.shape==(2,1,441000) and x.dtype==np.float32 and np.isfinite(x).all()
    assert codes.shape==(2,14,575) and np.issubdtype(codes.dtype,np.integer)
    assert 0<=codes.min() and codes.max()<1024
    return feats,x[:,0],codes.astype(np.uint16),seen['d']


def main():
    start=time.monotonic()
    require(__debug__,'assertions disabled')
    require(not DATA.exists() and not STAMP.exists(),'existing archive')
    code=script_hash(Path(__file__))
    for n,h in {**DIGESTS,'s12_collect.py':OLD,'s27_source.py':SOURCE}.items():
        require(digest((ROOT/n).read_text('utf8').encode())==h,n)
    require(np.array_equal(FIR,src.FIR),'filter')
    fit=json.loads(FIT.read_text())
    require(fit['axes']==sha(AXES)=='30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff' and fit['code']==script_hash(ROOT/'s22_fit.py')
            and fit['manifests']==MANIFESTS,'training drift')
    prior=set()
    for study,expected in {**MANIFESTS,'s26':'83083485f21d0453878ef97e15ac6d0b5616478340cac326e13a2ea6a3772356','s15':HISTORY,'s24':'a697bb363d707bd90ff06501b89e781c273f8d312900d69ae8236a5cc8874357','s22':'d63b1c2c53a50280695ded2e06bef6ba6fe02b2fda26de909a7580a24ef17557'}.items():
        file=ROOT/(study+'_cache')/'complete.json'
        require(sha(file)==expected,'manifest')
        prior.update(e['input'] for e in json.loads(file.read_text()))
    with np.load(AXES,allow_pickle=False) as z:
        directions={a:z[a] for a in ('H','HR','D')}
    model=Encoder('cuda')
    eng=src.records(24)[0]
    batch=np.stack([prepare(eng,c)[0] for c in ('binary','p1')])
    standard=model.encode(batch)
    a,b=capture(model,batch),capture(model,batch)
    assert all(np.array_equal(standard[k],a[0][k]) and np.array_equal(a[0][k],b[0][k]) for k in ('H','D'))
    assert a[3]==b[3] and all(np.array_equal(a[k],b[k]) for k in (1,2))
    print('Engineering original and repeated capture agree',flush=True)
    shape=(24,3,8)
    data={k:np.full(shape,'',dtype='U64') for k in ('input','raw32','H','D','interior')}
    data.update(codes=np.zeros(shape+(14,575),dtype=np.uint16),
                tracks=np.zeros(shape+(4,40)),relative=np.zeros(shape),
                arms=np.array(['H','HR','D','P']),views=np.array(['A','B','E']),
                cases=np.array(src.FAMILIES))
    draws=set()
    energy=0.
    for i in range(24):
        records,fp,err=src.records(i)
        assert fp not in draws
        draws.add(fp)
        energy=max(energy,err)
        for v,suffix in enumerate(('','_B','_early')):
            base=None
            for j in range(0,8,2):
                group=[prepare(records,c+suffix) for c in src.FAMILIES[j:j+2]]
                batch=np.stack([item[0] for item in group])
                values,x,tokens,_=capture(model,batch,v==2)
                for ix,(native,p,interior) in enumerate(group):
                    pos=(i,v,j+ix)
                    h=digest(native.tobytes())
                    assert h not in prior
                    data['input'][pos]=h
                    data['interior'][pos]=interior
                    if v==2:
                        assert interior==data['interior'][i,0,j+ix]
                    data['raw32'][pos]=digest(x[ix].tobytes())
                    data['codes'][pos]=tokens[ix]
                    xx=x[ix].astype(np.float64)
                    if base is None:
                        base=xx
                    data['relative'][pos]=np.linalg.norm(xx-base)/np.linalg.norm(base)
                    centered={}
                    for k,width in (('H',1280),('D',32)):
                        z=values[k][ix]
                        assert z.shape==(40,width) and np.isfinite(z).all()
                        data[k][pos]=digest(z.tobytes())
                        z=z.astype(np.float64)
                        centered[k]=z-z.mean(axis=0)
                    data['tracks'][pos]=np.stack([centered[k[0]]@directions[k] for k in ('H','HR','D')]+[p[:,0]])
            assert time.monotonic()-start<3600
        if i in (5,11,17,23):
            print('draws',i+1,'inputs',(i+1)*24,'seconds',round(time.monotonic()-start,2),flush=True)
    assert np.isfinite(data['tracks']).all() and len(draws)==24
    assert all(len(np.unique(data[k]))==576 for k in ('input','raw32'))
    assert np.all(data['relative'][:,:,1:]>0)
    with DATA.open('xb') as f:
        np.savez_compressed(f,**data)
    stamp=dict(manifest=sha(DATA),source=SOURCE,fit=sha(FIT),axes=sha(AXES),code=code,
               engine=DIGESTS['s4_engine.py'],energy=energy,draws=sorted(draws),
               seconds=time.monotonic()-start,bytes=DATA.stat().st_size)
    require(stamp['seconds']<3600 and stamp['bytes']<500*2**20,'budget')
    with STAMP.open('x') as f:
        json.dump(stamp,f,indent=2)
    print('S27 sealed',sha(DATA))


if __name__=='__main__':
    with threadpool_limits(limits=1,user_api='blas'):
        main()
