"""Registered S108 scoring after the anonymous Gram lock."""
from pathlib import Path
import sys,time,itertools,math
import numpy as np
from scipy.stats import binomtest
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s108_common import ROOT,TICK,ARMS,SUPPORT,K,COND,index,load,h,inputs,put,tab,encode,ident,supported


def center(a):
    n=a.shape[-1]
    diag=np.arange(n)
    out=a.copy()
    out[...,diag,diag]=0.
    t=out.sum(-1)
    out-=(t[...,None,:]+t[..., :,None])/(n-2)
    out+=t.sum(-1)[...,None,None]/((n-1)*(n-2))
    out[...,diag,diag]=0.
    norm=np.linalg.norm(out,axis=(-2,-1))
    bad=norm<=1.e-12*np.linalg.norm(a,axis=(-2,-1))
    w=out/np.where(bad,1.,norm)[...,None,None]
    return np.where(bad[...,None,None],0.,w),bad


def dot(x,y):
    return (x*y).sum(axis=(-2,-1))


def signed(w,t,b,d,r):
    # w: placements x supports x arms x 30 x 30
    rng=np.random.Generator(np.random.PCG64([261231108,b,d,r]))
    s=np.empty((4096,30))
    assert np.all(t!=0)
    s[0]=np.sign(t)
    s[1:]=np.where(rng.random((4095,30))<.5,-1.,1.)
    i,j=np.triu_indices(30,1)
    mean=w.mean(0)
    edges=(mean[...,i,j]+mean[...,j,i]).reshape(-1,len(i))
    return ((s[:,i]*s[:,j])@edges.T).reshape(4096,2,len(ARMS))/math.sqrt(870)


def rank_metrics(w,y):
    target,missing=center(y[:,:,None]*y[:,None,:])
    positive,zero=center(abs(y[:,:,None]*y[:,None,:]))
    assert not np.any(missing|zero)
    def strength(t):
        return dot(w,t[:,None,None,None]).min(axis=(0,1))
    order=y.argsort(axis=1)
    ranked=[w[r][...,order[r],:][...,:,order[r]] for r in (0,1)]
    aligned=dot(*ranked)
    slot=dot(w[0],w[1])
    return dict(physical=strength(target),magnitude=strength(positive),rank=aligned.min(0),
                slot=slot.max(0),gain=(aligned-slot).min(0))


def assess(bank,p,noise,draws,signals):
    ks=K[bank]
    idx=index(bank)
    truth=load(f's{bank}-truth.json')
    assert np.array_equal(idx,truth['index'])
    mask=p[f'valid{bank}']
    counts={a:p[f'{a}{bank}'] for a in ('wh','ac')}
    matrices=p[f'gram{bank}']
    sizes=p[f'size{bank}']
    assert np.isfinite(matrices).all() and not np.any(matrices[~mask])
    assert np.isin(sizes[mask],[5,6]).all()
    with np.load(ROOT/f's{bank}-events.npz',allow_pickle=False) as z:
        for d,r,c in np.ndindex(24,2,5):
            ids=idx[d,c,:,r]
            stamps={(j,a):z[f'{i}_{a}'] for j,i in enumerate(ids) for a in counts}
            ok=bool(supported(list(stamps.values())))
            assert (mask[ids]==ok).all()
            for j,i in enumerate(ids):
                assert all(counts[a][i]==len(stamps[j,a]) for a in counts)
                if c==4:
                    noise.append(dict(bank=bank,draw=d,fold=r,k=ks[j],wh=len(stamps[j,'wh']),
                                      ac=len(stamps[j,'ac']),eligible=int(ok)))
            if c<4:
                ticks=np.array(truth['settings'][d][r]['samples'])*88200
                assert ok and all(len(u)==30 and max(abs(ticks-u))<=35*TICK for u in stamps.values())
    aggregate=np.zeros((4096,2,len(ARMS)))
    for d in range(24):
        stats={}
        for c in range(4):
            groups=idx[d,c].T
            # Rendering, placement, support, representation, event, event
            raw=matrices[groups]
            w,bad=center(raw)
            stats['degenerate_'+COND[c]]=bad.sum(axis=(0,1))
            stats['stability_'+COND[c]]=np.minimum.reduce([dot(w[r,j],w[r,k])
                for r in (0,1) for j,k in itertools.combinations(range(len(ks)),2)])
            if c==3:
                val=np.array([truth['settings'][d][r]['delays'][c] for r in (0,1)])
                stats.update(rank_metrics(w,val))
                for r in range(2):
                    aggregate+=signed(w[r],val[r],bank,d,r)
                energy=np.trace(raw,axis1=-2,axis2=-1)
                fractions={}
                for a,b in [('Q','F'),('K','D')]:
                    denom=energy[...,ARMS.index(b)]
                    assert np.all(denom>0)
                    fractions[a]=(energy[...,ARMS.index(a)]/denom).mean(axis=(0,1))
                    assert max(fractions[a])<=1+1.e-10
                six=float(np.mean(sizes[groups]==6))
        for j,support in enumerate(SUPPORT):
            for k,arm in enumerate(ARMS):
                row=dict(bank=bank,support=support,arm=arm,draw=d,six=six,
                         residual_energy=float(fractions[arm][j]) if arm in fractions else None)
                for key,m in stats.items():
                    row[key]=int(m[j,k]) if key.startswith('degenerate') else float(m[j,k])
                row['joint']=int(row['degenerate_I']==0 and row['stability_I']>=.50 and
                    row['physical']>=.20 and row['rank']>=.10 and row['gain']>=.10)
                draws.append(row)
    for j,support in enumerate(SUPPORT):
        for k,a in enumerate(ARMS):
            data=aggregate[:,j,k]/48
            count=int((data[1:]>=data[0]-1.e-12).sum())
            prob=(count+1)/4096
            signals.append(dict(bank=bank,support=support,arm=a,stat=float(data[0]),
                       null_mean=float(data[1:].mean()),exceed=count,p=prob,passed=int(prob<=.0125)))


def decision(draws,noise,signals):
    summary=[]
    gains=[]
    checks=[]
    for b in K:
        for s in SUPPORT:
            values={}
            for a in ARMS:
                items=[v for v in draws if (v['bank'],v['support'],v['arm'])==(b,s,a)]
                assert [v['draw'] for v in items]==list(range(24))
                values[a]=items
                row=dict(bank=b,support=s,arm=a)
                for key in list(items[0])[4:]:
                    vals=[u[key] for u in items]
                    if key.startswith('degenerate') or key=='joint':
                        row[key]=sum(vals)
                    else:
                        row[key]=None if vals[0] is None else float(np.median(vals))
                summary.append(row)
            flags={a:sum(t['joint'] for t in v)>=18 for a,v in values.items()}
            tests={x['arm']:bool(x['passed']) for x in signals if x['bank']==b and x['support']==s}
            assert len(tests)==len(ARMS)
            for a in 'KP':
                x=[u['physical']-v['physical'] for u,v in zip(values['Q'],values[a])]
                w=sum(t>0 for t in x)
                l=sum(t<0 for t in x)
                prob=float(binomtest(w,w+l,alternative='greater').pvalue) if w+l else 1.
                med=float(np.median(x))
                gains.append(dict(bank=b,support=s,contrast='Q-'+a,median=med,wins=w,losses=l,p=prob))
                if a=='K':
                    inc=w>=18 and med>=.05
            checks.append(dict(bank=b,support=s,geometry=flags['Q'],positive=flags['U'],
                 negative=not (flags['G'] or flags['T']),sign=tests['Q'],positive_sign=tests['U'],gain=inc))
    quiet=not any(x['eligible'] for x in noise)
    joint=quiet and all(x[k] for x in checks for k in ('geometry','positive','negative','sign','positive_sign'))
    return summary,gains,dict(coverage=True,quiet=quiet,cells=checks,
                         residual_geometry=joint,codec_increment=joint and all(x['gain'] for x in checks))


def main(check):
    start=time.process_time()
    lock=load('s108-lock.json')
    assert inputs()==lock['files'] and h('s108-blind.npz')==lock['grams']
    noise,draws,signals=[],[],[]
    with np.load(ROOT/'s108-blind.npz',allow_pickle=False) as p:
        for b in K:
            assess(b,p,noise,draws,signals)
    summary,gains,gates=decision(draws,noise,signals)
    tables=dict(noise=noise,draws=draws,summary=summary,contrasts=gains,signs=signals)
    files={f's108-{k}.csv':tab(v) for k,v in tables.items()}
    files['s108-gates.json']=encode(gates)
    for n,raw in files.items():
        put(n,raw,check)
    put('s108-ledger.json',encode(dict(lock=h('s108-lock.json'),outputs=ident(files))),check)
    print('PASS S108 geometry scoring',h('s108-ledger.json'),'CPU',round(time.process_time()-start,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
