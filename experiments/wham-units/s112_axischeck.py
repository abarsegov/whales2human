"""S112 independent feature audit using original archives, residual scatter and whitening."""
import csv,hashlib,json,sys,math,time
from pathlib import Path
import numpy as np
from scipy.linalg import cholesky,solve_triangular,eigh
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent


def sha(n):
    h=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        for v in iter(lambda:f.read(4194304),b''):
            h.update(v)
    return h.hexdigest()


def read(n):
    return json.loads((ROOT/n).read_bytes())


def locate(z,p,b):
    seed,k={102:(261231102,4),99:(26123199,2)}[b]
    permutation=np.random.Generator(np.random.PCG64([seed,24,91])).permutation(240*k)
    counts=p[f'counts{b}']
    times=p[f'times{b}']
    active=p[f'keep{b}']
    data=[]
    for m in range(48):
        d,r=divmod(m,2)
        accepted=[]
        for c in range(5):
            ids=[int(permutation[(5*d+c)*2*k+2*j+r]) for j in range(k)]
            vectors=[]
            for u in ids:
                for j,t in enumerate(['wh','ac']):
                    v=z[f'{u}_{t}']
                    assert len(v)==counts[u,j] and np.array_equal(v,times[u,j,:len(v)])
                    assert (times[u,j,len(v):]==-1).all() and (np.diff(v)>0).all()
                    vectors.append(v)
            n=len(vectors[0])
            eligible=(n>=10 and all(len(a)==n for a in vectors)
                      and all(max(a)-min(a)<=98784000 for a in zip(*vectors)))
            assert all(active[u]==eligible for u in ids)
            if eligible:
                accepted.append(ids)
        assert len(accepted)==4
        data.append(accepted)
    return np.asarray(data)


def get(z,c,b,which,arm):
    dim=dict(H=1280,D=32,U=4,T=1)[arm]
    blocks=1+(arm in 'HD')
    out=np.empty((len(which),30,dim*blocks))
    for j,i in enumerate(which):
        out[j,:,:dim]=z[f'{i}_{arm}']
        if blocks==2:
            out[j,:,dim:]=c[f'{b}_{i}_{arm}']
    out-=np.sum(out,axis=1,keepdims=True)/30
    return out


def fit(x):
    # Placements as the first axis. Remove centered scatter across views.
    d=x.shape[-1]
    stack=x.reshape(4,-1,d)
    n=stack.shape[1]
    assert n==5760
    C=sum(a.T@a for a in stack)/(4*n)
    block=stack.sum(axis=0)*.25
    S=np.zeros_like(C)
    for z in stack:
        diff=z-block
        S+=diff.T@diff/(3*n)
    A=C-S
    ridge=float(C.diagonal().mean())
    L=cholesky(C+ridge*np.eye(d),lower=True)
    temp=solve_triangular(L,A,lower=True)
    white=solve_triangular(L,temp.T,lower=True)
    vals,basis=eigh((white+white.T)*.5,driver='evr')
    assert vals[-1]>0 and vals[-1]-vals[-2]>np.max(abs(vals))*1.e-9
    v=solve_triangular(L.T,basis[:,-1],lower=False)
    v=v/math.sqrt(v@v)
    if v[abs(v).argmax()]<0:
        v=-v
    projected=stack@v
    den=float((projected**2).sum())
    cross=sum(projected[i]@projected[j] for i in range(4) for j in range(4) if i!=j)
    return v,dict(leading=vals[-1],ridge=ridge,gap=vals[-1]-vals[-2],unpenalized=cross/(3*den))


def direction(a):
    return np.where(a>1.e-9,1,np.where(a< -1.e-9,-1,0))


def audit(p,train,test,c,record):
    tr=locate(train,p,102)
    te=locate(test,p,99)
    check=[]
    for source,dim in [('H',1280),('D',32),('U',4),('T',1)]:
        y=get(test,c,99,te.ravel(),source)
        if source!='T':
            x=get(train,c,102,tr.ravel(),source)
            scale=[]
            for q in range(0,x.shape[-1],dim):
                block=x[:,:,q:q+dim]
                a=math.sqrt(np.square(block).sum()/23040)
                block/=a
                y[:,:,q:q+dim]/=a
                scale.append(a)
            x=x.reshape(48,4,4,30,-1).transpose(2,0,1,3,4).copy()
        for tag in (['B','H'] if source=='H' else [source]):
            err=0.
            if tag=='T':
                v=np.array([1.])
            else:
                if tag!='B':
                    # Mean of all ordered differences from the current version.
                    for j in range(4):
                        m=x[j]
                        m[:]=(3*m-np.roll(m,1,axis=1)-np.roll(m,2,axis=1)-np.roll(m,3,axis=1))*.25
                v,report=fit(x)
                rec=record[tag]
                err=max(abs(v-p['axis'+tag]).max(),abs(np.array(scale)-rec['scales']).max(),
                        max(abs(value-rec[k]) for k,value in report.items()))
            estimates=(y.reshape(-1,y.shape[-1])@v).reshape(-1,30)
            estimates*=np.sqrt(30)/np.linalg.norm(estimates,axis=1,keepdims=True)
            original=p[tag][te.ravel()]
            err=max(err,abs(original-estimates).max())
            assert err<1.e-7 and np.isfinite(estimates).all()
            for mode in ('single','paired'):
                def compare(a):
                    if mode=='paired':
                        a=a.reshape(48,4,2,30).transpose(0,2,3,1)
                    return direction(a[...,None,:]-a[...,:,None])
                assert np.array_equal(compare(estimates),compare(original))
            check.append(dict(arm=tag,max_error=float(err)))
        if source!='T':
            del x
        del y
    return check


def main():
    begin=time.process_time()
    lock=read('s112-lock.json')
    assert lock['projections']==sha('s112-blind.npz')
    for n,v in {**lock['files'],**lock['bulk']}.items():
        assert sha(n)==v
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as tr, np.load(
            ROOT/'s99-events.npz',allow_pickle=False) as te, np.load(
            ROOT/'s107-cache.npz',allow_pickle=False) as cache, np.load(
            ROOT/'s112-blind.npz',allow_pickle=False) as p:
        checks=audit(p,tr,te,cache,lock['fit'])
    detail=dict(checked=checks,code=sha('s112_axischeck.py'),lock=sha('s112-lock.json'))
    output=ROOT/'s112-axischeck.json'
    if not output.exists():
        with output.open('x',encoding='utf8',newline='\n') as f:
            json.dump(detail,f,allow_nan=False,indent=1)
            f.write('\n')
    cpu=time.process_time()-begin
    assert cpu<1800
    print('PASS S112 independent source, whitening, all transfer orders',max(z['max_error'] for z in checks),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main()
