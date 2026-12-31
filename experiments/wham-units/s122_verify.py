"""Audit S122 from source blocks by residual scatter, whitening and independent ranks."""
from pathlib import Path
from math import comb,log10
from decimal import Decimal,localcontext
from bisect import bisect_left,bisect_right
import sys,time
import numpy as np
from scipy.linalg import cholesky,solve_triangular,eigh
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
import s112_axischeck as base
import s121_verify as cal

NAMES=['H1','H2','E2','L2','B2','D2']
ERR=0.


def compare(a,b):
    global ERR
    d=abs(np.asarray(a)-np.asarray(b)).max()
    assert d<=1.e-7,d
    ERR=max(ERR,float(d))


def cos(x,y):
    return float(np.sum(x*y)/np.sqrt((x*x).sum()*(y*y).sum()))


def alternate(x,matched):
    d=x.shape[-1]
    x-=x.sum(3,keepdims=True)/30
    scale=[]
    for j in (0,d//2):
        v=x[...,j:j+d//2]
        s=np.sqrt(np.sum(v*v)/(v.size/(d//2)))
        scale.append(s)
        v/=s
    x=x.transpose(2,0,1,3,4)
    if matched:
        for m in x:
            m[:]=(3*m-np.roll(m,1,axis=1)-np.roll(m,2,axis=1)-np.roll(m,3,axis=1))*.25
    z=x.reshape(4,-1,d)
    n=z.shape[1]
    t=sum(u.T@u for u in z)/(4*n)
    avg=z.sum(0)*.25
    scatter=np.zeros((d,d))
    for u in z:
        r=u-avg
        scatter+=r.T@r/(3*n)
    a=t-scatter
    ridge=np.mean(t.diagonal())
    l=cholesky(t+ridge*np.eye(d),lower=True)
    temp=solve_triangular(l,a,lower=True)
    q=solve_triangular(l,temp.T,lower=True)
    vals,basis=eigh((q+q.T)/2,driver='evr',subset_by_index=[d-3,d-1])
    v=solve_triangular(l.T,basis[:,::-1][:,:2],lower=False).T
    for u in v:
        u*=np.sign(u[np.argmax(abs(u))])/np.linalg.norm(u)
    return v,scale,ridge,vals[::-1]


def inputs(p,raw,vec,records):
    for n,h in old.read('s112-lock.json')['bulk'].items():
        assert base.sha(n)==h
    with np.load(P/'s107-cache.npz',allow_pickle=False) as c:
        for tag,dim,models in [('H',1280,range(4)),('D',32,[4])]:
            data=np.empty((1152,30,2*dim))
            allids=[]
            for b,offset in [(102,0),(99,960)]:
                with np.load(P/f's{b}-events.npz',allow_pickle=False) as z:
                    ids=base.locate(z,p,b).ravel()
                    assert np.array_equal(np.sort(ids),np.flatnonzero(p[f'keep{b}']))
                    for j in ids:
                        v=data[len(allids)]
                        v[:,:dim]=z[f'{j}_{tag}']
                        v[:,dim:]=c[f'{b}_{j}_{tag}']
                        allids.append(offset+j)
            for i in models:
                start,end=(0,384) if i==1 else ((384,768) if i==2 else (0,768))
                block=data[start:end].reshape(-1,4,4,30,2*dim).copy()
                v,s,ridge,lam=alternate(block,i!=3)
                del block
                info=records[i]
                compare(lam,info['values'])
                compare(s,info['scales'])
                compare(ridge,info['ridge'])
                compare(min(lam[0]-lam[1],lam[1]-lam[2])/lam[0],info['gap'])
                co=v/np.repeat(s,dim)
                if i==0:
                    anchor=co[1].copy()
                if i in (1,2) and sum(anchor*co[1])<0:
                    co[1]*=-1
                    v[1]*=-1
                compare(v,vec[i,:,:2*dim])
                if i in [0,3,4]:
                    compare(v[0],p['axis'+{0:'H',3:'B',4:'D'}[i]])
                for pos,idx in ([(0,0),(1,1)] if i==0 else [(1,i+1)]):
                    out=np.einsum('ijk,k->ij',data[:,:,:dim],co[pos,:dim])
                    out+=np.einsum('ijk,k->ij',data[:,:,dim:],co[pos,dim:])
                    compare(out,raw[idx,allids])
            del data


def calibrate(p,raw,ranks,lock):
    training=p['keep102']
    active=p['keep99']
    split=np.random.Generator(np.random.PCG64((261231102,24,91))).permutation(960)
    assert raw.shape==(6,1440,30) and ranks.shape==(6,480,30)
    assert not raw[:,~np.r_[training,active]].any() and not ranks[:,~active].any()
    compare(raw[0],np.load(P/'s121-raw.npy',allow_pickle=False)[0])
    assert np.array_equal(ranks[0],np.load(P/'s121-ranks.npy',allow_pickle=False)[0,0])
    for i in range(6):
        ids=split[:480] if i==2 else (split[480:] if i==3 else split)
        ordered=sorted(raw[i,ids[training[ids]]].ravel().tolist())
        n=len(ordered)
        assert lock['training'][i]==n==(11520 if i in (2,3) else 23040)
        check=[bisect_left(ordered,x)+bisect_right(ordered,x)-n for x in raw[i,960:][active].ravel()]
        assert np.array_equal(check,ranks[i,active].ravel())


def audit_sign(row,name,candidates,y):
    target=y[0,:,3].ravel()
    vals=np.vstack([q[:,:,3].reshape(2,-1) for q in candidates])
    count=[0,0]
    for v,t in zip(vals.T,target):
        if np.all(v>0) or np.all(v<0):
            count[int(v[0]*t<0)]+=1
    f,r=count
    k=max(f,r)
    n=f+r
    num=sum(comb(n,j) for j in range(n+1) if abs(2*j-n)>=abs(f-r))
    with localcontext() as ctx:
        ctx.prec=35
        prob=Decimal(num)/Decimal(2**n)
        lg=float(prob.log10()) if hasattr(prob,'log10') else log10(num)-log10(2**n)
    ok=n>=864 and k>=.6*n and 40*num<=2**n
    orientation=1 if f>=r else -1
    old.verify(row,arm=name,total=1440,eligible=n,forward=f,reverse=r,orientation=orientation,
               coverage=n/1440,accuracy=k/n if n else 0.,p=format(prob,'.12e'),log10p=lg,passed=int(ok))
    return ok,orientation


def recompute(p,raw,vec,records,lock,ranks):
    src,idx=old.verify_paths(p)
    t=(src/5000).reshape(24,2,4,30).transpose(0,2,1,3)
    y=np.stack([t,t])
    m=2*abs(y)-1
    def decode(values,n):
        return values[idx].reshape(24,2,4,2,30).transpose(3,0,2,1,4)/(n+1.)
    bank={a:decode(v,n) for a,v,n in zip(NAMES,ranks,lock['training'])}
    early=bank['E2']
    late=bank['L2']
    oldcodes=np.load(P/'s121-ranks.npy',allow_pickle=False)
    bank.update(U=decode(oldcodes[3,0],23040),T=decode(oldcodes[4,0],23040),Y=y,M=m)
    bank['P']=np.sign(bank['H2'])*(.5-.5*bank['H1'])
    axes=[vec[i,1]/np.repeat(records[i]['scales'],1280) for i in range(3)]
    sim=[cos(axes[i],axes[j]) for i,j in [(0,1),(0,2),(1,2)]]
    compare(sim,[lock['cosines'][n] for n in ('early','late','halves')])
    cor=[cos(a-a.mean(),b-b.mean()) for a,b in zip(early,late)]
    isolated=all(v['values'][1]>0 and v['gap']>=.01 for v in records[:3])
    stable=bool(isolated and sim[-1]>=.5 and min(cor)>=.7)
    verdict=old.read('s122-gates.json')
    info=verdict.pop('stability')
    assert info['stable']==stable and info['isolated']==isolated
    assert max(abs(cor[0]-info['r0']),abs(cor[1]-info['r30']))<1e-8
    signs=iter(old.get('s122-signs.csv'))
    allrows=old.get('s122-skills.csv')
    rows=iter(allrows)
    draws=iter(old.get('s122-draws.csv'))
    times=iter(dict(mode='fixed',**r) for r in old.get('s122-temporal.csv'))
    sg={}
    coord={}
    for a,z in bank.items():
        sg[a],_=audit_sign(next(signs),a,[z],y)
        coord[a]=[cal.audit_coordinates(z,v,dict(arm=a,target=label),rows,draws)
                  for label,v in [('signed',y),('folded',m)]]
        cal.temporal(z,a,'fixed',times)
    sg['all'],orient=audit_sign(next(signs),'all',[bank['H2'],early,late],y)
    assert all(next(it,None) is None for it in (signs,rows,draws,times))
    consistent=orient==int(next(r for r in allrows if r['arm']=='H2' and r['target']=='signed')['polarity'])
    sc=sg['Y'] and sg['U'] and not sg['M'] and not sg['T']
    cc=(coord['H1']==coord['M']==[False,True] and coord['Y']==[True,False]
        and coord['U'][0] and coord['T']==[False,False])
    a=sc and stable and sg['all']
    b=cc and stable and coord['H2'][0]
    assert verdict==dict(sign_controls=sc,coordinate_controls=cc,sign=a,signed=b,consistent=consistent,
                         shared=a and b and consistent,temporal_claim=False,unit_claim=False)


def main(large):
    start=time.process_time()
    old.check_files()
    prev=old.read('s121-ledger.json')
    ledger=old.read('s122-ledger.json')
    lock=old.read('s122-lock.json')
    assert ledger['lock']==old.sha('s122-lock.json') and lock['previous']==old.sha('s121-ledger.json')
    assert prev['lock']==old.sha('s121-lock.json')
    prior=old.read('s121-lock.json')
    assert prior['axis']==old.sha('s112-lock.json')
    assert prior['raw']==old.sha('s121-raw.npy') and prior['ranks']==old.sha('s121-ranks.npy')
    assert prev['outputs']['s121-gates.json']==old.sha('s121-gates.json')
    assert len(ledger['outputs'])==5 and len(lock['files'])==4 and len(lock['code'])==4
    for n,h in {**prior['code'],**ledger['outputs'],**lock['files'],**lock['code']}.items():
        assert old.sha(n)==h,n
    raw,vec,ranks=[np.load(P/f's122-{k}.npy',allow_pickle=False) for k in ('raw','axes','ranks')]
    records=old.read('s122-fit.json')
    assert len(records)==5 and vec.shape==(5,2,2560)
    assert not vec[4,:,64:].any() and np.isfinite(vec).all()
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        if large:
            inputs(p,raw,vec,records)
        calibrate(p,raw,ranks,lock)
        recompute(p,raw,vec,records,lock,ranks)
    elapsed=time.process_time()-start
    assert ERR<1e-7 and old.MAXERR<1e-8 and elapsed<2400
    print('PASS S122 independent audit, source',large,'axis or score',ERR,'tables',old.MAXERR,
          'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--sources']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--sources' in sys.argv)
