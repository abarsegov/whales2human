"""S88. Blind factorial contrasts in the shared coordinate system of the frozen model."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from scipy.signal import firwin
from scipy.spatial.distance import pdist,squareform
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s88_source import sha,order,SHIFTS,grid,origin,DEN
from s88_preflight import manifest,PRE,digest
SEAL=ROOT/'s88-seal.json'
LOCK=ROOT/'s88-lock.json'
SCORES=ROOT/'s88-scores.npz'
ARMS='HDJKUL'
PAIRS={'Total':('Pp','Bb'),'FixedB':('Pb','Bb'),'FixedP':('Pp','Bp'),
       'TimeB':('Bp','Bb'),'TimeP':('Pp','Pb'),'Cross':('Pp','Oo'),
       'CrossFixed':('Po','Oo'),'NullTotal':('Ss','Bb'),'NullFixed':('Sb','Bb'),'NullTime':('Bs','Bb')}
SINGLE=('Pp','Bb','Ss')
BANDS=[firwin(257,q,fs=16000,pass_zero=False) for q in
       [(i-500,i+500) for i in (3000,4000,5000,6000)]+[(2500,4500),(4500,6500)]]
OFF=~np.eye(30,dtype=bool)
SCALE=10**8


def validate():
    mark=manifest()
    s=json.loads(SEAL.read_text())
    assert s['preflight']==sha(PRE) and 0<s['seconds']<2400
    files=s['files']
    assert set(files)=={f's88-chunk-{d:02d}.npz' for d in range(24)}
    assert all(sha(ROOT/n)==h for n,h in files.items())
    return mark


def weight(ticks,times):
    dt=(ticks[None,:]-times[:,None])/(16*DEN)
    def lobe(c):
        z=np.exp(-.5*((dt-c)/10)**2)*(abs(dt)<=45)
        assert np.all(z.sum(1)>0)
        return z/z.sum(1,keepdims=True)
    return lobe(12)-lobe(-12)


def ears(x,t,shift):
    at=t[:,None]//DEN-origin(shift)+np.arange(-640,641)
    assert np.min(at)>=128 and np.max(at)<len(x)-128
    centers=[]
    for b in BANDS:
        energy=np.square(np.convolve(x,b,mode='same')[at])
        assert np.all(energy.sum(1)>0)
        centers.append((energy@np.arange(-640,641))/energy.sum(1))
    f=np.column_stack(centers)
    return f[:,:4]-f[:,:4].mean(1,keepdims=True),f[:,5:6]-f[:,4:5]


def factorial(z):
    p,b,r,s=(z[k] for k in ('Pp','Pb','Bp','Bb'))
    f=((p-r)+(b-s))*.5
    t=((p-b)+(r-s))*.5
    interaction=(p-r)-(b-s)
    total=p-s
    assert np.max(abs(f+t-total))<1e-9
    def squared(y):
        return (y*y).sum(1)
    stats=np.column_stack([squared(f),squared(t),squared(interaction),2*(f*t).sum(1),squared(total)])
    np.testing.assert_allclose(stats[:,0]+stats[:,1]+stats[:,3],stats[:,4],rtol=1e-10,atol=1e-10)
    return stats


def all_scores(z):
    norms={k:np.linalg.norm(x,axis=1).max() for k,x in z.items()}
    ds={k:squareform(pdist(x)) for k,x in z.items()}
    pairs=[]
    for a,b in PAIRS.values():
        d=np.abs(ds[a]-ds[b])
        rel=np.median(d[OFF].reshape(30,29),axis=1)/(max(ds[a].max(),ds[b].max()) or 1.)
        direct=np.linalg.norm(z[a]-z[b],axis=1)/(max(norms[a],norms[b]) or 1.)
        pairs.append([rel,direct])
    solo=[-(ds[k]**2).sum(1)/(29*(ds[k].max()**2 or 1.)) for k in SINGLE]
    return np.vstack((np.asarray(pairs).reshape(20,30),np.asarray(solo))),factorial(z)


def read_bank(d,idx,mark):
    bank={}
    with np.load(ROOT/f's88-chunk-{d:02d}.npz',allow_pickle=False) as z:
        assert len(z.files)==1+16*3+12*3
        projection=z['projection']
        assert projection.shape==(1280,)
        for c,k,r in np.ndindex(4,2,2):
            i=idx[d,c,k,r]
            v={a:z[f'{i}_{a}'] for a in (('wh','ac','track','x','h','d') if c!=3 else ('wh','ac','track'))}
            for a in ('wh','ac'):
                assert v[a].dtype==np.int64 and np.all(np.diff(v[a])>0)
            if c!=3:
                assert v['h'].shape==(459,1280) and v['d'].shape==(459,32)
                assert v['h'].dtype==v['d'].dtype==np.float32
                assert np.max(abs(v['h'].astype(float)@projection-v['track']))<1e-8
                assert digest(v['x'])==mark['pairs'][i][0]
            bank[c,k,r]=v
    return bank


def view(bank,k,r,m):
    # O denotes Binary at the opposite placement. Use the waveform's own frame grid.
    names={'P':(0,k,r),'B':(1,k,r),'S':(2,k,r),'O':(1,1-k,r)}
    clock='wh' if m==0 else 'ac'
    groups=[{} for _ in range(2 if not m else 4)]
    for key in ('Pp','Pb','Bp','Bb','Oo','Po','Ss','Sb','Bs'):
        i=names[key[0]]
        v=bank[i]
        t=bank[names[key[1].upper()]][clock]
        shift=SHIFTS[i[1]]
        w=weight(grid(shift),t)
        groups[0][key]=w@v['h']
        groups[1][key]=w@v['d']
        if m:
            groups[2][key],groups[3][key]=ears(v['x'],t,shift)
    return groups


def extract():
    mark=validate()
    idx=order()
    val=np.zeros((24,6,4,23,30))
    powers=np.zeros((24,6,4,30,5))
    moves=np.zeros((24,2,4,30),np.int64)
    counts=np.zeros((24,2,4,4),int)
    for d in range(24):
        bank=read_bank(d,idx,mark)
        for m,clock in enumerate(('wh','ac')):
            for c,k,r in np.ndindex(4,2,2):
                counts[d,m,c,k*2+r]=len(bank[c,k,r][clock])
            if not np.all(counts[d,m,:3]==30):
                continue
            for k,r in np.ndindex(2,2):
                j=2*k+r
                moves[d,m,j]=np.abs(bank[0,k,r][clock]-bank[1,k,r][clock])
                for a,z in enumerate(view(bank,k,r,m),start=2*m):
                    val[d,a,j],powers[d,a,j]=all_scores(z)
    assert np.isfinite(val).all() and np.isfinite(powers).all()
    return dict(val=val,powers=powers,q=np.rint(val*SCALE).astype(np.int64),moves=moves,counts=counts)


def binding():
    return dict(seal=sha(SEAL),scores=sha(SCORES),preflight=sha(PRE))


def main(check):
    start=time.process_time()
    if not check:
        assert not LOCK.exists() and not SCORES.exists()
    out=extract()
    if check:
        with np.load(SCORES,allow_pickle=False) as z:
            assert set(z.files)==set(out) and all(np.array_equal(z[k],v) for k,v in out.items())
    else:
        with SCORES.open('xb') as f:
            np.savez_compressed(f,**out)
        with LOCK.open('x',encoding='utf8',newline='') as f:
            json.dump(binding(),f,indent=2)
    assert json.loads(LOCK.read_text())==binding()
    print('PASS blind factorial arrays',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
