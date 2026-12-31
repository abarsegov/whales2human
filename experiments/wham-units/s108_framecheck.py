"""S108 independent parent-archive audit. Requires the 48 sealed S99/S102 chunks."""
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


def direct(t,peaks,h,d,interval,centroids,five):
    # Ragged supports, direct Gram products and block diagonal projectors.
    selections=[]
    offsets=[]
    counts=[]
    for x in peaks:
        valid=[i for i in np.flatnonzero(abs(t-x)<=63504000)]
        counts.append(len(valid))
        if five:
            valid=sorted(sorted(valid,key=lambda i:(abs(int(t[i]-x)),i))[:5])
        selections.extend(valid)
        offsets.append(t[valid]-x)
    p=len(selections)
    starts=np.cumsum([0]+list(map(len,offsets)))
    proj=np.zeros((p,p))
    for row,delta in enumerate(offsets):
        win=np.column_stack([np.exp(-.5*np.square((delta/1411200-m)/10)) for m in (-12,12)])
        win/=win.sum(0)
        z=slice(starts[row],starts[row+1])
        proj[z,z]=win@np.linalg.inv(win.T@win)@win.T
    q=np.eye(p)-proj
    ticks=np.concatenate(offsets)
    phase=(np.subtract.outer(ticks,ticks)/24576000)*math.pi
    sine=np.divide(np.sin(phase),phase,where=phase!=0,out=np.ones_like(phase))
    def integrate(k):
        x=np.add.reduceat(sine*k,starts[:-1],axis=1)
        return np.add.reduceat(x,starts[:-1],axis=0)
    result=[]
    for raw in (h,d):
        z=raw[selections].astype(float)
        a=z@z.T
        result.extend([integrate(a),integrate(proj@a@proj.T),integrate(q@a@q.T)])
    r=q.sum(axis=1)
    result.extend([integrate(np.outer(r,r)),np.outer(interval.ravel(),interval.ravel()),
                   np.einsum('ia,ja->ij',centroids,centroids)])
    return np.array(result),counts


def check(raw,z,bank,entries,ks):
    worst=0.
    rows=0
    gram,valid,sizes=bank
    for j,k in enumerate(ks):
        t=grid(k)
        for i in entries[:,j,:].flatten():
            tag=str(i)+'_'
            wh=raw[tag+'wh']
            assert np.array_equal(wh,z[tag+'wh']) and np.array_equal(raw[tag+'ac'],z[tag+'ac'])
            if not valid[i]:
                assert not gram[i].any() and not sizes[i].any()
                continue
            assert len(wh)==30
            h=raw[tag+'h']
            d=raw[tag+'d']
            assert h.shape==(459,1280) and d.shape==(459,32)
            assert np.max(np.abs(h.astype(float)@raw['projection']-raw[tag+'track']))<1.e-8
            for c in range(2):
                actual,counts=direct(t,wh,h,d,z[tag+'T'],z[tag+'U'],c==1)
                assert np.array_equal(sizes[i],counts)
                scale=np.maximum(1.,np.max(abs(actual),axis=(1,2)))
                err=float(np.max(np.max(abs(actual-gram[i,c]),axis=(1,2))/scale))
                assert err<=1.e-7
                worst=max(worst,err)
                rows+=len(actual)
    return rows,worst


def main():
    begin=time.process_time()
    seal=json.loads((ROOT/'s108-lock.json').read_bytes())
    assert seal['grams']==sha('s108-blind.npz')
    count=0
    worst=0.
    with np.load(ROOT/'s108-blind.npz',allow_pickle=False) as sums:
        for b,ks in [(99,[0,3]),(102,[0,64,128,192])]:
            prefix=f's{b}-'
            for n in ('seal.json','events.npz'):
                assert sha(prefix+n)==seal['files'][prefix+n]
            old=json.loads((ROOT/(prefix+'seal.json')).read_bytes())
            seed=26123199 if b==99 else 261231102
            rng=np.random.Generator(np.random.PCG64([seed,24,91]))
            ids=rng.permutation(len(ks)*240).reshape((24,5,len(ks),2))
            bank=tuple(sums[key+str(b)] for key in ('gram','valid','size'))
            with np.load(ROOT/(prefix+'events.npz'),allow_pickle=False) as z:
                for i,entries in enumerate(ids):
                    name=prefix+f'chunk-{i:02d}.npz'
                    assert sha(name)==old['files'][name]
                    with np.load(ROOT/name,allow_pickle=False) as raw:
                        n,err=check(raw,z,bank,entries,ks)
                        count+=n
                        worst=max(worst,err)
    record=dict(rows=count,worst=worst,code=sha('s108_framecheck.py'),grams=seal['grams'])
    path=ROOT/'s108-framecheck.json'
    if path.exists():
        assert json.loads(path.read_bytes())==record
    else:
        with path.open('x',encoding='utf8',newline='\n') as f:
            json.dump(record,f,indent=1)
            f.write('\n')
    cpu=time.process_time()-begin
    assert cpu<2400
    print('PASS S108 independent frame audit',count,'maximum',worst,'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
