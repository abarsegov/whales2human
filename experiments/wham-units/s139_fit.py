"""Train on regenerated early A labels only. Lock predictions for all paired test views."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s136_fit import sha,read,save,table,array,dump,inputs

CODE=['s139-plan.md']+['s139_'+m+'.py' for m in ('fit','score','verify','examples')]
METHODS='HDUTRPZK'
BANKS=['s131-events.npz','s135-events.npz']
WIDTH={'H':1280,'HS':1280,'D':32,'DS':32,'U':4,'wh':1}


def source():
    name='s136_fit.py'
    assert sha(name)=='fb667a76162e5479a6b0341de2ff996dab808b261117b57996a57aa74947941a'
    files,ids,noise=inputs()
    files[name]=sha(name)
    for n in (131,135):
        seal=f's{n}-seal.json'
        truth=f's{n}-truth.json'
        assert sha(seal)==read(f's{n}-lock.json')['seal']
        assert sha(truth)==read(seal)['truth']
        files.update({seal:sha(seal),truth:sha(truth)})
    assert all(x['allowed']==(0 if x['panel']=='N' else 48) for x in noise)
    return files,ids,noise


def labels(count):
    y=np.empty((count,2,2,30))
    for d,r in np.ndindex(count,2):
        g=np.random.default_rng([261231131,d,100*r+1])
        c=g.permutation(np.repeat(np.arange(10),3))
        j=c%5
        e=np.array([0,.125,.25,1.,3.,5.])
        m=e[j]+g.random(30)*(e[j+1]-e[j])
        y[d,0,r]=np.where(c<5,-m,m)
        y[d,1,r]=5*np.random.default_rng([261231131,d,100*r+7]).uniform(-1.,1.,30)
    return y


def cycle():
    order=np.random.default_rng([261231139,1]).permutation(12)
    other=np.empty(12,dtype=int)
    other[order]=np.roll(order,-1)
    assert sorted(other)==list(range(12)) and all(other!=np.arange(12))
    return other


def constant(y):
    v=np.sort(y.ravel())
    first=last=0
    b=0
    for a in range(len(v)):
        while b+1<len(v) and v[b+1]-v[a]<.5:
            b+=1
        if b-a>last-first:
            first,last=a,b
    return (v[first]+v[last])/2


def block(ids,name):
    parts=[]
    for f,ix in zip(BANKS,(ids[0],ids[1][12:])):
        with np.load(P/f,allow_pickle=False) as z:
            parts.extend(z[f'{s}_{name}'].reshape(30,WIDTH[name]) for s in ix.flat)
    x=np.vstack(parts).astype(float)
    assert x.shape==(8640,WIDTH[name]) and np.isfinite(x).all()
    return x


def standard(x,n):
    x=x-x[:n].mean(0)
    scale=np.sqrt(np.sum(x[:n]**2)/n)
    assert scale>0
    return x/scale


def regression(x,y):
    n=len(y)
    # RBF distances in the common standardized coordinate system.
    powers=np.einsum('ij,ij->i',x,x)
    g=x@x[:n].T
    g-=powers[:n][None,:]*.5
    g-=powers[:,None]*.5
    np.exp(np.minimum(g,0.,out=g),out=g)
    diag=np.diag_indices(n)
    g[diag]=1.01
    baseline=y.mean(axis=0)
    coef=cho_solve(cho_factor(g[:n],lower=True),y-baseline)
    return g[n:]@coef+baseline


def fit(ids):
    target=labels(12)
    repeat=lambda x:np.repeat(x[:,:,:,None,:],2,axis=3).reshape(-1)
    y=repeat(target)
    permuted=repeat(target[cycle()])
    n=len(y)
    assert n==2880
    out={'Z':np.zeros(5760),'K':np.full(5760,constant(target))}
    for key,names in [('H',['H','HS']),('D',['D','DS']),('U',['U']),('T',['wh'])]:
        parts=[]
        for name in names:
            raw=block(ids,name)
            if name=='U':
                out['P']=(raw[n:]@np.array([-1.,1.,1.,-1.]))/64
            parts.append(standard(raw,n))
            del raw
        x=np.concatenate(parts,axis=1)/np.sqrt(len(parts))
        del parts
        if key=='H':
            out['H'],out['R']=regression(x,np.column_stack([y,permuted])).T
        else:
            out[key]=regression(x,y)
        del x
    v=np.stack([out[m] for m in METHODS])
    assert v.shape==(8,5760) and np.isfinite(v).all()
    # source, held draw, panel, slot, placement, event -> draw,panel,slot,event,view
    return v.reshape(8,2,12,2,2,2,30).transpose(0,2,3,4,6,1,5).reshape(8,12,2,2,30,4)


def main():
    start=time.process_time()
    assert not any((P/n).exists() for n in ('s139-lock.json','s139-predictions.npy','s139-support.csv'))
    base,ids,noise=source()
    pred=fit(ids)
    save('s139-predictions.npy',array(pred))
    save('s139-support.csv',table(noise))
    record=dict(code={n:sha(n) for n in CODE},inputs=base,methods=METHODS,
                views=['A0','A30','F0','F30'],shape=list(pred.shape),
                predictions=sha('s139-predictions.npy'),support=sha('s139-support.csv'))
    save('s139-lock.json',dump(record))
    print('PASS S139 sealed predictions',sha('s139-lock.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
