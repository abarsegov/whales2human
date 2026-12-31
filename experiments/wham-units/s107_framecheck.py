"""S107 independent parent-archive audit. Requires the 48 sealed S99/S102 chunks."""
from pathlib import Path
from fractions import Fraction
import sys,math,time,json,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent


def sha(n):
    g=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        for v in iter(lambda:f.read(2**20),b''):
            g.update(v)
    return g.hexdigest()


def grid(k):
    steps=math.floor(Fraction(k*441,768)+Fraction(1,2))
    lo=min(96,14+steps)
    origin=Fraction(3,2)-Fraction(k,100)
    times=[(origin+Fraction(384+768*i,44100))*1411200000 for i in range(lo,lo+459)]
    assert all(t.denominator==1 for t in times)
    return np.array(times,dtype='i8')


def check(raw,z,sums,b,ids,ks):
    worst=0.
    rows=0
    for j,k in enumerate(ks):
        t=grid(k)
        for i in ids[:,j,:].flatten():
            p=str(i)+'_'
            wh=raw[p+'wh']
            assert np.array_equal(z[p+'wh'],wh) and np.array_equal(z[p+'ac'],raw[p+'ac'])
            h=raw[p+'h']
            d=raw[p+'d']
            assert h.shape==(459,1280) and d.shape==(459,32)
            assert np.max(np.abs(h.astype(float)@raw['projection']-raw[p+'track']))<1.e-8
            F=np.concatenate([h,d],axis=1)
            D=np.hstack([z[p+a] for a in 'HD'])
            S=np.hstack([sums[f'{b}_{i}_{a}'] for a in 'HD'])
            assert D.shape==S.shape==(len(wh),1312)
            for a,peak in enumerate(wh):
                use=np.flatnonzero(abs(t-peak)<=63504000)
                tau=(t[use]-peak)/1411200
                pair=[]
                for mu in (-12,12):
                    weights=[math.exp(-((v-mu)**2)/200) for v in tau]
                    pair.append(np.average(F[use].astype(float),axis=0,weights=weights))
                l,r=pair
                for delta in (D[a]-r+l,S[a]-r-l):
                    err=float(np.max(abs(delta)))
                    assert err<1.e-7
                    worst=max(worst,err)
                rows+=1
    return rows,worst


def main():
    begin=time.process_time()
    seal=json.loads((ROOT/'s107-cache.json').read_bytes())
    assert seal['cache']==sha('s107-cache.npz')
    count=0
    worst=0.
    with np.load(ROOT/'s107-cache.npz',allow_pickle=False) as sums:
        for b,ks in [(99,[0,3]),(102,[0,64,128,192])]:
            prefix=f's{b}-'
            for n in ('seal.json','events.npz'):
                assert sha(prefix+n)==seal['files'][prefix+n]
            old=json.loads((ROOT/(prefix+'seal.json')).read_bytes())
            seed=26123199 if b==99 else 261231102
            rng=np.random.Generator(np.random.PCG64([seed,24,91]))
            ids=rng.permutation(len(ks)*240).reshape((24,5,len(ks),2))
            with np.load(ROOT/(prefix+'events.npz'),allow_pickle=False) as z:
                for i,entries in enumerate(ids):
                    name=prefix+f'chunk-{i:02d}.npz'
                    assert sha(name)==old['files'][name]
                    with np.load(ROOT/name,allow_pickle=False) as raw:
                        n,err=check(raw,z,sums,b,entries,ks)
                        count+=n
                        worst=max(worst,err)
    record=dict(rows=count,worst=worst,code=sha('s107_framecheck.py'),cache=seal['cache'])
    path=ROOT/'s107-framecheck.json'
    if path.exists():
        assert json.loads(path.read_bytes())==record
    else:
        with path.open('x',encoding='utf8',newline='\n') as f:
            json.dump(record,f,indent=1)
            f.write('\n')
    cpu=time.process_time()-begin
    assert cpu<1800
    print('PASS S107 independent frame audit',count,'maximum',worst,'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
