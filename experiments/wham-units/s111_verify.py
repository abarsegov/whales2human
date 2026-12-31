"""S111 independent verification by sorting, Helmert products and scalar regression."""
from pathlib import Path
from decimal import Decimal
import numpy as np
from scipy.linalg import helmert
from scipy.integrate import quad
from scipy.special import ndtr
import sys,hashlib,itertools,math,statistics as st,csv,json,time

P=Path(__file__).resolve().parent
MAXERR=0.
LABELS=['H','D','U','T','V']
GROUPS=['all','to25','25to125','125to250','250to1000','broad','near']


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


def check_files():
    ledger=read('s111-ledger.json')
    lock=read('s111-lock.json')
    assert ledger['lock']==sha('s111-lock.json') and len(ledger['outputs'])==7 and len(lock)==12
    for n,v in {**ledger['outputs'],**lock}.items():
        assert sha(n)==v
    assert lock['s107-ledger.json']=='709d22a821cd6c1b9493e3b108d648ef7ad42ab625cff2a26d57866b058e3a06'
    prior=read('s107-ledger.json')
    seal=read('s107-lock.json')
    assert prior['lock']==lock['s107-lock.json'] and seal['predictions']==lock['s107-blind.npz']
    for n in ['s107-noise.csv','s107-gates.json','s107-summary.csv']:
        assert prior['outputs'][n]==lock[n]
    for n in ['s99-truth.json','s102-stop.json']:
        assert seal['files'][n]==lock[n]
    assert read('s102-stop.json')['registered_result']=='STOP'
    old=read('s107-gates.json')
    assert old['coverage'] and old['noise_abstention'] and not old['central_transfer']
    assert not any(int(z['eligible']) for z in get('s107-noise.csv'))
    return {n:iter(get('s111-'+n+'.csv')) for n in ('contrasts','draws','parts','paths','summary','shifts')}


def generate(d,r):
    def gen(n):
        return np.random.default_rng((26123199,d,100*r+n))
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


def inputs(z):
    base=read('s99-truth.json')
    idx=np.random.Generator(np.random.PCG64([26123199,24,91])).permutation(480)
    assert idx.tolist()==np.ravel(base['index']).tolist()
    valid=z['valid99']
    assert all(valid[v]==(i%20<16) for i,v in enumerate(idx))
    assert (z['wh99'][valid]==30).all() and (z['ac99'][valid]==30).all()
    y=[]
    groups=[]
    for d,r in itertools.product(range(24),range(2)):
        value=np.asarray(base['settings'][d][r]['delays']).T*1000
        assert np.max(abs(value-generate(d,r)))<1.e-7
        y.append(value)
        groups.append([[idx[d*20+4*j+2*k+r] for k in range(2)] for j in range(4)])
    return np.stack(y),np.array(groups)


def distribution(data,f):
    a=sorted(data)
    j=(len(a)-1)*f
    m=math.floor(j)
    return a[m]+(j-m)*(a[math.ceil(j)]-a[m])


def check_parts(y,p,hits,worst):
    x=(p-y[...,None]).reshape(-1,8)
    basis=np.kron(helmert(4,full=True),helmert(2,full=True))
    energy=np.square(x@basis.T).sum(0)/x.size
    shared,shift=energy[:2]
    law,interaction=energy[2::2].sum(),energy[3::2].sum()
    mse=math.fsum(energy)
    trimmed=((x[:,::2]+x[:,1::2])/2)**2
    return dict(mse=mse,shared=shared,shift=shift,law=law,interaction=interaction,
                shared_share=shared/mse,shift_share=shift/mse,law_share=law/mse,
                interaction_share=interaction/mse,shift_removable=1-trimmed.mean()/mse,
                rmse=math.sqrt(mse),mean_rmse=math.sqrt(trimmed.mean()),slots=len(x),ranked=hits,
                rank_rate=hits/len(x),max_change_p10=distribution(worst,.1),
                max_change_median=st.median(worst),max_change_p90=distribution(worst,.9))


def audit_contrasts(t,a,y,p):
    groups={n:[] for n in GROUPS}
    tall=0
    shifts=[]
    for i in range(48):
        for j in range(30):
            order=np.argsort(y[i,j])
            xx,pp=y[i,j,order],p[i,j,order]
            tall+=int((np.diff(pp,axis=0)>1e-7).all())
            e=pp[:,1]-pp[:,0]
            shifts.append(float(max(e)-min(e)))
            for lo,hi in itertools.combinations(range(4),2):
                g=xx[hi]-xx[lo]
                h,k=pp[hi]-pp[lo]
                item=(i//2,g,h,k)
                groups['all'].append(item)
                for name,upper in zip(GROUPS[1:6],[25,125,250,1000,math.inf]):
                    if g<=upper:
                        groups[name].append(item)
                        break
                if g<=250:
                    groups['near'].append(item)
    verify(next(t['parts']),arm=a,**check_parts(y,p,tall,shifts))
    flag={}
    frac={}
    for band,items in groups.items():
        n=len(items)
        draws,g,h,k=zip(*items)
        yes=[min(v,z)>1.e-7 for v,z in zip(h,k)]
        errors=[max(abs(v-gap),abs(z-gap)) for v,z,gap in zip(h,k,g)]
        total=math.fsum(v*v for v in g)
        sl=[math.fsum(v*w for v,w in zip(g,obs))/total for obs in [h,k]]
        right=[sum(1 for x in w if x>1.e-7) for w in [h,k]]
        more=dict.fromkeys('precise precise_rate order_draws precise_draws directional calibrated'.split())
        if band in ('near','broad'):
            eps=125 if band=='near' else 500
            both=[u and v<=eps for u,v in zip(yes,errors)]
            m=count=0
            frac[band]=[]
            for d in range(24):
                loc=[j for j,i in enumerate(draws) if i==d]
                ok=sum(int(yes[j]) for j in loc)
                tight=sum(int(both[j]) for j in loc)
                per=ok/len(loc) if loc else 0.
                A=int(per>=.8)
                B=int(bool(loc) and tight/len(loc)>=.8)
                verify(next(t['draws']),arm=a,band=band,draw=d,n=len(loc),right=ok,precise=tight,
                       fraction=per,order_pass=A,precise_pass=B)
                frac[band].append(per)
                m+=A
                count+=B
            qual=bool(count>=18 and sum(both)/n>=.8 and min(sl)>=.8 and max(sl)<=1.2)
            flag[band]=qual
            more=dict(precise=int(sum(both)),precise_rate=sum(both)/n,order_draws=m,precise_draws=count,
                      directional=int(m>=18 and sum(yes)/n>=.8),calibrated=int(qual))
        verify(next(t['contrasts']),arm=a,band=band,n=n,right0=right[0],right3=right[1],
               right_both=int(sum(yes)),rate0=right[0]/n,rate3=right[1]/n,rate_both=sum(yes)/n,
               gain0=sl[0],gain3=sl[1],worst_median=st.median(errors),
               change_median=st.median(abs(v-w) for v,w in zip(h,k)),**more)
    return flag,frac


def audit_paths(t,a,x,p,old):
    truth=x.ravel().tolist()
    shifts=[]
    signs=[]
    for j,k in enumerate((0,3)):
        recs=[]
        for i in range(48):
            u=x[i].tolist()
            v=p[i,:,j].tolist()
            err=[b-c for b,c in zip(v,u)]
            slope,intercept=st.linear_regression(u,v)
            stats=dict(bias=st.mean(err),slope=slope,intercept=intercept,
                       rmse=math.sqrt(st.mean(e*e for e in err)),mae=st.mean(map(abs,err)))
            verify(next(t['paths']),arm=a,k=k,draw=i//2,render=i%2,**stats)
            recs.append(stats)
        full=p[:,:,j].ravel().tolist()
        errors=[v-u for u,v in zip(truth,full)]
        shifts.append(errors)
        signs.append(st.mean(int((u>=0)==(v>=0)) for u,v in zip(truth,full)))
        row=old.pop((a,k))
        assert int(row['total'])==len(full) and int(row['central'])==sum(abs(z)<=125 for z in truth)
        assert abs(signs[-1]-float(row['sign']))<1.e-7
        assert abs(st.mean(map(abs,errors))-float(row['mae']))<1.e-7
        assert abs(st.correlation(truth,full)-float(row['pearson']))<1.e-7
        inf=30*st.pvariance(w['bias'] for w in recs)/st.pvariance(errors)
        cols={key+'_p'+str(q):distribution([z[key] for z in recs],q/100) for q in [10,50,90] for key in recs[0]}
        verify(next(t['summary']),arm=a,k=k,**cols,inflation=inf,exchangeable=1-29/1439,
               slope_ok=sum(.8<=z['slope']<=1.2 for z in recs),bias_ok=sum(abs(z['bias'])<=125 for z in recs))
    diff=[b-c for b,c in zip(shifts[1],shifts[0])]
    verify(next(t['shifts']),arm=a,error_corr=st.correlation(*shifts),bias_change=st.mean(diff),
           weaker_sign=min(signs),path_shift_median=st.median(abs(st.mean(diff[i:i+30])) for i in range(0,1440,30)))


def main():
    start=time.process_time()
    tables=check_files()
    old={(q['arm'],int(q['k'])):q for q in get('s107-summary.csv')
         if q['panel']=='I' and q['fold']=='all' and q['arm'] in LABELS}
    flags,rates={},{}
    with np.load(P/'s107-blind.npz',allow_pickle=False) as z:
        y,ids=inputs(z)
        for a in LABELS:
            arr=z[a]
            assert np.all(np.isnan(arr[~z['valid99']])) and np.all(np.isfinite(arr[z['valid99']]))
            p=arr[ids].transpose(0,3,1,2)
            flags[a],rates[a]=audit_contrasts(tables,a,y,p)
            audit_paths(tables,a,y[:,:,3],p[:,:,3,:],old)
    assert not old and all(next(k,None) is None for k in tables.values())
    report=read('s111-gates.json')
    control=all(flags['U'].values()) and not (any(flags['T'].values()) or any(flags['V'].values()))
    eligible=control and all(flags['H'].values())
    good=[]
    pairs=report.pop('comparisons')
    assert len(pairs)==2
    for band,row in zip(['near','broad'],pairs):
        gains=[a-b for a,b in zip(rates['H'][band],rates['D'][band])]
        wins=sum(x>0 for x in gains)
        ok=wins>=18 and st.median(gains)>=.05
        assert row['band']==band and row['wins']==wins and row['passed']==ok
        assert abs(row['median']-st.median(gains))<1.e-7
        good.append(ok)
    assert report==dict(controls=control,eligible=eligible,increment=eligible and all(good))
    elapsed=time.process_time()-start
    assert elapsed<600
    print('PASS S111 sorted pairs, 35 contrasts, 240 draw rows, 480 regressions, Helmert and gates. Worst absolute',MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Assertions required')
    main()
