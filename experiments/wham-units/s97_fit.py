"""Freeze S96 acoustic intervals and teacher-guided centroid directions before S97 generation."""
from pathlib import Path
import sys
import csv
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s97_common import ARMS,DIM,CODE,encode,put,load,ident,h,matched,apply,index

ANCHOR='64017948be56da538bc4662ab3fe390d9d0ffaf13aff4dda62c934cb12f1cd06'


def pooling(x):
    # x shape: placement, chronological event, feature
    mu=x.mean(1)
    centered=x-mu[:,None,:]
    f=np.linalg.norm(centered,axis=(1,2))
    assert np.min(f)>0
    z=(centered/f[:,None,None]).mean(0)
    mid=z.mean(0)
    size=np.linalg.norm(z-mid)
    assert size>0
    fac=1/(size*len(x)*f)
    bias=-(fac@mu)-mid/size
    return (z-mid)/size,fac,bias


def affine(x,p,w,cut,scale,radius):
    z,fac,bias=p
    q=np.r_[(bias@w-cut)/scale,radius,(fac[:,None]*w).ravel()/scale]
    assert np.max(abs(apply(q,x)-(z@w-cut)/scale))<1e-9
    return q


def gap(x):
    p=pooling(x)
    z=p[0]
    s,u=np.linalg.eigh(z@z.T)
    assert s[-1]-s[-2]>s[-1]*1.e-10
    v=z.T@u[:,-1]/np.sqrt(s[-1])
    pattern=np.array([-1.,1.,1.,-1.]) if len(v)==4 else np.ones(1)
    assert v@pattern!=0.
    v*=np.sign(v@pattern)
    y=np.sort(z@v)
    span=np.ptp(y)
    k=np.arange(1,len(y))
    good=k[(np.diff(y)>=.4*span)&(5*np.minimum(k,len(y)-k)>=len(y))]
    assert len(good)==1
    j=good[0]
    cut=(y[j-1]+y[j])/2
    return affine(x,p,v,cut,span,(y[j]-y[j-1])/(2*span))


def axis(x,side):
    p=pooling(x)
    u,v=p[0][~side].mean(0),p[0][side].mean(0)
    w=v-u
    assert w@w>0.
    return affine(x,p,w,(v+u)@w/2,(w@w)/2,0.)


def main():
    from s96_gap import decision
    assert h('s96_gap.py')=='375a43d978b385f8626c30196eacca82ca8abbac08ee462d3857ad64cdcc6e97'
    assert h('s96-ledger.json')==ANCHOR
    old=load('s96-ledger.json')
    lock=load('s96-lock.json')
    assert old['lock']==h('s96-lock.json') and old['truth']==h('s96-truth.json')
    assert lock['events']==h('s96-events.npz') and lock['decisions']==h('s96-blind.json')
    assert ident(old['files'])==old['files']
    assert not any((ROOT/n).exists() for n in ('s97-fit.json','s97-maps.npz','s97-native-start.json'))
    code=ident(CODE)
    oldidx=index(26123196)
    truth=load('s96-truth.json')
    assert np.array_equal(oldidx,truth['index'])
    saved=load('s96-blind.json')
    with (ROOT/'s96-latent.csv').open() as f:
        latent=list(csv.DictReader(f))
    out={k:np.zeros((24,2,2+DIM[k]*2)) for k in ARMS}
    out['U']=np.zeros((24,2,2,10))
    out['L']=np.zeros((24,2,2,3))
    active=np.zeros((24,2),bool)
    with np.load(ROOT/'s96-events.npz',allow_pickle=False) as z:
        for d,c in np.ndindex(24,2):
            bundle=[]
            clean=[]
            for r in range(2):
                ii=oldidx[d,c,:,r]
                assert matched(*(z[f'{i}_{det}'] for i in ii for det in ('wh','ac')))
                pack={a:np.stack([z[f'{i}_{a}'] for i in ii]) for a in 'HDJKTU'}
                bundle.append(pack)
                clean.append(np.array(truth['settings'][d][r]['delays'][c])[None,:,None])
            observed=decision(*[pooling(p['U'])[0] for p in bundle])
            assert observed==saved[(d*4+c)*18+12]
            latent_call=decision(*[pooling(x)[0] for x in clean])['call']
            assert int(latent[3*d+c]['call'])==latent_call==observed['call']
            if not observed['call']:
                continue
            active[d,c]=True
            for r,pack in enumerate(bundle):
                qu=gap(pack['U'])
                out['U'][d,c,r]=qu
                out['L'][d,c,r]=gap(clean[r])
                bits=apply(qu,pack['U'])>0
                oldbits=np.array(observed['labels'][r][30*r:30*r+30],bool)
                assert np.array_equal(bits,oldbits) or np.array_equal(bits,~oldbits)
                if c:
                    continue
                for a in ARMS:
                    pseudo=np.random.default_rng([26123197,d,7000+r]).permutation(bits) if a=='X' else bits
                    out[a][d,r]=axis(pack['H' if a=='X' else a],pseudo)
    assert active.sum(0).tolist()==[24,9]
    with (ROOT/'s97-maps.npz').open('xb') as f:
        np.savez_compressed(f,active=active,**out)
    assert code==ident(CODE)
    record=dict(source_ledger=ANCHOR,events=lock['events'],blind=lock['decisions'],
                truth=old['truth'],code=code,maps=h('s97-maps.npz'),selected=active.sum(0).tolist())
    put('s97-fit.json',encode(record))
    print('PASS S97 fit 33 candidates and 48 guided directions per arm',h('s97-fit.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
