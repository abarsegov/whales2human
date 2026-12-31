"""S104 independent verification with pair differences, Cholesky whitening and direct recomputation."""
from pathlib import Path
import sys,csv,math,json,hashlib,itertools,statistics as st
import numpy as np
from scipy.linalg import eigh,solve_triangular
from threadpoolctl import threadpool_limits
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
C='GCSIN'
ARMS=('H','D','J','K','U','T','P','L0')
SEEDS={102:261231102,99:26123199}
PLACEMENTS={102:[0,64,128,192],99:[0,3]}


def read(n):
    return json.loads((ROOT/n).read_bytes())


def table(name):
    with (ROOT/f's104-{name}.csv').open() as f:
        return list(csv.DictReader(f))


def sha(name):
    h=hashlib.sha256()
    with (ROOT/name).open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):
            h.update(block)
    return h.hexdigest()


def check_files():
    ledger=read('s104-ledger.json')
    lock=read('s104-lock.json')
    assert ledger['lock']==sha('s104-lock.json')
    assert lock['predictions']==sha('s104-blind.npz')
    files=lock['files']
    assert len(files)==22 and len(ledger['outputs'])==9
    assert files['s103-ledger.json']=='fd39cacc039710d83f04031f61ce8f81235876a2cf0a2ea5fe1c9d67f106c89b'
    assert files['s103-lock.json']==read('s103-ledger.json')['lock']
    assert files['s103-blind.npz']==read('s103-lock.json')['predictions']
    for n,v in {**ledger['outputs'],**files}.items():
        assert v==sha(n),n
    assert files['s102-stop.json']=='bba58ea54ae189cbe6545bc123a1e838f41ae35d82f2b314c80d54b5470130e5'
    assert read('s102-stop.json')['registered_result']=='STOP'
    assert files['s102-ledger.json']=='77b62db8b1ab045461d180a0d10a5e892617c0b3ae0115346b90a5c4383d58d2'
    assert files['s99-ledger.json']=='013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'
    digests=[]
    for b in SEEDS:
        p=f's{b}-'
        l,k,s,t=[read(p+v+'.json') for v in ('ledger','lock','seal','preflight')]
        assert l['lock']==files[p+'lock.json']
        assert k['events']==files[p+'events.npz'] and k['seal']==files[p+'seal.json']
        assert s['truth']==l['truth']==files[p+'truth.json']
        assert s['preflight']==k['preflight']==files[p+'preflight.json']
        if b==102:
            assert k['predictions']==files[p+'blind.npz']
        digests+=t['pairs']+t['engineering']
    assert len(digests)==1446 and all(len(set(q))==1446 for q in zip(*digests))
    return lock['fit']


@lru_cache(None)
def MOMENTS():
    t,w=np.polynomial.legendre.leggauss(160)
    x=(t+1)/2
    z=np.tanh(40*x)
    a,b=np.linalg.solve([[w@z/2,.5],[(w*x)@z/2,1/3]],[1.,.5])
    return float(a),float(b),None,None


def targets(b,d,r):
    def gen(stream):
        return np.random.Generator(np.random.PCG64([SEEDS[b],d,100*r+stream]))
    A,B,_,_=MOMENTS()
    def f(v):
        return A*math.tanh(40*v)+B*v
    g=gen(1)
    signs=[]
    previous=1.
    for i in range(30):
        if g.random() < (.9 if i else .5):
            previous=-previous
        signs.append(previous)
    step=[s*g.random() for s in signs]
    g=gen(2)
    rho=(1-math.sqrt(5))/2
    z=g.standard_normal()
    c=[math.erf(z/math.sqrt(2))]
    for j in range(29):
        z=rho*z+math.sqrt(1-rho*rho)*g.standard_normal()
        c.append(math.erf(z/math.sqrt(2)))
    g=gen(4)
    s=[2*g.random()-1]
    for j in range(29):
        while True:
            v,h=2*g.random(2)-1
            if h<=-.8*f(s[-1])*f(v):
                s.append(v)
                break
    i=2*gen(7).random(30)-1
    g=gen(3)
    ticks=[int(g.integers(35000,36501))]
    for k in g.integers(2850,3251,size=29):
        ticks.append(ticks[-1]+int(k))
    return dict(delays=(np.array([step,c,s,i])*5).tolist(),samples=ticks)


def restore(train):
    # Pair differences sum to n*sum(Xi'Xi) - (sum Xi)'(sum Xi).
    dim=train[0].shape[-1]
    items=[x/math.sqrt(np.square(x).sum()) for x in train]
    whole=np.vstack([m.reshape(-1,dim) for m in items])
    T=(whole.T@whole)/len(items)
    D=np.vstack([m[i]-m[j] for m in items for i,j in itertools.combinations(range(4),2)])
    A=T-(D.T@D)/(3*len(items))
    ridge=st.fmean(T.diagonal())
    L=np.linalg.cholesky(T+np.eye(dim)*ridge)
    W=solve_triangular(L,np.eye(dim),lower=True)
    vals,vec=eigh(W@A@W.T,driver='evr')
    assert vals[-1]>0
    gap=vals[-1]-vals[-2] if dim>1 else None
    assert gap is None or gap>1.e-9*max(abs(vals))
    v=W.T@vec[:,-1]
    v/=math.sqrt(math.fsum(v*v))
    if v[np.argmax(abs(v))]<0:
        v=-v
    return v,dict(recordings=len(items),ridge=ridge,leading=vals[-1],gap=gap,unpenalized=v@A@v/(v@T@v))


def metrics(z):
    terms=list(zip(z,z[1:]))
    l=-sum(a*b for a,b in terms)/sum(.5*(a*a+b*b) for a,b in terms)
    b=(sum(a*t<0 for a,t in terms)-sum(a*t>0 for a,t in terms))/len(terms)
    return l,b,b-l


def check(row,**reference):
    assert set(row)==set(reference)
    for k,v in reference.items():
        if v is None:
            assert row[k] in (None,'')
        elif isinstance(v,str):
            assert row[k]==v
        else:
            assert abs(float(row[k])-float(v))<1e-7,(k,row[k],v)


def sign_test(x):
    wins=sum(v>0 for v in x)
    losses=sum(v<0 for v in x)
    n=wins+losses
    return int(wins),int(losses),sum(math.comb(n,i) for i in range(wins,n+1))/2**n


def features(pred,old,b,fits,axes):
    p=PLACEMENTS[b]
    ids=np.random.Generator(np.random.PCG64([SEEDS[b],24,91])).permutation(240*len(p))
    truth=read(f's{b}-truth.json')
    assert ids.tolist()==np.ravel(truth['index']).tolist()
    signals,groups={},{}
    background=[]
    report=[]
    worst=0.
    with np.load(ROOT/f's{b}-events.npz',allow_pickle=False) as ev:
        for d,r in np.ndindex(24,2):
            meta=targets(b,d,r)
            orig=truth['settings'][d][r]
            assert meta['samples']==orig['samples']
            assert np.max(abs(np.array(meta['delays'])-orig['delays']))<1.e-12
            for c in range(5):
                offset=(5*d+c)*len(p)*2+r
                q=[int(ids[offset+2*j]) for j in range(len(p))]
                wh,ac=[[ev[str(i)+'_'+chan] for i in q] for chan in ('wh','ac')]
                all_times=wh+ac
                n=len(wh[0])
                for j,i in enumerate(q):
                    assert pred[f'{b}_wh'][i]==len(wh[j]) and pred[f'{b}_ac'][i]==len(ac[j])
                assert all(all(t1<t2 for t1,t2 in zip(s,s[1:])) for s in all_times)
                ok=n>=10 and all(len(x)==n for x in all_times) and all(max(t)-min(t)<=98784000 for t in zip(*all_times))
                if c==4:
                    for k,u,v in zip(p,wh,ac):
                        background.append(dict(bank=b,fold=r,draw=d,k=k,wh=len(u),ac=len(v),eligible=int(ok)))
                else:
                    assert ok and n==30
                    for stamps in all_times:
                        assert max(abs(int(t)-88200*x) for t,x in zip(stamps,meta['samples']))<=49392000
                    signals[d,r,c]=np.array(meta['delays'][c])
                for a in ARMS[:-1]:
                    assert (pred[f'{b}_{q[0]}_{a}'].size>0)==ok
                if ok:
                    groups[d,r,c]=q
        projections={}
        for a in 'HDJKUT':
            rows={}
            for key,q in groups.items():
                items=[ev[str(i)+'_'+a] for i in q]
                rows[key]=np.array([v-v.sum(0)/len(v) for v in items])
            if b==102:
                for r in (0,1):
                    train=[m for (_,fold,_),m in rows.items() if r==fold]
                    w,info=restore(train)
                    axes[a,r]=w
                    check(fits.pop(0),arm=a,train=r,**info)
            for key,values in rows.items():
                d,r,c=key
                i=groups[key][0]
                for arm in ((a,'P') if a=='H' else [a]):
                    w=axes[arm,1-r]
                    assert np.max(abs(w-pred[arm][1-r]))<1.e-7
                    scores=np.einsum('jik,k->ji',values,w)
                    err=np.max(abs(pred[f'{b}_{i}_{arm}']-scores))
                    assert err<1.e-7
                    worst=max(worst,err)
                    if arm=='P':
                        assert np.max(abs(old[f'{b}_{i}_HR']-scores))<1.e-7
                    if c!=4:
                        projections[d,r,c,arm]=scores
    for (d,r,c),t in signals.items():
        for a in ARMS:
            m=np.tile(t-st.fmean(t),(len(p),1)) if a=='L0' else projections[d,r,c,a]
            report.append(dict(bank=b,fold=r,arm=a,panel=C[c],draw=d,**measures(m,t)))
    draws=[]
    for d,r in np.ndindex(24,2):
        truth=np.vstack([signals[d,r,c] for c in range(4)])
        for a in ARMS:
            m=np.repeat(truth[:,None,:],len(p),axis=1) if a=='L0' else np.stack([projections[d,r,c,a] for c in range(4)])
            draws.append(dict(bank=b,fold=r,arm=a,draw=d,**difference(m,truth)))
    return report,background,worst,draws


def difference(m,t):
    H=np.eye(4)-.25
    J=np.eye(30)-1/30
    target=(H@t@J).flatten()
    raw=[z@J for z in np.moveaxis(m,1,0)]
    views=[(H@v).flatten() for v in raw]
    base=[np.square(x).sum() for x in raw]
    energies=[x@x for x in views]
    e=sum(energies)/sum(base) if sum(base)>0 else None
    if any(x<=1e-24*y for x,y in zip(energies,base)) or not np.any(target):
        return dict(fraction=e,concordance=None,correlation=None,orientation=None,success=0)
    c=min(1-sum((x-y)**2)/sum(x*x+y*y) for x,y in itertools.combinations(views,2))
    r=[np.corrcoef(x,target)[0,1] for x in views]
    z=min(map(abs,r))
    sign=1 if min(r)>0 else (-1 if max(r)<0 else 0)
    return dict(fraction=e,concordance=c,correlation=z,orientation=sign,
                success=int(sign!=0 and c>=.8 and z>=.7 and e>=.25))


def measures(m,t):
    def agree(a,b):
        return 1-math.fsum((a-b)**2)/math.fsum(a*a+b*b)
    def assoc(y):
        return abs(np.corrcoef(y,t)[0,1])
    z=m[0]
    u=sum(m)/len(m)
    denom=math.fsum(v*v for v in z)
    mask=1600*len(z)*z**2<=3*denom
    target=np.abs(t)*8<=1
    details=dict(single=min(agree(x,y) for x,y in itertools.combinations(m,2)),opposite=None,
                 weakest=None,energy=1-len(m)*sum(u*u)/np.square(m).sum(),norm=math.sqrt(sum(u*u)),
                 rho=min(map(assoc,m)),pooled=assoc(u),sign=np.sign(m*t).mean(),
                 hit=np.count_nonzero(mask&target),flagged=np.count_nonzero(mask),actual=np.count_nonzero(target))
    if len(m)==4:
        split=[agree(m[0]+m[k],sum((m[i] for i in range(1,4) if i!=k))) for k in (1,2,3)]
        details.update(opposite=split[1],weakest=min(split))
    for name,values in (('mean',u),('zero',z)):
        l,b,q=metrics(values.tolist())
        for k,v in zip('LBQ',(l,b,q)):
            details[k+name]=v
    return details


def aggregate(rows,noise,draws):
    residual=table('matched')
    means={}
    by={(x['bank'],x['fold'],x['arm'],x['panel'],x['draw']):x for x in rows}
    assert len(rows)==len(by)==3072 and len(draws)==768
    summaries,comp,orders,res=[table(n) for n in ('summary','contrasts','order','resolution')]
    groups=[]
    for b,r in itertools.product((102,99),(0,1)):
        cells={}
        distinctions={}
        def take(a,c,k):
            return [by[b,r,a,c,i][k] for i in range(24)]
        passes={}
        for a in ARMS:
            ds=[x for x in draws if (x['bank'],x['fold'],x['arm'])==(b,r,a)]
            assert sorted(u['draw'] for u in ds)==list(range(24))
            row=dict(bank=b,fold=r,arm=a,success=sum(x['success'] for x in ds),
                     oriented=sum(bool(x['orientation']) for x in ds))
            passes[a]=row['success']>17
            for k in ('fraction','correlation','concordance'):
                v=[x[k] for x in ds if x[k] is not None]
                row[k]=st.median(v) if v else None
                row[k+'_n']=len(v)
            check(residual.pop(0),**row)
            totals=dict(hit=0,flagged=0,actual=0)
            for c in 'GCSI':
                item=dict(bank=b,fold=r,arm=a,panel=c)
                for k in ['norm','energy','rho','single','opposite','weakest','pooled']:
                    v=[x for x in take(a,c,k) if x is not None]
                    item[k]=st.median(v) if v else None
                    if k in ('single','opposite','weakest','rho'):
                        bound=.7 if k=='rho' else .8
                        item[k+'_n']=sum(int(x>=bound) for x in v) if v else None
                for k in totals:
                    totals[k]+=sum(take(a,c,k))
                item['signed']=st.fmean(take(a,c,'sign'))
                item['agreement']=.5+abs(math.fsum(take(a,c,'sign')))/48
                for k in ('Lmean','Lzero','Bmean','Bzero','Qmean','Qzero'):
                    item[k]=st.fmean(take(a,c,k))
                check(summaries.pop(0),**item)
                cells[a,c]=item
            precision=totals['hit']/totals['flagged'] if totals['flagged'] else None
            recall=totals['hit']/totals['actual'] if totals['actual'] else None
            valid=bool(precision and recall and precision>=.5 and recall>=.5)
            check(res.pop(0),bank=b,fold=r,arm=a,**totals,precision=precision,recall=recall,resolved=valid)
            if a=='H':
                resolution=valid
            for m in ('mean','zero'):
                l,v,q=['%s%s'%(tag,m) for tag in 'LBQ']
                counts=[]
                for z in 'CS':
                    counts.append(sign_test([g-y for g,y in zip(take(a,'G',q),take(a,z,q))]))
                (wc,lc,pc),(ws,ls,ps)=counts
                ok=all(cells[a,z][l]>=.2 for z in 'GC') and cells[a,'G'][q]>=.05 and cells[a,'C'][q]<=-.05
                ok=ok and wc>17 and all(abs(cells[a,'I'][k])<=.1 for k in (l,v))
                alias=cells[a,'S'][l]>=.2 and cells[a,'S'][q]>=.05
                clean=not alias and ws>17
                distinctions[a,m]=ok,clean
                check(orders.pop(0),bank=b,fold=r,arm=a,view=m,C_wins=wc,C_losses=lc,C_p=pc,
                      S_wins=ws,S_losses=ls,S_p=ps,order=ok,alias=alias,specific=clean)
        for left,right,k in [('H','P','single'),('H','J','single'),('H','D','rho')]:
            dif=np.subtract(take(left,'I',k),take(right,'I',k))
            w,l,p=sign_test(dif)
            med=st.median(dif)
            keep=st.median(np.divide(take(left,'I','norm'),take(right,'I','norm'))) if k=='single' else None
            check(comp.pop(0),bank=b,fold=r,contrast=left+'-'+right,metric=k,median=med,wins=w,losses=l,p=p,norm_ratio=keep)
            if right=='P':
                retained=bool(keep>=.5)
                gain=bool(w>=18 and med>=.10)
            if k=='rho':
                extra=bool(med>=.05 and p<.05)
        ready=len({q['draw'] for q in noise if q['bank']==b and q['fold']==r and q['eligible']})
        stable=all(cells['H',c][k]>=18 for c in 'GCSI' for k in (('single_n','opposite_n') if b==102 else ('single_n',)))
        physical=all((cells[a,'I']['rho_n']>17 and cells[a,'I']['agreement']>=.8)==(a!='T') for a in ('U','H','T'))
        means[b,r]=cells['H','I']['signed']
        matched=passes['H'] and passes['U'] and not passes['T']
        reliable=stable and ready<2 and physical and retained and gain and matched
        order=all(distinctions[a,m][0]==(a!='T') for a in ('H','U','L0','T') for m in ('zero','mean'))
        specific=all(distinctions[a,m][1] for a in ('H','U','L0') for m in ('zero','mean'))
        groups.append(dict(bank=b,fold=r,eligible_noise=ready,stable=stable,gain=gain,retained=retained,
                           physical=physical,matched=matched,robust=reliable,extra=extra,order=order,specificity=specific,resolution=resolution))
    assert not residual
    for g in groups:
        r=g['fold']
        g['transfer']=means[102,r]*means[99,r]>0
        g['robust'] &= g['transfer']
    assert not summaries and not comp and not orders and not res
    test=read('s104-gates.json')
    assert test['by_bank_and_fold']==groups and test['coverage'] is True
    for which,keys in [('robust',['robust']),('increment',['robust','extra']),
                       ('candidate',['robust','order','specificity','resolution'])]:
        assert test[which] is all(u[k] for k in keys for u in groups)


def main():
    fits=check_files()
    contrasts=[]
    true,background,worst=[],[],0.
    with np.load(ROOT/'s104-blind.npz',allow_pickle=False) as p,np.load(ROOT/'s103-blind.npz',allow_pickle=False) as old:
        assert len(p.files)==3371
        axes={('P',r):old['HR'][r] for r in (0,1)}
        for b in SEEDS:
            rows,noise,err,draws=features(p,old,b,fits,axes)
            contrasts.extend(draws)
            true.extend(rows)
            background.extend(noise)
            worst=max(worst,err)
    assert not fits
    for file,data in [('noise',background),('records',true),('draws',contrasts)]:
        for row,ref in zip(table(file),data,strict=True):
            check(row,**ref)
    aggregate(true,background,contrasts)
    print('PASS S104 independent whitening, scalar and paired replay',len(true),len(background),'max projection error',float(worst))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
