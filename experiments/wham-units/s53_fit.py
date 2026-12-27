"""S53. Fixed within-view projections and transfer between receivers."""
from pathlib import Path
import hashlib,json,math,sys,time
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
STAMP=ROOT/'s53-seal.json'
FITS=ROOT/'s53-fits.npz'
PINS={'s52-tracks.npz':'dcdf69cc3da075a04aebb14703135837e11b03d95a7c427e09a5eb4bbf149d9f',
      's52-seal.json':'5a623ea06c5d13cfb93ca54b2940693f05f43acaa4ea22a138e4aff1f592633c',
      's52-ledger.json':'69aae4a4748598462c9e7520ae0a07bc41aa0ec4ca6ae2c2646c69e06849d0ff'}
POLICIES=('Matched','Raw')
EFFECTS=('EarlyGap','LateGap','CoreOut','CoreWithIn','WideOut','WideWithIn',
         'Gain','Delay','Drift','Smooth','Noise')
MODELS=('Original','Gain','FIR','Drift')
REGIONS=('Full','Tail')
SCRIPTS=('fit','score','geometry','metrics','audit')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    return {k:hashlib.sha256((ROOT/('s53_'+k+'.py')).read_text('utf8').encode()).hexdigest()
            for k in SCRIPTS}


def previous():
    assert all(sha(ROOT/n)==h for n,h in PINS.items())
    old=json.loads((ROOT/'s52-ledger.json').read_text())
    assert old['seal']==PINS['s52-seal.json']
    assert sha(ROOT/'s52-measures.csv')==old['files']['s52-measures.csv']
    assert json.loads((ROOT/'s52-seal.json').read_text())['tracks']==PINS['s52-tracks.npz']


def control(d,k):
    gen=np.random.Generator(np.random.PCG64([26122753,d,k]))
    v=np.convolve(gen.standard_normal(443),[math.comb(8,i)/256 for i in range(9)],'valid')
    return v*(.06/np.sqrt(np.mean(v**2)))


GRID=np.linspace(0.,8.,435)
BASIS=np.maximum(0.,1.-abs(GRID[:,None]-np.arange(9)))
assert np.allclose(BASIS.sum(1),1.,atol=1e-14,rtol=0)


def panel():
    # Nothing about the relative time of the edits enters this computation.
    with np.load(ROOT/'s52-tracks.npz',allow_pickle=False) as f:
        t=f['tracks'][...,0,:]
        p=f['patch']
    scale=t.std((2,4))[:,:,:,None]
    assert scale.min()>1e-12
    local,early,late,solo=np.moveaxis((t[:,:,1::2]-t[:,:,::2])/scale[:,:,None],2,0)
    q=(p[:,:,:,:,1]-p[:,:,:,:,0])/scale[:,:,None,None]
    base=np.stack([solo,solo,solo,q[:,:,0,0],solo,q[:,:,1,0]]+[solo]*5,2)
    changed=np.stack([early,late,q[:,:,0,1],local,q[:,:,1,1],local],2)
    raw=np.full((24,2,11,2,435),np.nan)
    raw[:,:,:6]=(changed-base[:,:,:6])[...,12:447]*.5
    core=solo[...,12:447]
    raw[:,:,6]=.06*core
    raw[:,:,7]=.5*(solo[...,11:446]-core)
    raw[:,:,8]=.06*core*(1+.5*(BASIS@((-1.)**np.arange(9))))
    for d in range(24):
        raw[d,:,9]=control(d,0)
        raw[d,:,10]=np.stack([control(d,1),control(d,2)])
    assert np.isfinite(raw).all() and base.shape==(24,2,11,2,459)
    return base,raw


def design(x):
    assert x.shape==(2,459)
    block=np.lib.stride_tricks.sliding_window_view(x,3,axis=-1)[:,11:446]
    return (block[:,:,1:2],block,(block[...,None]*BASIS[None,:,None,:]).reshape(2,435,27))


def project(x,y):
    for mat in design(x):
        u,s,vh=np.linalg.svd(mat,full_matrices=False)
        r=float(np.min(s[:,-1]/s[:,0]))
        assert r>1e-10,r
        coef=vh.transpose(0,2,1)@((u.transpose(0,2,1)@y[...,None])/s[...,None])
        own=y-(mat@coef)[:,:,0]
        held=y-(mat@coef[::-1])[:,:,0]
        assert np.max(abs(mat.transpose(0,2,1)@own[...,None]))<1e-7
        yield own,held,r


def solve(base,raw):
    res=np.empty((24,2,11,3,2,435))
    cross=np.empty_like(res)
    ratios=np.empty((24,2,11,3))
    for idx in np.ndindex(24,2,11):
        energy=np.sum(raw[idx]**2,axis=1)
        for m,(o,h,r) in enumerate(project(base[idx],raw[idx])):
            res[idx][m]=o
            cross[idx][m]=h
            ratios[idx][m]=r
            new=np.sum(o**2,axis=1)
            assert (new<=energy+1e-10).all()
            energy=new
    assert np.isfinite(res).all() and np.isfinite(cross).all()
    errors={}
    for k in range(3):
        err=max(abs(y[:,:,6+k,k]).max() for y in (res,cross))
        assert err<1e-9
        errors[MODELS[k+1]]=float(err)
    return dict(base=base,raw=raw,residual=res,cross=cross),float(ratios.min()),errors


def toy():
    rng=np.random.default_rng(53)
    x=rng.standard_normal((2,459))
    for m,mat in enumerate(design(x)):
        beta=rng.normal(size=mat.shape[-1])
        y=mat@beta
        o,h,_=list(project(x,y))[m]
        assert max(abs(o).max(),abs(h).max())<1e-10
    y=x[:,12:447]*np.array([[.2],[-.1]])
    o,h,_=next(project(x,y))
    assert abs(o).max()<1e-12 and abs(h-.3*x[:,12:447]*np.array([[1],[-1]])).max()<1e-12
    assert abs(control(0,0)@control(0,0)/435-.06**2)<1e-15
    print('PASS manufactured gain, delay, time variation and transfer direction')


def main():
    if sys.argv[1:]==['--toy']:
        toy()
        return
    assert sys.argv[1:] in ([],['--check'])
    check=bool(sys.argv[1:])
    if not check:
        assert not STAMP.exists() and not FITS.exists()
    start=time.process_time()
    previous()
    scripts=sources()
    fields,r,err=solve(*panel())
    assert sources()==scripts
    if check:
        seal=json.loads(STAMP.read_text())
        assert seal['fits']==sha(FITS) and seal['scripts']==scripts
        with np.load(FITS,allow_pickle=False) as f:
            assert set(fields)==set(f.files)
            delta=max(float(abs(a-f[k]).max()) for k,a in fields.items())
            assert delta<1e-9
        print('PASS replay, max deviation',delta,'CPU',time.process_time()-start)
        return
    with FITS.open('xb') as f:
        np.savez_compressed(f,**fields)
    stamp=dict(source=PINS,scripts=scripts,fits=sha(FITS),minimum_ratio=r,
               maxima=err,cpu=time.process_time()-start)
    with STAMP.open('x') as f:
        json.dump(stamp,f,indent=2,allow_nan=False)
    print('Sealed S53 fits',sha(STAMP),'CPU',stamp['cpu'])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
