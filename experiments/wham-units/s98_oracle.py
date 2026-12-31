"""S98 fixed source-span diagnostic. All signs are intentionally visible."""
from pathlib import Path
import sys, csv, io, hashlib, json, time
import numpy as np
from scipy.optimize import linprog
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
PINS={96:'64017948be56da538bc4662ab3fe390d9d0ffaf13aff4dda62c934cb12f1cd06',
      97:'d8ced7aac94ec0af578613b9959e9e182405469f60dd343026a1427f430bb4a8'}
CODE=['s98-plan.md','s98_oracle.py','s98_examples.py']
ARMS=['H','H4','D','D4','U','T']
PANELS='GRFY'
D=np.repeat([.5,.25,.25],30)


def sha(n):
    with (ROOT/n).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()


def doc(n):
    return json.loads((ROOT/n).read_bytes())


def put(n,b):
    with (ROOT/n).open('xb') as f:
        f.write(b)


def encode(data):
    return (json.dumps(data,indent=1,allow_nan=False)+'\n').encode()


def table(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def files():
    return [f's{q}-{v}' for q in (96,97) for v in ('ledger.json','lock.json','seal.json','truth.json','events.npz')]


def validate():
    hashes={n:sha(n) for n in files()+CODE}
    meta={}
    for q,s in PINS.items():
        p=f's{q}-'
        assert hashes[p+'ledger.json']==s
        ledger=doc(p+'ledger.json')
        assert ledger['lock' if q==96 else 'model']==hashes[p+'lock.json']
        lock=doc(p+'lock.json')
        assert hashes[p+'events.npz']==lock['events'] and hashes[p+'seal.json']==lock['seal']
        assert hashes[p+'truth.json']==doc(p+'seal.json')['truth']
        t=doc(p+'truth.json')
        idx=np.random.default_rng([26123100+q,24,91]).permutation(384).reshape(24,4,2,2)
        assert np.array_equal(idx,t['index'])
        meta[q]=idx,t['settings']
    return hashes,meta


def record(bank,meta,d,c,r):
    idx,settings=meta
    ids=idx[d,c,:,r]
    truth=settings[d][r]
    ticks=np.stack([bank[f'{i}_{det}'] for i in ids for det in ('wh','ac')])
    assert ticks.shape==(4,30) and np.all(np.diff(ticks)>0)
    assert np.ptp(ticks,axis=0).max()<=70*1411200
    assert abs(ticks-88200*np.array(truth['samples'])).max()<=35*1411200
    sign=np.sign(truth['delays'][c])
    assert len(sign)==30 and np.all(abs(sign)==1)
    out={'sign':sign}
    for a in 'HDUT':
        out[a]=np.stack([bank[f'{i}_{a}'] for i in ids])
        assert out[a].shape==(2,30,dict(H=1280,D=32,U=4,T=1)[a]) and np.isfinite(out[a]).all()
    return out


def transform(x):
    mu=x[:,:30].mean(1,keepdims=True)
    f=np.linalg.norm(x[:,:30]-mu,axis=(1,2),keepdims=True)
    assert np.min(f)>0.
    z=((x-mu)/f).mean(0)
    z-=z[:30].mean(0)
    return z/np.linalg.norm(z[:30])


def basis(x,cap):
    z=transform(x)
    _,s,v=np.linalg.svd(z[:30],full_matrices=False)
    rel=s/s[0]
    assert not np.any((rel>=.5e-9)&(rel<=2e-9))
    rank=int(np.sum(rel>1.e-9))
    assert 1<=rank<=29
    if cap:
        assert rank>=4 and 1-s[4]/s[3]>1.e-8
        rank=4
    out=np.column_stack((z@v[:rank].T/s[:rank],np.ones(len(z))/np.sqrt(30)))
    assert abs(out[:30].T@out[:30]-np.eye(rank+1)).max()<1e-7
    return out


def bounds(E,y):
    # Free cut and source projection, scale determined by source range.
    W=E[:30]
    r=W.shape[1]
    constraints=np.vstack((np.column_stack((-E*y[:,None],y,D)),
                           np.column_stack((np.vstack((W,-W)),np.zeros((60,2))))))
    rhs=np.r_[np.zeros(90),np.full(60,.5)]
    lp=linprog(np.r_[np.zeros(r+1),-1.],A_ub=constraints,b_ub=rhs,
               bounds=(None,None),method='highs-ds',
               options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    assert lp.success,lp.message
    val=-float(lp.fun)
    coef=lp.x[:r]
    obs=E@coef
    shift=.5*(obs[:30].max()+obs[:30].min())
    width=np.ptp(obs[:30])
    cut=lp.x[r]
    if val<=1e-9:
        obs=np.zeros(90)
        cut=0.
    else:
        assert width>.99
        obs=(obs-shift)/width
        cut=(cut-shift)/width
    lower=max(0.,float(np.min((obs-cut)*y/D)))
    m,l,h=np.split(-lp.ineqlin.marginals,[90,120])
    m=np.maximum(m,0.)
    for positive in [False,True]:
        group=(y>0)==positive
        assert m[group].sum()>0.
        m[group]/=m[group].sum()
    m/=m@D
    u=l-h
    target=E.T@(y*m)
    u+=W@np.linalg.solve(W.T@W,target-W.T@u)
    upper=float(abs(u).sum()/2)
    residual=max(abs(m@y),abs(m@D-1),float(abs(W.T@u-target).max()),max(abs(obs[:30]))-.5)
    assert residual<1.e-7 and -1e-8<=upper-lower<=1e-6
    assert abs(lower-val)<1e-6 and abs(upper-val)<1e-6
    return lower,upper,residual,np.r_[obs[:30],cut,m,u]


def decision(lo,hi):
    return (1 if lo>=.40 else 0 if hi<.40 else -1,
            1 if lo>1e-6 else 0 if hi<=1e-6 else -1)


def output(rows,certs,checks):
    assert len(rows)==len(certs)==1152
    with (ROOT/'s98-certs.npz').open('xb') as f:
        np.savez_compressed(f,witness=np.stack(certs))
    put('s98-bounds.csv',table(rows))
    draws=[]
    summary=[]
    status={}
    def pair(group):
        flags=[v for v in group]
        return 0 if 0 in flags else min(flags)
    for a in ARMS:
        index={}
        for p in PANELS:
            by=[]
            for d in range(24):
                group=[v for v in rows if (v['arm'],v['panel'],v['draw'])==(a,p,d)]
                assert len(group)==2
                item=dict(arm=a,panel=p,draw=d,
                          clean=pair(v['clean'] for v in group),separable=pair(v['separable'] for v in group),
                          low=min(v['low'] for v in group),high=min(v['high'] for v in group))
                by.append(item)
                draws.append(item)
            index[p]=by
            ranks=[v['rank'] for v in rows if (v['arm'],v['panel'])==(a,p)]
            summary.append(dict(arm=a,panel=p,minrank=min(ranks),maxrank=max(ranks),interpolating=ranks.count(29),
                clean=sum(v['clean']==1 for v in by),uncertain=sum(v['clean']==-1 for v in by),
                separable=sum(v['separable']==1 for v in by),near_zero=sum(v['separable']==-1 for v in by),
                median_low=float(np.median([v['low'] for v in by])),median_high=float(np.median([v['high'] for v in by])),
                also_G=sum(x['clean']==y['clean']==1 for x,y in zip(index['G'],by))))
        status[a]=[v['clean'] for v in index['G']]
    counts={k:v.count(1) for k,v in status.items()}
    joint={f'{x}{y}':sum((i,j)==(x,y) for i,j in zip(status['H'],status['D'])) for x,y in np.ndindex(2,2)}
    shuffle=next(v['clean'] for v in summary if (v['arm'],v['panel'])==('H','Y'))
    unknown=sum(r['clean']<0 or r['separable']<0 for r in rows)
    gate=dict(complete=not unknown,ambiguous=unknown,counts=counts,cross=joint,shuffled=shuffle,
              feasible=not unknown and min(counts['H'],counts['U'])>=20 and max(counts['T'],shuffle)<=1)
    put('s98-draws.csv',table(draws))
    put('s98-summary.csv',table(summary))
    put('s98-gates.json',encode(gate))
    names=['s98-'+n for n in ['certs.npz','bounds.csv','draws.csv','summary.csv','gates.json']]
    assert all(sha(n)==v for n,v in checks.items())
    put('s98-ledger.json',encode(dict(inputs=checks,outputs={n:sha(n) for n in names})))


def main():
    started=time.process_time()
    checks,meta=validate()
    put('s98-start.json',encode(checks))
    rows=[]
    certs=[]
    with np.load(ROOT/'s96-events.npz',allow_pickle=False) as old,np.load(ROOT/'s97-events.npz',allow_pickle=False) as new:
        for d in range(24):
            fresh=[[record(new,meta[97],d,c,j) for j in (0,1)] for c in range(3)]
            for j in (0,1):
                src=record(old,meta[96],d,0,j)
                assert len(set(src['sign']))==2
                for p in PANELS:
                    records=[src,*fresh['GRF'.index(p) if p!='Y' else 0]]
                    signs=[rec['sign'] for rec in records]
                    if p=='Y':
                        signs=[np.random.default_rng([26123198,d,10*j+i]).permutation(v) for i,v in enumerate(signs)]
                    y=np.concatenate(signs)
                    for a in ARMS:
                        x=np.concatenate([rec[a[0]] for rec in records],axis=1)
                        E=basis(x,len(a)==2)
                        lo,hi,res,cert=bounds(E,y)
                        clean,sep=decision(lo,hi)
                        rows.append(dict(draw=d,source=j,panel=p,arm=a,rank=E.shape[1]-1,
                                         low=lo,high=hi,residual=res,clean=clean,separable=sep))
                        certs.append(cert)
            assert time.process_time()-started<2400
            if d%6==5:
                print('Oracle cases sealed',len(certs),flush=True)
    output(rows,certs,checks)
    print('PASS S98 oracle',sha('s98-ledger.json'),'CPU',round(time.process_time()-started,2))


if __name__=='__main__':
    if sys.argv[1:] or not __debug__:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
