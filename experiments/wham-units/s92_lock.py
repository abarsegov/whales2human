"""S92 construct only label-free comparisons from the locked S91 matrices."""
import sys, json, time
from hashlib import sha256
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
SEAL=ROOT/'s92-lock.json'
ARR=ROOT/'s92-arrays.npz'
SCALE=10**8
ARMS='HDJKULWA'
CLOCKS=('Own','Common')
CASES=('Free','Held','Burst')
MODES=('Same','Shift')
PRIOR={'s91-ledger.json':'6e21ebdda7e7cf87bc3e0e5203e1b61be78af49f159856e3f7bebd445b57a6e8',
       's91-lock.json':'7dc8da6eaa39644c04cd9ad39425f50aa0525fa55e17472d2ec0cc9022083ef3'}


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def source():
    assert all(sha(ROOT/n)==v for n,v in PRIOR.items())
    old=json.loads((ROOT/'s91-lock.json').read_text())
    for n,suffix in [('preflight','json'),('seal','json'),('scores','npz')]:
        assert sha(ROOT/f's91-{n}.{suffix}')==old[n]
    with np.load(ROOT/'s91-scores.npz',allow_pickle=False) as f:
        val,q,counts=(f[k] for k in ('val','q','counts'))
    assert val.shape==q.shape==(24,8,2,3,2,2,30,2,2)
    assert counts.shape==(24,2,4,2,4) and np.all(counts[:,:,:3]==30)
    assert val.min()>=0 and val.max()<=1 and np.array_equal(q,np.rint(val*SCALE))
    assert np.all(q[:,6:,1]==0)
    return q,val,counts


def ratio(a,b):
    # Exact difference/sum of stored binary64 values in 10^-8 units.
    x,p=float(a).as_integer_ratio()
    y,q=float(b).as_integer_ratio()
    u,v=x*q,y*p
    if u+v==0:
        return 0
    k,rem=divmod((v-u)*SCALE,u+v)
    return k+int(2*rem>u+v or (2*rem==u+v and k%2==1))


def entries():
    for d in range(24):
        for arm in ARMS:
            for clock in CLOCKS[:1 if arm in 'WA' else 2]:
                for case in CASES:
                    for mode in MODES:
                        yield d,arm,clock,case,mode


def matrices(source,key):
    d,arm,clock,case,mode=key
    z=source[d,ARMS.index(arm),CLOCKS.index(clock),CASES.index(case)]
    return z[[0,1],[0,1] if mode=='Same' else [1,0]]


def effects(mat):
    a,b,c,d=mat.reshape(2,30,4).transpose(2,0,1)
    return np.stack([b+c-a-d,c+d-a-b,b+d-a-c])


def preferences(mat):
    # A0, A1 receive the two columns. B0, B1 receive the two rows.
    x=np.concatenate((mat,mat.transpose(0,1,3,2)),axis=2)
    direction=x.transpose(0,2,1,3).reshape(-1,2)
    return np.fromiter((ratio(a,b) for a,b in direction),np.int64).reshape(2,4,30)


def compute():
    q,val,_=source()
    raw=[]
    norm=[]
    for key in entries():
        raw.append(effects(matrices(q,key)))
        norm.append(preferences(matrices(val,key)))
    assert len(raw)==2016
    return dict(effects=np.stack(raw),ratio=np.stack(norm))


def binding():
    files=['s92-plan.md']+['s92_'+n+'.py' for n in ('lock','score','verify','examples')]
    return dict(sources=PRIOR,code={n:sha(ROOT/n) for n in files},arrays=sha(ARR))


def main(check):
    start=time.process_time()
    if not check:
        assert not SEAL.exists() and not ARR.exists()
    values=compute()
    if check:
        with np.load(ARR,allow_pickle=False) as z:
            assert set(z.files)==set(values) and all(np.array_equal(z[k],v) for k,v in values.items())
    else:
        with ARR.open('xb') as f:
            np.savez_compressed(f,**values)
        with SEAL.open('x',encoding='utf8',newline='') as f:
            json.dump(binding(),f,indent=2)
    assert json.loads(SEAL.read_text())==binding()
    print('PASS S92 label-free arrays',sha(SEAL),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    main(bool(sys.argv[1:]))
