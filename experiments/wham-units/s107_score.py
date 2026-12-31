"""S107 score only locked held-out predictions, with event-level assignment tests."""
from pathlib import Path
import sys,math,time
import numpy as np
from scipy.stats import binomtest,rankdata
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s107_common import ROOT,ARMS,K,COND,TICK,index,load,h,inputs,encode,put,tab,ident,supported


def div(n,d):
    return float(n/d) if d else None


def tail(hits,n):
    return float(binomtest(int(hits),int(n),alternative='greater').pvalue) if n else 1.


def metrics(y,p):
    y=y.ravel()
    p=p.ravel()
    small=abs(y)<=125
    flag=abs(p)<=125
    signs=(y>=0)==(p>=0)
    hit=int(np.sum(small&flag))
    right=int(np.sum(small&flag&signs))
    n=int(small.sum())
    m=int(flag.sum())
    pos=y[small]>=0
    k=int(pos.sum())
    auc=div(rankdata(p[small])[pos].sum()-k*(k+1)/2,k*(n-k))
    err=abs(y-p)
    r=div(np.sum((p-p.mean())*(y-y.mean())),np.linalg.norm(y-y.mean())*np.linalg.norm(p-p.mean()))
    return dict(total=len(y),central=n,positive=k,flagged=m,hit=hit,signed_hit=right,
        precision=div(hit,m),recall=div(hit,n),signed_precision=div(right,m),signed_recall=div(right,n),
        central_sign=div(signs[small].sum(),n),auc=auc,pearson=r,sign=float(signs.mean()),
        mae=float(err.mean()),medae=float(np.median(err)),central_mae=div(err[small].sum(),n))


def consistent(y,p,q):
    eq=(p>=0)==(q>=0)
    use=abs(y)<=125
    hit=use&eq&((p>=0)==(y>=0))&(abs(p)<=125)&(abs(q)<=125)
    return dict(sign=float(eq.mean()),central_sign=float(eq[use].mean()),both=int(hit.sum()),
                central=int(use.sum()),median_change=float(np.median(abs(p-q))))


def tests(y,p):
    central=abs(y)<=125
    local=abs(y)<=250
    assert not np.any(np.isin(abs(y),[0.,125.,250.]))
    for name,mask,ok,minimum in [
        ('sign',central,(p>=0)==(y>=0),20),('flag',local,(abs(p)<=125)==central,40)]:
        n=int(mask.sum())
        assert n>=minimum
        yes=int((ok&mask).sum())
        prob=tail(yes,n)
        yield dict(bit=name,n=n,correct=yes,accuracy=yes/n,p=prob,passed=int(prob<=.0125))


def collect():
    # Axes of y are draw, rendering, law, event.
    y=np.empty((24,2,4,30))
    vals={(a,k):np.empty_like(y) for a in ARMS for k in K[99]}
    noise=[]
    with np.load(ROOT/'s107-blind.npz',allow_pickle=False) as saved:
        for b,ks in K.items():
            ix=index(b)
            truth=load(f's{b}-truth.json')
            assert np.array_equal(ix,truth['index'])
            mask=saved[f'valid{b}']
            counts={a:saved[f'{a}{b}'] for a in ('wh','ac')}
            if b==99:
                pred={a:saved[a] for a in ARMS}
                for p in pred.values():
                    assert np.isfinite(p[mask]).all() and np.isnan(p[~mask]).all()
            with np.load(ROOT/f's{b}-events.npz',allow_pickle=False) as z:
                for d,r,c in np.ndindex(24,2,5):
                    g=ix[d,c,:,r]
                    times={(k,a):z[f'{i}_{a}'] for i,k in zip(g,ks) for a in counts}
                    valid=bool(supported(list(times.values())))
                    assert np.all(mask[g]==valid)
                    for i,k in zip(g,ks):
                        assert all(counts[a][i]==len(times[k,a]) for a in counts)
                        if c==4:
                            noise.append(dict(bank=b,draw=d,fold=r,k=k,wh=len(times[k,'wh']),
                                ac=len(times[k,'ac']),eligible=int(valid)))
                    if c==4:
                        continue
                    truthrow=truth['settings'][d][r]
                    ticks=np.array(truthrow['samples'])*88200
                    assert valid and all(len(t)==30 and max(abs(ticks-t))<=35*TICK for t in times.values())
                    if b==99:
                        y[d,r,c]=np.array(truthrow['delays'][c])*1000
                        for k,i in zip(ks,g):
                            for a in ARMS:
                                vals[a,k][d,r,c]=pred[a][i]
    return y,vals,noise


def interval(values):
    v=np.sort(values)
    n=len(v)
    j=max(i for i in range(1,n//2+1) if 2*tail(n-i+1,n)<=.05)
    return j,float(v[j-1]),float(v[-j])


def paired(y,p,q,band):
    mask=(abs(y)<=125) if band=='central' else np.broadcast_to(
        (np.arange(4)==3)[None,None,:,None],y.shape)
    draws=mask.any(axis=(1,2,3))
    def errors(u):
        return np.array([abs(x-t)[m].mean() for x,t,m in zip(u[draws],y[draws],mask[draws])])
    base,arm=errors(q),errors(p)
    n=len(base)
    assert n>=20 and min(base)>0
    delta=base-arm
    wins=int(np.sum(delta>0))
    losses=int(np.sum(delta<0))
    frac=delta/base
    j,low,high=interval(frac)
    md=float(np.median(frac))
    return dict(n=n,reduction=float(np.median(delta)),fraction=md,wins=wins,losses=losses,
        p=tail(wins,wins+losses),rank=j,lo=low,hi=high,
        passed=int(4*wins>=3*n and md>=.10 and low>0))


def good(x,t):
    return x is not None and x>=t


def analysis(y,vals,noise):
    summary=[]
    changes=[]
    bits=[]
    contrasts=[]
    arms={}
    for a in ARMS:
        fine=coarse=stable=local=True
        for r in [0,1,'all']:
            def take(u,c='all'):
                return u[:,slice(None) if r=='all' else r,slice(None) if c=='all' else c,:]
            t=take(y)
            u,v=[take(vals[a,k]) for k in K[99]]
            assert (abs(t)<=125).sum()>=40
            change=consistent(t,u,v)
            changes.append(dict(arm=a,fold=r,**change))
            if r!='all':
                stable=stable and change['sign']>=.8 and change['central_sign']>=.7
            for k in K[99]:
                p=vals[a,k]
                for c in ['all',0,1,2,3]:
                    item=metrics(take(y,c),take(p,c))
                    summary.append(dict(arm=a,fold=r,k=k,panel='all' if c=='all' else COND[c],**item))
                    if r!='all' and c=='all':
                        fine=fine and good(item['signed_precision'],.5) and good(item['signed_recall'],.5) and good(item['central_sign'],.8)
                    if r!='all' and c==3:
                        coarse=coarse and good(item['pearson'],.8) and good(item['sign'],.8)
                if r=='all':
                    for result in tests(y[:,:,3],p[:,:,3]):
                        bits.append(dict(arm=a,k=k,**result))
                        local=local and bool(result['passed'])
        arms[a]=dict(coarse=coarse,fine=fine,stable=stable,assignment=local)
    for k in K[99]:
        for band in ('I','central'):
            for a,b in ('HB','HP','HD','DE'):
                contrasts.append(dict(k=k,band=band,arm=a,baseline=b,
                    **paired(y,vals[a,k],vals[b,k],band)))
    quiet=not any(x['eligible'] for x in noise)
    def joint(t):
        return all(arms[a][t]==(a in 'HU') for a in 'HUTV')
    primary=(quiet and joint('coarse') and joint('fine') and joint('assignment') and
             arms['H']['stable'] and arms['U']['stable'])
    def passes(band,pairs):
        return all(x['passed'] for x in contrasts if x['band']==band and x['arm']+x['baseline'] in pairs)
    broad=passes('I',('HB','HP'))
    small=passes('central',('HB','HP'))
    advantage=all(passes(band,('HD',)) for band in ('I','central'))
    gates=dict(coverage=True,noise_abstention=quiet,arms=arms,central_transfer=primary,
               broad_gain=broad,central_gain=small,fine_increment=primary and small,
               codec_advantage=primary and small and advantage)
    return dict(summary=summary,stability=changes,tests=bits,contrasts=contrasts,noise=noise),gates


def main(check):
    start=time.process_time()
    lock=load('s107-lock.json')
    assert lock['files']==inputs() and lock['predictions']==h('s107-blind.npz')
    with np.load(ROOT/'s106-blind.npz') as old,np.load(ROOT/'s107-blind.npz') as new:
        for a,b in ('BH','ED','UU','TT'):
            assert np.array_equal(old['valid99'],new['valid99'])
            assert np.allclose(new[a],old[b],equal_nan=True,atol=1.e-7,rtol=0)
    tables,gates=analysis(*collect())
    outputs={f's107-{k}.csv':tab(t) for k,t in tables.items()}
    outputs['s107-gates.json']=encode(gates)
    for name,raw in outputs.items():
        put(name,raw,check)
    put('s107-ledger.json',encode(dict(lock=h('s107-lock.json'),outputs=ident(outputs))),check)
    cpu=time.process_time()-start
    assert cpu<600
    print('PASS S107 held-out transfer diagnostics',h('s107-ledger.json'),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
