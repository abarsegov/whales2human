"""S84. Margin forecasts and target-recording exchanges at the same signed delays."""
from pathlib import Path
import sys,csv,itertools,json,time
from functools import lru_cache
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s84_lock import ROOT,LOCK,PINS,sha,verify_lock,path,local,marginfile,triples
ARMS='HJDKBUT'
MODES=('K4','V4')
CASES=('Rank','Match','Flat','Burst')
OUT='ABCWS'
TRI=triples(30)
GRID=np.arange(-29,30,2)
PURE=(TRI[:,0]>=15)|(TRI[:,2]<15)
assert PURE.sum()==910
LOOK=np.full((30,30,30),-1,np.int32)
LOOK[tuple(TRI.T)]=np.arange(4060)
SEEDS={76:26122776,78:26122778,79:26122879,80:26122880}
RESULT=ROOT/'s84-summary.csv'
DRAWS=ROOT/'s84-draws.csv'
MATRICES=ROOT/'s84-matrices.npz'
DECISIONS=ROOT/'s84-decisions.json'
BOOK=ROOT/'s84-ledger.json'


def prior_rows():
    ledger=json.loads((ROOT/'s82-ledger.json').read_text())
    f=ROOT/'s82-rows.csv'
    assert ledger['files'][f.name]==sha(f)
    with f.open(newline='') as stream:
        rows={(int(v['panel']),v['arm'],v['case'],int(v['draw'])):v for v in csv.DictReader(stream)
              if v['method']=='full' and v['mode']=='V4'}
    assert len(rows)==3360
    return rows


def parameters(i,d,r):
    def stream(s):
        return np.random.default_rng([SEEDS[i],d,s])
    g=stream(100*r)
    t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    s=stream(1).permutation(np.repeat([-1,1],15))
    y=np.empty(30)
    for k in (-1,1):
        y[s==k]=k*stream(4+k).permutation(np.arange(1,30,2))/30
    ids=stream(20).permutation(30) if r else np.arange(30)
    return t,ids,y[ids]


def records(i,n):
    ledger=json.loads(path(i,'ledger.json').read_text())
    assert sha(path(i,'records.csv'))==ledger['files'][path(i,'records.csv').name]
    out={}
    with path(i,'records.csv').open(newline='') as f:
        for v in csv.DictReader(f):
            for m in (MODES if i==76 else [v['mode']]):
                k=int(v['draw']),v['case'],int(v['receiver']),v['arm'],m
                assert k not in out
                out[k]=v
    assert len(out)==14*n
    return out


def metadata(i,groups,schedules):
    truth=path(i,'truth.json')
    assert sha(truth)==json.loads(path(i,'seal.json').read_text())['truth']
    meta=json.loads(truth.read_text())
    assert len(meta)==12*len(groups)
    ref={}
    for d,r in itertools.product(range(24),range(2)):
        t,ids,y=parameters(i,d,r)
        assert tuple(t) not in schedules
        schedules.add(tuple(t))
        ref[d,r]=t,ids,y
    out={}
    for j,group in enumerate(groups):
        v=meta[group[0,0]]
        d,c,r=v['draw'],v['case'],v['receiver']
        for ph,b in np.ndindex(3,4):
            w=int(group[ph,b])
            assert meta[w]==dict(v,row=w,shift=64*b,phase=ph)
        t,ids,y=ref[d,r]
        if c!='Noise':
            assert v['identity']==ids.tolist() and v['samples']==t.tolist()
        else:
            assert not v['identity'] and not v['samples']
        if c=='Match':
            assert np.array_equal(v['labels'],np.sign(y))
        assert (d,c,r) not in out
        out[d,c,r]=j,ids,y
    assert len(out)==len(groups)
    return out



def order_by(x,w,permutation):
    loc=LOOK[tuple(np.sort(permutation[TRI],axis=1).T)]
    assert np.array_equal(np.sort(loc),np.arange(4060))
    p=np.empty_like(x)
    q=np.empty_like(w)
    p[loc]=np.where(x<0,-1,permutation[x])
    q[loc]=w
    return p,q


def midweight(margin):
    order=np.sort(margin)
    return np.searchsorted(order,margin)+np.searchsorted(order,margin,side='right')-len(order)


def matrices(p,q,target):
    assert p.shape==q.shape and p.shape[1]==2
    m,_,n=p.shape
    assert 20<=m<=24 and n==len(target)
    w=np.array([midweight(v) for v in q[:,0]],np.float64)
    assert np.all(w.sum(1)==0)
    source=p[:,0]
    dest=p[:,1]
    first=source==target
    second=dest==target
    # Rows are sources. Columns are targets. Products are exact integers below 2**53.
    a=w@second.T
    c=(w*first)@second.T
    s=np.repeat(np.sum(w*first,axis=1)[:,None],m,axis=1)
    b=np.stack([((source==y)&(y>=0))*w for y in dest],axis=1).sum(axis=2)
    same=(source==dest)&(source>=0)
    good=first&second
    rates=np.stack([v.sum(axis=1) for v in (second,same,good,same&~good,first)])
    out=np.stack([a,b,c,b-c,s]).astype(np.int64)
    assert out.shape==(5,m,m) and np.all(out[-1]==out[-1,:,:1])
    return out,rates


def panel_data(i,old,schedules):
    n=PINS[i][0]*48
    rec=records(i,n)
    with np.load(path(i,'predictions.npz'),allow_pickle=False) as f:
        groups=f['groups']
    meta=metadata(i,groups,schedules)
    with np.load(marginfile(i),allow_pickle=False) as f:
        sizes,scores,t=(f[k] for k in ('n','margin','ptr'))
    with np.load(local(i),allow_pickle=False) as f:
        p,answers,cp=(f[k] for k in ('ptr','values','cp'))
    arrays={}
    noise={}
    for a,c in itertools.product(ARMS,CASES+('Noise',)):
        data=[]
        for d in range(24):
            ref=old[i,a,c,d]
            avail=0
            rr=[]
            for r in range(2):
                j,ids,y=meta[d,c,r]
                record=rec[d,c,r,a,'V4']
                h=7*j+ARMS.index(a)
                k=2*h+1
                use=int(sizes[h]>0)
                suffix='V4' if i==76 else ''
                assert use==int(record['available'+suffix])
                avail+=use
                if not int(record['valid'+suffix]) or cp[k+1]-cp[k]!=30:
                    continue
                assert sizes[h]==30
                x=answers[p[k]:p[k+1]]
                w=scores[t[h]:t[h+1]]
                assert x.shape==w.shape==(4060,)
                ranks=np.argsort(np.argsort(y))
                assert np.array_equal(GRID[ranks],np.rint(30*y).astype(int))
                canonical=order_by(x,w,ranks)
                by_id=order_by(x,w,ids)
                assert np.array_equal(ranks,np.argsort(np.argsort(parameters(i,d,0)[2]))[ids])
                rr.append((canonical,by_id))
            assert int(ref['available'])==avail and int(ref['complete'])==int(len(rr)==2)
            if c=='Noise':
                noise[a]=noise.get(a,0)+avail
                continue
            if len(rr)<2:
                continue
            pp,qq=[np.stack([v[0][k] for v in rr]) for k in range(2)]
            pi,qi=[np.stack([v[1][k] for v in rr]) for k in range(2)]
            u=parameters(i,d,0)[2]
            mid=TRI[np.arange(len(TRI)),np.argsort(u[TRI],axis=1)[:,1]]
            for p0,q0,target in ((pp,qq,TRI[:,1]),(pi,qi,mid)):
                ok=p0==target
                matched=(p0[0]==p0[1])&(p0[0]>=0)
                g=[]
                for r in (0,1):
                    g.append([int(midweight(q0[r])@v.astype(np.int64)) for v in
                              (ok[1-r],matched,ok[1-r]&ok[r],matched&~ok[r],ok[r])])
                if target is mid:
                    assert g==expected
                else:
                    expected=g
                    assert float(ref['total'])==ok.sum()/2 and int(ref['agree'])==matched.sum()
                    assert float(ref['pure'])==ok[:,PURE].sum()/2 and float(ref['mixed'])==ok[:,~PURE].sum()/2
                    assert float(ref['ties'])==(p0<0).sum()/2
            data.append((d,pp,qq,expected))
        if c!='Noise':
            arrays[a,c]=tuple(np.stack(v) for v in zip(*data))
    return arrays,noise


@lru_cache(None)
def permutations(i,m):
    rng=np.random.Generator(np.random.PCG64([26122984,i,m]))
    return np.array([rng.permutation(m) for _ in range(8191)])


def randomization(i,x):
    n=len(x)
    u=x.astype(float)
    residual=u-u.mean(0)-u.mean(1)[:,None]+u.mean()
    sd=float(np.sqrt(np.sum(residual**2)/(n-1)))
    traces=x[np.arange(n),permutations(i,n)].sum(1)
    k=int((traces>=np.trace(x)).sum())
    upper=1. if k==8191 else float(beta.ppf(.95,k+1,8191-k))
    return traces,dict(tailCount=k,tail=(k+1)/8192,upper=upper,tailOK=int(k+1<=81 and upper<=.01),
                       trace=int(np.trace(x)),expectation=float(u.sum()/n),sd=sd)


def describe(i,a,c,direction,region,d,p,q,baseline,f):
    key=dict(panel=i,arm=a,case=c,direction=direction,region=region)
    m=len(d)
    n=int(f.sum())
    den=n*(n-1)//2
    perm=[direction,1-direction]
    cube,counts=matrices(p[:,perm][:,:,f],q[:,perm][:,:,f],TRI[f,1])
    diag=cube.diagonal(axis1=1,axis2=2)
    if region=='all':
        assert np.array_equal(diag.T,baseline[:,direction])
    excess=diag*m-cube.sum(axis=2)
    assert not excess[4].any()
    rows=[dict(**key,draw=int(j)) for j in d]
    totals=dict(**key,complete=m,triples=n)
    for j,out in enumerate(OUT):
        x=diag[j]
        e=excess[j]
        totals[out+'rate']=float(counts[j].mean()/n)
        totals[out+'matched']=float(x.mean()/den)
        totals[out+'other']=float((cube[j].sum()-x.sum())/(m*(m-1)*den))
        totals[out+'excess']=float(e.mean()/((m-1)*den))
        totals[out+'rawN']=int((20*x>=den).sum())
        totals[out+'positiveN']=int((e>0).sum())
        for b,v in enumerate(rows):
            v[out+'count']=int(counts[j,b])
            v[out+'gain']=int(x[b])
            v[out+'excess']=int(e[b])
    totals.update(noise=0)
    codes={'g':cube,'d':d}
    if direction==0 and region=='all':
        codes['t'],extra=randomization(i,cube[0])
        totals.update(extra)
        totals['rawPass']=int(totals['ArawN']>=20)
        totals['extraPass']=int(totals['rawPass'] and totals['ApositiveN']>=20 and
                                20*int(excess[0].sum())>=m*(m-1)*den and totals['tailOK'])
    return totals,rows,codes


def decide(summaries,draws):
    main={(v['panel'],v['arm'],v['case']):v for v in summaries if v['direction']==0 and v['region']=='all'}
    assert len(main)==112
    ctrl=True
    for i in PINS:
        u=main[i,'U','Rank']
        ctrl=ctrl and u['complete']==24 and u['noise']==0 and all(u[k+'rate']==1 and u[k+'matched']==0 for k in 'ABCS')
        for a in 'BT':
            b=main[i,a,'Rank']
            ctrl=ctrl and b['complete']>=20 and not b['rawPass']
    report=dict(calibration=ctrl)
    for a in 'HD':
        ok=all(main[i,a,c]['complete']>=20 and not main[i,a,c]['rawPass'] for i in PINS for c in CASES[1:])
        raw=ctrl and ok and all(main[i,a,'Rank']['rawPass'] for i in PINS)
        specific=raw and all(main[i,a,'Rank']['extraPass'] for i in PINS)
        report[a]=dict(nullOK=ok,raw=raw,specific=specific)
    both={}
    for i in PINS:
        yes=[]
        for a in 'HD':
            sub=[v for v in draws if v['direction']==0 and v['region']=='all' and v['case']=='Rank' and v['arm']==a and v['panel']==i]
            yes.append({v['draw']:v['Aexcess']>0 for v in sub if 20*v['Again']>=4060*4059//2})
        common=set(yes[0])&set(yes[1])
        both[str(i)]=[len(common),sum(all(x[j] for x in yes) for j in common)]
    report['overlap']=both
    report['shared']={k:report['H'][k] and report['D'][k] and all(x[j]>=20 for x in both.values())
                      for j,k in enumerate(('raw','specific'))}
    return report



def tables(f,rows,check):
    if check:
        with f.open(newline='') as stream:
            assert list(csv.DictReader(stream))==[{k:str(v.get(k,'')) for k in rows[0]} for v in rows]
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


def writejson(f,data,check):
    if check:
        assert json.loads(f.read_text())==data
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            json.dump(data,stream,indent=2,allow_nan=False)


def evaluate(check):
    start=time.process_time()
    verify_lock()
    products=(DRAWS,RESULT,MATRICES,DECISIONS)
    if not check:
        assert not any(f.exists() for f in (*products,BOOK))
    old=prior_rows()
    schedules=set()
    summary,draws,exchanges=[],[],{}
    for i in PINS:
        arrays,noise=panel_data(i,old,schedules)
        for (a,c),(d,p,q,baseline) in arrays.items():
            regions={'all':np.ones(len(TRI),bool)}
            if c=='Rank':
                regions.update(pure=PURE,mixed=~PURE)
            for direction,(region,mask) in itertools.product((0,1),regions.items()):
                s,rows,codes=describe(i,a,c,direction,region,d,p,q,baseline,mask)
                s['noise']=noise[a]
                summary.append(s)
                draws.extend(rows)
                for k,v in codes.items():
                    exchanges[f'{i}_{a}_{c}_{direction}_{region}_{k}']=v
        print('Panel',i,'CPU',round(time.process_time()-start,3),flush=True)
    assert len(summary)==336 and len(schedules)==192 and len(exchanges)==784
    gates=decide(summary,draws)
    tables(DRAWS,draws,check)
    tables(RESULT,summary,check)
    writejson(DECISIONS,gates,check)
    if check:
        with np.load(MATRICES,allow_pickle=False) as z:
            assert set(z.files)==set(exchanges) and all(np.array_equal(z[k],v) for k,v in exchanges.items())
    else:
        with MATRICES.open('xb') as stream:
            np.savez_compressed(stream,**exchanges)
    writejson(BOOK,dict(lock=sha(LOCK),files={p.name:sha(p) for p in products}),check)
    print('PASS',len(draws),'draw rows',sha(BOOK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        evaluate(bool(sys.argv[1:]))
