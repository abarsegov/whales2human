"""Independent S112 order audit with explicit pair counts and whole-path swaps."""
from pathlib import Path
from decimal import Decimal
import csv,hashlib,json,itertools,sys,time,math,statistics as st
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
MAXERR=0.


def verify(row,**fields):
    global MAXERR
    assert set(fields)==set(row)
    for k,v in fields.items():
        text=row[k]
        if v is None:
            assert text=='',(k,text)
        elif isinstance(v,str):
            assert v==text,(k,text,v)
        elif isinstance(v,(int,np.integer)):
            assert Decimal(text)==int(v),(k,text,v)
        else:
            err=abs(float(text)-v)
            assert err<=1.e-7*max(1.,abs(v)),(k,text,v)
            MAXERR=max(MAXERR,err)


def sha(n):
    return hashlib.sha256((P/n).read_bytes()).hexdigest()


def read(n):
    return json.loads((P/n).read_bytes())



def get(n):
    return list(csv.DictReader((P/n).read_text().splitlines()))


def generate(seed,d,r):
    def gen(n):
        return np.random.default_rng((seed,d,100*r+n))
    a=gen(1)
    flip=a.random(30)<np.r_[.5,np.full(29,.9)]
    step=np.cumprod(1-2*flip.astype(int))*a.random(30)
    normal=gen(2).normal(size=30)
    rho=-2/(1+math.sqrt(5))
    for i in range(1,30):
        normal[i]=rho*normal[i-1]+math.sqrt(1-rho*rho)*normal[i]
    copula=2*ndtr(normal)-1
    q=1-math.log(math.cosh(40))/40
    u=quad(lambda x:x*(1-math.tanh(40*x)),0,1,epsabs=1.e-14)[0]
    def f(x):
        return (math.tanh(40*x)+(-6*q+12*u)*x)/(1-4*q+6*u)
    sc=gen(4)
    smooth=[sc.uniform(-1,1)]
    while len(smooth)<30:
        x=sc.uniform(-1,1)
        if sc.random()<=.5-.4*f(smooth[-1])*f(x):
            smooth.append(x)
    bits=gen(7).bit_generator.random_raw(30)
    independent=[(int(t)>>11)*2.**-52-1 for t in bits]
    return np.column_stack((step,copula,smooth,independent))*5000


def check_files():
    lock=read('s112-lock.json')
    ledger=read('s112-ledger.json')
    assert len(lock['files'])==11 and len(lock['bulk'])==3
    assert ledger['lock']==sha('s112-lock.json') and lock['projections']==sha('s112-blind.npz')
    assert len(ledger['outputs'])==4
    for n,v in {**lock['files'],**ledger['outputs']}.items():
        assert sha(n)==v
    assert sha('s107-cache.json')=='e1a4398ca00cfb1a7931196d6d8b03ee85cb448764037736ffbf51b33045c906'
    assert read('s102-stop.json')['registered_result']=='STOP'
    ref=read('s107-cache.json')
    for n,v in {**lock['bulk'],**lock['files']}.items():
        if n.startswith('s112') or n=='s107-cache.json':
            continue
        assert (ref['cache'] if n=='s107-cache.npz' else ref['files'][n])==v
    unique=[]
    for b in (99,102):
        pre=read(f's{b}-preflight.json')
        unique.extend(pre['pairs']+pre['engineering'])
    assert len(unique)==1446 and all(len(set(t))==1446 for t in zip(*unique))
    report=read('s112-axischeck.json')
    assert report['lock']==ledger['lock'] and report['code']==sha('s112_axischeck.py')
    assert sorted(q['arm'] for q in report['checked'])==sorted('HBDUT')
    assert all(q['max_error']<1.e-7 for q in report['checked'])


def verify_paths(p):
    background=iter(get('s112-noise.csv'))
    for bank,seed,k in [(102,261231102,4),(99,26123199,2)]:
        old=read(f's{bank}-truth.json')
        ids=np.random.Generator(np.random.PCG64((seed,24,91))).permutation(240*k)
        assert ids.tolist()==np.ravel(old['index']).tolist()
        ticks=p[f'times{bank}']
        mask=p[f'keep{bank}']
        sizes=p[f'counts{bank}']
        coords=[]
        locs=[]
        for i in range(48):
            d,r=divmod(i,2)
            attr=old['settings'][d][r]
            expected=np.array(attr['samples'])*88200
            val=np.asarray(attr['delays'])*1000
            assert np.max(abs(val.T-generate(seed,d,r)))<1.e-7
            coords.append(val)
            paths=[]
            for c in range(5):
                group=[int(ids[2*k*(5*d+c)+2*j+r]) for j in range(k)]
                paths.append(group)
                stamps=[ticks[m,j,:sizes[m,j]] for m in group for j in range(2)]
                assert all(np.all(v[1:]>v[:-1]) for v in stamps)
                order=len(stamps[0])
                good=order>=10 and all(len(v)==order for v in stamps) and all(
                    max(slot)-min(slot)<=98784000 for slot in zip(*stamps))
                assert all(mask[m]==good for m in group)
                if c<4:
                    assert good and order==30 and all(abs(v-expected).max()<=49392000 for v in stamps)
                else:
                    assert not good
                    for j,m in enumerate(group):
                        verify(next(background),bank=bank,draw=d,render=r,placement=j,
                               wh=sizes[m,0],ac=sizes[m,1],eligible=0)
            locs.append(paths[:4])
    assert next(background,None) is None
    return np.array(coords),np.array(locs)


def enumerate_pairs(y,v,task):
    out=[]
    for a,b in zip(y,v):
        lists=[]
        for t,s in ([(a[3],b[3].T)] if task=='I' else zip(a.T,b.transpose(2,0,1))):
            seq=np.argsort(t)
            i,j=np.triu_indices(len(t),1)
            l=seq[i]
            h=seq[j]
            assert np.all(t[h]>t[l])
            lists.append(np.column_stack((t[h]-t[l],s[h]-s[l])))
        out.append(np.vstack(lists))
    return np.asarray(out)


def outcomes(gaps,band):
    counts=[]
    for mat in gaps:
        subset={'all':mat,'near':mat[mat[:,0]<=250],'broad':mat[mat[:,0]>1000]}[band]
        both=subset[:,1:]
        tied=(abs(both)<=1.e-9).any(axis=-1)
        c=int((both.min(1)>1.e-9).sum())
        r=int((both.max(1)<-1.e-9).sum())
        n=len(both)
        tie=int(tied.sum())
        counts.append((n,c,r,tie,n-c-r-tie))
    return counts


def product_scores(counts,random):
    v=np.asarray([[c/n,r/n] if n else [0.,0.] for n,c,r,t,m in counts])
    within=(v[::2]*v[1::2]).sum(1)
    # Directly enumerate all pairs of renderings that belong to different draws.
    i,j=np.triu_indices(48,1)
    keep=(i//2!=j//2)
    i,j=i[keep],j[keep]
    assert len(i)==1104
    x=float((v[i]*v[j]).sum(1).mean())
    if random is None:
        return within,x,None,None
    hits=0
    for start in range(0,len(random),128):
        flip=random[start:start+128]
        a=np.where(flip[:,:,None],v[None,:,::-1],v[None,:,:])
        products=(a[:,i,0]*a[:,j,0]+a[:,i,1]*a[:,j,1]).mean(1)
        hits+=int((products>=x-1.e-12).sum())
    return within,x,hits,(hits+1)/8192


def main():
    begin=time.process_time()
    check_files()
    draws=iter(get('s112-draws.csv'))
    summary=iter(get('s112-summary.csv'))
    main_q={}
    flags={}
    bits=np.random.PCG64(261231112).random_raw((8191,48))
    swaps=(bits>>63)==0
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        y,ids=verify_paths(p)
        for arm in 'HBDUT':
            v=p[arm][ids]
            assert v.shape==(48,4,2,30)
            assert abs(np.linalg.norm(v,axis=-1)-math.sqrt(30)).max()<1.e-7
            for task in ['I','matched']:
                pairs=enumerate_pairs(y,v,task)
                for band in ['broad','near','all']:
                    data=outcomes(pairs,band)
                    q,x,high,prob=product_scores(data,swaps if task=='I' else None)
                    for d in range(24):
                        detail={}
                        for r in [0,1]:
                            for k,val in zip(['n','C','R','tie','discordant'],data[2*d+r]):
                                detail[k+str(r)]=val
                        verify(next(draws),arm=arm,task=task,band=band,draw=d,Q=q[d],**detail)
                    n,ok,rev,tied,mixed=map(sum,zip(*data))
                    stable=[(c+r)/m if m else 0. for m,c,r,_,_ in data]
                    yes=sum(1 for a in q if a>=.64)
                    passed=None
                    if band=='broad' and task=='I':
                        passed=int(yes>=18 and x>=.64 and prob<=.0125)
                        flags[arm]=bool(passed)
                        main_q[arm]=q
                    verify(next(summary),arm=arm,task=task,band=band,pairs=n,empty=sum(z[0]==0 for z in data),
                           C=ok,R=rev,ties=tied,discordant=mixed,pooled_stable=(ok+rev)/n if n else 0.,
                           avg_stable=st.mean(stable),avg_q=st.mean(q),median_q=st.median(q),
                           successes=yes,X=x,exceed=high,p=prob,passes=passed)
    assert next(draws,None) is None and next(summary,None) is None
    out=read('s112-gates.json')
    control=flags['U'] and not flags['T']
    ok=control and flags['H']
    assert out['controls']==control and out['transfer']==ok and len(out['contrasts'])==2
    for alt,row in zip(('B','D'),out['contrasts']):
        diff=main_q['H']-main_q[alt]
        wins=sum(1 for z in diff if z>1.e-10)
        md=st.median(diff)
        assert row['against']==alt and row['wins']==wins and abs(row['median']-md)<1.e-7
        assert row['advantage']==(ok and md>=.05 and wins>=18)
    cpu=time.process_time()-begin
    assert cpu<900
    print('PASS S112 sorted pairs, 720 draws, 15 direct reversal tests, 30 summaries and gates. Worst',MAXERR,'CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main()
