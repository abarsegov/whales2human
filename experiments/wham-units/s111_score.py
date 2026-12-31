"""S111 fixed S107 measurement audit on matched S99 paths."""
from pathlib import Path
import hashlib,math,csv,io,json,sys,time
from functools import lru_cache
import numpy as np

ROOT=Path(__file__).resolve().parent
ARMS='HDUTV'
BANDS=(('all',0.,np.inf),('to25',0.,25.),('25to125',25.,125.),('125to250',125.,250.),
       ('250to1000',250.,1000.),('broad',1000.,np.inf),('near',0.,250.))
TOL={'near':125.,'broad':500.}
EPS=1.e-7
LEDGER='709d22a821cd6c1b9493e3b108d648ef7ad42ab625cff2a26d57866b058e3a06'
SEEDS={99:26123199}
CODE=['s111-plan.md','s111_score.py','s111_examples.py','s111_verify.py']


def digest(n):
    g=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        while b:=f.read(2**20):
            g.update(b)
    return g.hexdigest()


def read(n):
    return json.loads((ROOT/n).read_bytes())


def encode(x):
    return (json.dumps(x,indent=1,allow_nan=False)+'\n').encode()


def tab(rows):
    o=io.StringIO()
    w=csv.DictWriter(o,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return o.getvalue().encode()


def output(name,buf,check):
    if check:
        assert (ROOT/name).read_bytes()==buf,name
    else:
        with (ROOT/name).open('xb') as fp:
            fp.write(buf)



def csvrows(n):
    return list(csv.DictReader((ROOT/n).read_text().splitlines()))


def pins():
    ledger=read('s107-ledger.json')
    lock=read('s107-lock.json')
    deps={'s107-ledger.json':LEDGER,'s107-lock.json':ledger['lock'],'s107-blind.npz':lock['predictions']}
    for n in ('s99-truth.json','s102-stop.json'):
        deps[n]=lock['files'][n]
    for n in ('s107-noise.csv','s107-summary.csv','s107-gates.json'):
        deps[n]=ledger['outputs'][n]
    assert all(digest(n)==key for n,key in deps.items())
    gates=read('s107-gates.json')
    assert gates['coverage'] and gates['noise_abstention'] and not gates['central_transfer']
    assert read('s102-stop.json')['registered_result']=='STOP'
    noise=csvrows('s107-noise.csv')
    assert len(noise)==288 and not any(int(q['eligible']) for q in noise)
    return {**deps,**{n:digest(n) for n in CODE}}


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


def collect():
    old=read('s99-truth.json')
    indices=np.random.default_rng([26123199,24,91]).permutation(480).reshape(24,5,2,2)
    assert np.array_equal(indices,old['index'])
    y0=np.empty((24,2,4,30))
    for d,r in np.ndindex(24,2):
        meta=old['settings'][d][r]
        sim=targets(99,d,r)
        assert meta['samples']==sim['samples']
        assert np.max(abs(np.array(sim['delays'])-np.array(meta['delays'])))<1.e-12
        y0[d,r]=np.array(meta['delays'])*1000
    y=y0.transpose(0,1,3,2)
    ix=indices[:,:4].transpose(0,3,1,2)
    previous={(q['arm'],int(q['k'])):q for q in csvrows('s107-summary.csv')
              if q['fold']=='all' and q['panel']=='I' and q['arm'] in ARMS}
    vals={}
    with np.load(ROOT/'s107-blind.npz',allow_pickle=False) as z:
        mask=z['valid99']
        assert mask[ix].all() and not mask[indices[:,4]].any() and mask.sum()==384
        for a in ('wh','ac'):
            assert np.all(z[a+'99'][mask]==30)
        for a in ARMS:
            arr=z[a]
            assert arr.shape==(480,30) and np.isfinite(arr[mask]).all() and np.isnan(arr[~mask]).all()
            pred=arr[ix].transpose(0,1,4,2,3)
            assert pred.shape==(24,2,30,4,2)
            vals[a]=pred
            t=y[...,3].ravel()
            for j,k in enumerate((0,3)):
                p=pred[...,3,j].ravel()
                q=previous.pop((a,k))
                assert len(p)==int(q['total']) and sum(abs(t)<=125)==int(q['central'])
                for key,v in [('sign',np.mean((t>=0)==(p>=0))),('mae',abs(t-p).mean()),
                              ('pearson',np.corrcoef(t,p)[0,1])]:
                    assert abs(float(q[key])-v)<1.e-7
    assert not previous
    return y,vals


def contrasts(y,p):
    i,j=np.triu_indices(4,1)
    dy=y[...,j]-y[...,i]
    gaps=abs(dy)
    assert gaps.min()>0
    h=(p[...,j,:]-p[...,i,:])*np.sign(dy)[...,None]
    joint=(h>EPS).all(-1)
    err=abs(h-gaps[...,None]).max(-1)
    change=abs(h[...,1]-h[...,0])
    largest=change.max(-1)
    assert np.max(abs(largest-np.ptp(p[...,1]-p[...,0],axis=-1)))<1.e-7
    return gaps,h,joint,err,change


def factorize(y,p):
    e=p-y[...,None]
    mean=e.mean(axis=(-2,-1),keepdims=True)
    law=e.mean(axis=-1,keepdims=True)-mean
    shift=e.mean(axis=-2,keepdims=True)-mean
    cross=e-mean-law-shift
    mse=lambda z:float(np.mean(z*z))
    amounts=dict(shared=mse(mean),law=mse(law),shift=mse(shift),interaction=mse(cross))
    total=mse(e)
    assert total>0 and abs(sum(amounts.values())-total)<1.e-9*max(1.,total)
    after=mse(e.mean(-1))
    removable=amounts['shift']+amounts['interaction']
    assert abs(total-after-removable)<1.e-9*max(1.,total)
    slots=contrasts(y,p)
    worst=slots[-1].max(-1)
    ordered=slots[2].all(-1)
    return dict(mse=total,**amounts,**{k+'_share':v/total for k,v in amounts.items()},
                shift_removable=removable/total,rmse=math.sqrt(total),mean_rmse=math.sqrt(after),
                slots=int(ordered.size),ranked=int(ordered.sum()),rank_rate=float(ordered.mean()),
                max_change_p10=float(np.quantile(worst,.1)),max_change_median=float(np.median(worst)),
                max_change_p90=float(np.quantile(worst,.9)))


def passes(n,m):
    return int(n>0 and 5*m>=4*n)


def summarize(arm,y,p):
    g,h,good,err,change=contrasts(y,p)
    rows=[]
    draws=[]
    for name,lo,hi in BANDS:
        use=(g>lo)&(g<=hi)
        n=int(use.sum())
        assert n>0
        v=g[use]
        q=h[use]
        r=good[use]
        gains=(v[:,None]*q).sum(0)/(v@v)
        a,b=(q>EPS).sum(0)
        assert n==len(v)
        item=dict(arm=arm,band=name,n=n,right0=int(a),right3=int(b),right_both=int(r.sum()),
                  rate0=float(a/n),rate3=float(b/n),rate_both=float(r.mean()),
                  gain0=float(gains[0]),gain3=float(gains[1]),
                  worst_median=float(np.median(err[use])),change_median=float(np.median(change[use])))
        rows.append(item)
        if name not in TOL:
            continue
        acc=good&(err<=TOL[name])
        counts=[]
        for d in range(24):
            count=int(use[d].sum())
            right=int((use[d]&good[d]).sum())
            precise=int((use[d]&acc[d]).sum())
            row=dict(arm=arm,band=name,draw=d,n=count,right=right,precise=precise,
                     fraction=right/count if count else 0.,order_pass=passes(count,right),
                     precise_pass=passes(count,precise))
            draws.append(row)
            counts.append(row)
        yes=sum(t['order_pass'] for t in counts)
        both=sum(t['precise_pass'] for t in counts)
        hits=int(acc[use].sum())
        item.update(precise=hits,precise_rate=hits/n,order_draws=yes,precise_draws=both,
                    directional=int(yes>=18 and passes(n,int(r.sum()))),
                    calibrated=int(both>=18 and passes(n,hits) and np.all((gains>=.8)&(gains<=1.2))))
    for item in rows:
        for k in ('precise','precise_rate','order_draws','precise_draws','directional','calibrated'):
            item.setdefault(k,None)
    return rows,draws

def calibration(a,y,p):
    t=y[...,3].reshape(48,30)
    v=p[...,3,:].reshape(48,30,2)
    t0=t-t.mean(1,keepdims=True)
    errs=v-t[...,None]
    paths=[]
    moments=[]
    for j,k in enumerate((0,3)):
        f=v[...,j]
        e=errs[...,j]
        slope=(t0*(f-f.mean(1,keepdims=True))).sum(1)/(t0*t0).sum(1)
        params=dict(bias=e.mean(1),slope=slope,intercept=f.mean(1)-slope*t.mean(1),
                    rmse=np.sqrt((e*e).mean(1)),mae=abs(e).mean(1))
        for i in range(48):
            paths.append(dict(arm=a,k=k,draw=i//2,render=i%2,**{z:float(w[i]) for z,w in params.items()}))
        values={z+'_'+suffix:float(np.quantile(w,q)) for z,w in params.items()
                for q,suffix in ((.1,'p10'),(.5,'p50'),(.9,'p90'))}
        assert e.var()>0
        moments.append(dict(arm=a,k=k,**values,slope_ok=int(((slope>=.8)&(slope<=1.2)).sum()),
                      bias_ok=int((abs(params['bias'])<=125).sum()),
                      inflation=float(30*params['bias'].var()/e.var()),exchangeable=1410/1439))
    sign=np.mean((t[...,None]>=0)==(v>=0),axis=(0,1))
    shifts=errs[...,1]-errs[...,0]
    corr=float(np.corrcoef(errs.reshape(-1,2).T)[0,1])
    assert math.isfinite(corr)
    paired=dict(arm=a,error_corr=corr,bias_change=float(shifts.mean()),
                path_shift_median=float(np.median(abs(shifts.mean(1)))),
                weaker_sign=float(sign.min()))
    return paths,moments,paired


def gates(results,draws):
    scores={(x['arm'],x['band']):x for x in results}
    pairs=[]
    for band in ('near','broad'):
        def col(a):
            return np.array([x['fraction'] for x in draws if x['arm']==a and x['band']==band])
        d=col('H')-col('D')
        assert d.shape==(24,)
        wins=int((d>0).sum())
        md=float(np.median(d))
        pairs.append(dict(band=band,median=md,wins=wins,passed=md>=.05 and wins>=18))
    def ok(a,b):
        return bool(scores[a,b]['calibrated'])
    controls=all(ok('U',b) and not ok('V',b) and not ok('T',b) for b in TOL)
    eligible=controls and all(ok('H',b) for b in TOL)
    return dict(controls=controls,eligible=eligible,increment=eligible and all(x['passed'] for x in pairs),
                comparisons=pairs)


def main(check):
    start=time.process_time()
    ref=pins()
    output('s111-lock.json',encode(ref),check)
    y,vals=collect()
    rows,draws,parts,paths,summary,shifts=[],[],[],[],[],[]
    for a in ARMS:
        r,d=summarize(a,y,vals[a])
        rows+=r
        draws+=d
        parts.append(dict(arm=a,**factorize(y,vals[a])))
        u,v,w=calibration(a,y,vals[a])
        paths+=u
        summary+=v
        shifts.append(w)
    assert len(paths)==480 and len(rows)==35 and len(draws)==240
    data=dict(contrasts=rows,draws=draws,parts=parts,paths=paths,summary=summary,shifts=shifts)
    files={'s111-'+k+'.csv':tab(v) for k,v in data.items()}
    files['s111-gates.json']=encode(gates(rows,draws))
    for name,buf in files.items():
        assert all(z not in buf for z in (b',nan',b',inf',b',-inf'))
        output(name,buf,check)
    assert pins()==ref
    output('s111-ledger.json',encode(dict(lock=digest('s111-lock.json'),outputs={n:digest(n) for n in files})),check)
    cpu=time.process_time()-start
    assert cpu<600
    print('PASS S111 matched slots and calibration',digest('s111-ledger.json'),'CPU',round(cpu,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    main('--check' in sys.argv)
