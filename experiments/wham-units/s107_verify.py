"""Independent S107 regeneration, block standardized symmetric solve and metric verification."""
from pathlib import Path
import sys,csv,math,json,hashlib,itertools,statistics as st
import numpy as np
from scipy.linalg import solve as symmetric_solve
from threadpoolctl import threadpool_limits
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
C='GCSIN'
ARMS=('H','B','M','P','V','D','E','U','T')
SEEDS={102:261231102,99:26123199}
PLACEMENTS={102:[0,64,128,192],99:[0,3]}


def read(n):
    return json.loads((ROOT/n).read_bytes())


def table(name):
    with (ROOT/f's107-{name}.csv').open() as f:
        return list(csv.DictReader(f))


def sha(name):
    h=hashlib.sha256()
    with (ROOT/name).open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):
            h.update(block)
    return h.hexdigest()


def check_files():
    ledger=read('s107-ledger.json')
    lock=read('s107-lock.json')
    assert ledger['lock']==sha('s107-lock.json')
    assert lock['predictions']==sha('s107-blind.npz')
    files=lock['files']
    assert len(files)==24 and len(ledger['outputs'])==6
    assert files['s106-ledger.json']=='0dbce4d7aada7bf8e5685b51ea0568077d56b26f5054f3ffeeafe872543e94ee'
    assert files['s106-lock.json']==read('s106-ledger.json')['lock']
    assert files['s106-blind.npz']==read('s106-lock.json')['predictions']
    cache=read('s107-cache.json')
    assert cache['cache']==files['s107-cache.npz'] and cache['max_difference_error']<1.e-7
    assert {n:v for n,v in files.items() if not n.startswith('s107-cache')}==cache['files']
    audit=read('s107-framecheck.json')
    assert audit['code']==sha('s107_framecheck.py') and audit['cache']==cache['cache']
    assert audit['rows']>=34560 and audit['worst']<1.e-7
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
    n=int(wins+losses)
    return int(wins),int(losses),sum(math.comb(n,i) for i in range(wins,n+1))/2**n


def survey(p):
    nrows=table('noise')
    quiet=True
    ids={}
    physical={}
    alignment=[]
    for b,k in PLACEMENTS.items():
        z=np.random.Generator(np.random.PCG64([SEEDS[b],24,91])).permutation(240*len(k))
        old=read(f's{b}-truth.json')
        assert z.tolist()==np.ravel(old['index']).tolist()
        valid=p[f'valid{b}']
        wh=p[f'wh{b}']
        ac=p[f'ac{b}']
        ids[b]=[]
        physical[b]=[]
        with np.load(ROOT/f's{b}-events.npz',allow_pickle=False) as ev:
            assert len(ev.files)==8*len(z)
            for d,r in np.ndindex(24,2):
                meta=targets(b,d,r)
                assert meta['samples']==old['settings'][d][r]['samples']
                delta=np.array(meta['delays'])
                assert np.max(abs(delta-old['settings'][d][r]['delays']))<1.e-12
                if b==102:
                    rng=np.random.Generator(np.random.PCG64([261231106,d,r]))
                    perm=np.arange(30)
                    while any(j==a for j,a in enumerate(perm)):
                        perm=rng.permutation(30)
                for c in range(5):
                    pos=(5*d+c)*len(k)*2+r
                    q=[int(z[pos+2*j]) for j in range(len(k))]
                    stamps=[ev[str(i)+'_'+a] for i in q for a in ('wh','ac')]
                    assert all(t.dtype==np.int64 and (np.diff(t)>0).all() for t in stamps)
                    n=len(stamps[0])
                    ready=(n>=10 and all(len(u)==n for u in stamps) and
                        all(max(s)-min(s)<=98784000 for s in zip(*stamps)))
                    assert all(valid[i]==ready for i in q)
                    assert not ready or n==30
                    for j,i in enumerate(q):
                        assert wh[i]==len(stamps[2*j]) and ac[i]==len(stamps[2*j+1])
                        if c==4:
                            check(nrows.pop(0),bank=b,draw=d,fold=r,k=k[j],wh=wh[i],ac=ac[i],eligible=ready)
                            if ready:
                                quiet=False
                    if c==4:
                        continue
                    assert ready and n==30
                    assert all(abs(int(t)-x*88200)<=49392000 for u in stamps for t,x in zip(u,meta['samples']))
                    ids[b].append(q)
                    physical[b].append(delta[c]*1000)
                    if b==102:
                        alignment.append(delta[c][perm]*1000)
    assert not nrows
    return ids,physical,alignment,quiet


def refit(z,label,blocks):
    # Standardize each block to unit average squared column norm, then
    # solve the common-penalty system by symmetric indefinite factorization.
    mu=z.mean(0)
    z-=mu
    m=z.shape[1]//blocks
    norm=np.array([math.sqrt(np.sum(part*part)/m) for part in np.hsplit(z,blocks)])
    scales=np.repeat(norm,m)
    z/=scales
    S=z.T@z
    S+=.01*np.eye(len(S))
    y0=st.fmean(label)
    raw=symmetric_solve(S,z.T@(label-y0),assume_a='sym')
    w=raw/scales
    return w,y0-w@mu,norm**2/100


def retrieve(ev,cache,b,inds,arm,swaps):
    source={'B':'H','M':'H','P':'H','V':'H','E':'D'}.get(arm,arm)
    dim=dict(H=1280,D=32,U=4,T=1)[source]
    blocks=2 if arm in 'HPVD' else 1
    x=np.empty((len(inds),30,dim*blocks))
    for j,i in enumerate(inds):
        if arm!='M':
            x[j,:,:dim]=ev[str(i)+'_'+source]
        if arm=='M' or blocks==2:
            common=cache[f'{b}_{i}_{source}']
            if arm=='P':
                common=common[swaps[b,i]]
            x[j,:,-dim:]=common
    return x.reshape(len(inds)*30,-1),blocks


def rebuild(p,ids,physical,alignment,details):
    pred={}
    valid=p['valid99']
    extra=set(np.flatnonzero(valid))-set(np.ravel(ids[99]))
    training=np.ravel(ids[102])
    held=np.r_[np.ravel(ids[99]),np.array(sorted(extra),int)]
    swaps={}
    for b,ks in PLACEMENTS.items():
        z=np.random.Generator(np.random.PCG64([SEEDS[b],24,91])).permutation(240*len(ks))
        for d,r in np.ndindex(24,2):
            rng=np.random.default_rng([261231107,b,d,r])
            fixed=True
            while fixed:
                perm=rng.permutation(30)
                fixed=any(j==i for j,i in enumerate(perm))
            for i in z[10*d*len(ks)+r:10*(d+1)*len(ks):2]:
                swaps[b,i]=perm
    assert len(swaps)==1440
    worst=0.
    with np.load(ROOT/'s102-events.npz') as src,np.load(ROOT/'s99-events.npz') as dst, np.load(ROOT/'s107-cache.npz') as cache:
        for a in ARMS:
            x,count=retrieve(src,cache,102,training,a,swaps)
            y=np.repeat(np.array(alignment if a=='V' else physical[102]),4,axis=0).flatten()
            w,b,penalty=refit(x,y,count)
            del x
            assert np.allclose(p['coef'+a],np.r_[w,b],atol=1.e-7,rtol=1.e-10)
            item=details.pop(0)
            assert np.allclose(item.pop('ridge'),penalty,rtol=1.e-12,atol=1.e-7)
            check(item,arm=a,dim=len(w),intercept=b,norm=math.sqrt(math.fsum(w*w)))
            v,_=retrieve(dst,cache,99,held,a,swaps)
            forecast=(np.einsum('ij,j->i',v,w)+b).reshape(-1,30)
            del v
            actual=p[a]
            assert np.isnan(actual[~valid]).all() and np.isfinite(actual[valid]).all()
            worst=max(worst,float(np.max(abs(forecast-actual[held]))))
            pred[a]=forecast[:384].reshape(24,2,4,2,30)
    with np.load(ROOT/'s106-blind.npz') as before:
        for a,old in [('B','H'),('E','D'),('U','U'),('T','T')]:
            assert np.max(abs(before[old][held]-p[a][held]))<1.e-7
    assert worst<1.e-7 and not details
    return pred,worst


def ratio(x,y):
    return x/y if y else None


def summary(t,q):
    u=t.flatten()
    v=q.flatten()
    central=[(x,y) for x,y in zip(u,v) if -125<=x<=125]
    plus=[y for x,y in central if x>=0]
    minus=[y for x,y in central if x<0]
    au=ratio(sum((int(a>b)+.5*int(a==b)) for a in plus for b in minus),len(plus)*len(minus))
    entries=len(central)
    flags=np.count_nonzero((-125<=v)&(v<=125))
    hits=[(x,y) for x,y in central if -125<=y<=125]
    correct=sum((x<0)==(y<0) for x,y in hits)
    sign=sum((x<0)==(y<0) for x,y in central)
    full=np.corrcoef(u,v)[0,1] if np.ptp(v)>0 else None
    err=np.abs(u-v)
    return dict(total=len(u),central=entries,positive=len(plus),flagged=flags,hit=len(hits),signed_hit=correct,
        precision=ratio(len(hits),flags),recall=ratio(len(hits),entries),
        signed_precision=ratio(correct,flags),signed_recall=ratio(correct,entries),
        central_sign=ratio(sign,entries),auc=au,pearson=full,sign=1-np.count_nonzero((u<0)!=(v<0))/len(u),
        mae=st.fmean(err),medae=st.median(err),central_mae=ratio(math.fsum(abs(x-y) for x,y in central),entries))


def review(y,pred,quiet):
    totals,stability,tests,contrasts=[table(k) for k in ('summary','stability','tests','contrasts')]
    arms={}
    for a in ARMS:
        basics=[]
        fine=[]
        placement=[]
        tasks=[]
        for r in [0,1,'all']:
            i=slice(None) if r=='all' else slice(r,r+1)
            t=y[:,i]
            p=pred[a][:,i]
            x,z=p[:,:,:,0],p[:,:,:,1]
            mask=np.abs(t)<=125
            n=mask.sum()
            assert n>=40
            same=(x<0)==(z<0)
            both=np.sum(mask&same&((t<0)==(x<0))&(np.maximum(abs(x),abs(z))<=125))
            step=mask&same
            check(stability.pop(0),arm=a,fold=r,sign=same.sum()/t.size,central_sign=step.sum()/n,
                  both=both,central=n,median_change=st.median(abs(x-z).flatten()))
            if r!='all':
                placement.append(same.sum()/t.size>=.8 and step.sum()/n>=.7)
            for j,k in enumerate((0,3)):
                q=p[:,:,:,j]
                for c in ['all',0,1,2,3]:
                    h=slice(None) if c=='all' else c
                    row=summary(t[:,:,h],q[:,:,h])
                    check(totals.pop(0),arm=a,fold=r,k=k,panel='all' if c=='all' else C[c],**row)
                    if r!='all' and c==3:
                        basics.append((row['pearson'] or 0)>=.8 and row['sign']>=.8)
                    if r!='all' and c=='all':
                        fine.append((row['signed_precision'] or 0)>=.5 and row['signed_recall']>=.5 and row['central_sign']>=.8)
                if r=='all':
                    u,v=t[:,:,3].ravel(),q[:,:,3].ravel()
                    for limit,bit in ((125,'sign'),(250,'flag')):
                        subset=abs(u)<=limit
                        guesses=(v<0) if bit=='sign' else (abs(v)>125)
                        truth=(u<0) if bit=='sign' else (abs(u)>125)
                        w,l,prob=sign_test(np.where(guesses[subset]==truth[subset],1,-1))
                        assert w+l>=limit*4/25
                        check(tests.pop(0),arm=a,k=k,bit=bit,n=w+l,correct=w,accuracy=w/(w+l),p=prob,passed=prob<=.0125)
                        tasks.append(prob<=.0125)
        arms[a]=dict(coarse=all(basics),fine=all(fine),stable=all(placement),assignment=all(tasks))
    gains={}
    for j,k in enumerate((0,3)):
        for band in ('I','central'):
            def errors(a):
                result=[]
                for signals,truth in zip(pred[a],y):
                    diff=np.abs(signals[:,:,j]-truth)
                    part=diff[:,3].flatten() if band=='I' else diff[abs(truth)<=125]
                    if len(part)>0:
                        result.append(st.fmean(part))
                return np.asarray(result)
            for pair in ('HB','HP','HD','DE'):
                a,b=pair
                base=errors(b)
                delta=base-errors(a)
                n=len(delta)
                assert n>=20 and min(base)>0
                w,l,p=sign_test(delta)
                fraction=sorted(1-errors(a)/base)
                rank=0
                while 40*sum(math.comb(n,i) for i in range(rank+1))<=2**n:
                    rank+=1
                lo=fraction[rank-1]
                hi=fraction[n-rank]
                med=st.median(fraction)
                yes=bool(w>=math.ceil(.75*n) and med>=.10 and lo>0)
                gains[pair,k,band]=yes
                check(contrasts.pop(0),k=k,band=band,arm=a,baseline=b,n=n,reduction=st.median(delta),
                      fraction=med,wins=w,losses=l,p=p,rank=rank,lo=lo,hi=hi,passed=yes)
    assert not (totals or tests or stability or contrasts)
    ok=quiet and all(arms[a][g] for a in 'HU' for g in arms[a]) and not any(
        arms[a][g] for a in 'TV' for g in ('coarse','fine','assignment'))
    def success(band):
        return all(gains[pair,k,band] for pair in ('HB','HP') for k in (0,3))
    more=all(gains['HD',k,band] for k in (0,3) for band in ('I','central'))
    fine=ok and success('central')
    assert read('s107-gates.json')==dict(coverage=True,noise_abstention=quiet,arms=arms,
                   central_transfer=ok,broad_gain=success('I'),central_gain=success('central'),
                   fine_increment=fine,codec_advantage=fine and more)


def main():
    info=check_files()
    with np.load(ROOT/'s107-blind.npz',allow_pickle=False) as p:
        assert len(p.files)==24
        ids,physical,perms,quiet=survey(p)
        pred,err=rebuild(p,ids,physical,perms,info)
    review(np.array(physical[99]).reshape(24,2,4,30),pred,quiet)
    print('PASS S107 independent standardized solve, times, 270 summaries, 36 assignment tests and gates. Max prediction error',err)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
