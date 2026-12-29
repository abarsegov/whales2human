"""Independent checks of S84 on the archived geometry, using original generator parameters."""
from pathlib import Path
import sys,itertools,importlib,csv,math,json,time
from functools import lru_cache
import numpy as np
from scipy.stats import rankdata
from scipy.special import betaincinv
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s84_lock import verify_lock,sha,LOCK


def check_value(observed,expected):
    if isinstance(expected,(int,np.integer)):
        assert int(observed)==int(expected),(observed,expected)
    else:
        assert math.isclose(float(observed),float(expected),rel_tol=1e-11,abs_tol=1e-8),(observed,expected)


@lru_cache(None)
def comb(n):
    return np.array(list(itertools.combinations(range(n),3)),dtype=int).reshape(-1,3)


def geometry(g,order=None):
    v=np.diagonal(g)
    dist=np.triu((v[:,None]+v[None,:])-g-g.T,1)
    dist+=dist.T.copy()
    if order is not None:
        dist=dist[np.ix_(order,order)]
    x,y,z=comb(len(v)).T
    ab,ac,bc=dist[x,y],dist[x,z],dist[y,z]
    top=np.maximum(np.maximum(ab,ac),bc)
    runner=np.maximum(np.minimum(ab,ac),np.minimum(np.maximum(ab,ac),bc))
    valid=top-runner>1e-10
    picked=np.select([~valid,ab==top,ac==top],[-1,z,y],default=x)
    conf=np.zeros(len(x))
    conf[valid]=1_000_000*((top[valid]-runner[valid])/top[valid])
    return picked,np.round(conf).astype(int)


def rows(name):
    with (ROOT/name).open(newline='') as f:
        return list(csv.DictReader(f))


def loadpanel(i,prior):
    params=importlib.import_module(f's{i}_source').parameters
    sort={}
    for d,r in itertools.product(range(24),range(2)):
        t,z,*_=params(d,r)
        sort[d,r]=np.argsort(z[2])
        assert np.array_equal(np.rint(z[2][sort[d,r]]*30),np.arange(-29,30,2))
    labels=json.loads((ROOT/f's{i}-truth.json').read_text())
    with np.load(ROOT/f's{i}-predictions.npz',allow_pickle=False) as f:
        paths,offset,g=f['groups'],f['ptr'],f['g']
    with np.load(ROOT/f's82-local{i}.npz',allow_pickle=False) as f:
        index,old=f['ptr'],f['values']
    with np.load(ROOT/f's84-margin{i}.npz',allow_pickle=False) as f:
        counts,qptr,stored=f['n'],f['ptr'],f['margin']
    assert len(counts)==7*len(paths)==len(qptr)-1
    assert qptr[0]==0 and qptr[-1]==len(stored)
    data={}
    noise={a:0 for a in 'HJDKBUT'}
    for row,path in enumerate(paths):
        meta=labels[path[-1,-1]]
        d,r,c=meta['draw'],meta['receiver'],meta['case']
        for j,a in enumerate('HJDKBUT'):
            slot=7*row+j
            pos=slot*2+1
            size=int(counts[slot])
            g0=g[offset[pos]:offset[pos+1]].reshape(size,size)
            x,q=geometry(g0)
            assert np.array_equal(q,stored[qptr[slot]:qptr[slot+1]])
            assert np.array_equal(x,old[index[pos]:index[pos+1]])
            if c=='Noise':
                noise[a]+=int(size>0)
            elif c in ('Rank','Match','Flat','Burst') and prior[i,a,c,d]:
                assert size==30 and (a,c,d,r) not in data
                data[a,c,d,r]=geometry(g0,sort[d,r])
    return data,noise,len(counts)


def reference(x,q,y,truth):
    n=len(truth)
    weights=(2*rankdata(q)-1-n).astype(np.int64)
    assert weights.sum()==0
    correct=y==truth
    equal=(x==y)&(x!=-1)
    first=x==truth
    outcomes=(correct,equal,correct&first,equal&~correct,np.broadcast_to(first,correct.shape))
    nums=np.array([np.sum(weights*f,axis=1) for f in outcomes])
    counts=np.array([np.sum(f,axis=1) for f in outcomes])
    return nums,counts


@lru_cache(None)
def perm(i,m):
    g=np.random.default_rng([26122984,i,m])
    repeat=np.arange(m)
    return np.stack([g.permutation(repeat) for _ in range(8191)])


def tail(i,x,archive,s):
    n=len(x)
    simulated=np.zeros(8191,np.int64)
    for j,col in enumerate(perm(i,n).T):
        simulated+=x[j,col]
    assert np.array_equal(simulated,archive)
    obs=sum(x[j,j] for j in range(n))
    k=len(simulated)-np.searchsorted(np.sort(simulated),obs)
    p=(k+1)/8192
    upper=1. if k==8191 else betaincinv(k+1,8191-k,.95)
    residual=(n*n*x-n*x.sum(0)-n*x.sum(1)[:,None]+x.sum()).astype(float)
    sd=np.linalg.norm(residual)/(n*n*math.sqrt(n-1))
    passed=bool(p<=.01 and upper<=.01)
    for key,v in dict(tailCount=k,tail=p,upper=upper,trace=obs,expectation=x.sum()/n,sd=sd,tailOK=int(passed)).items():
        check_value(s[key],v)
    return passed


def index(v):
    return int(v['panel']),v['arm'],v['case'],int(v['direction']),v['region']


def inspect(key,s,draws,data,noise,prior,archive):
    i,a,c,r,h=key
    name='_'.join(map(str,key))
    d=[j for j in range(24) if prior[i,a,c,j]]
    m=len(d)
    assert 20<=m<=24 and np.array_equal(archive[name+'_d'],d)
    ids=comb(30)
    mixed=(ids.min(1)<15)&(ids.max(1)>=15)
    keep={'all':np.ones(len(ids),bool),'mixed':mixed,'pure':~mixed}[h]
    n=np.count_nonzero(keep)
    den=math.comb(n,2)
    check_value(s['triples'],n)
    check_value(s['complete'],m)
    check_value(s['noise'],noise[a])
    target=np.array([data[a,c,j,1-r][0][keep] for j in d])
    gains=[]
    totals=[]
    for b,j in enumerate(d):
        x,q=data[a,c,j,r]
        nums,counts=reference(x[keep],q[keep],target,ids[keep,1])
        gains.append(nums)
        totals.append(counts[:,b])
        z=draws.pop((*key,j))
        for l,o in enumerate('ABCWS'):
            check_value(z[o+'count'],counts[l,b])
            check_value(z[o+'gain'],nums[l,b])
            check_value(z[o+'excess'],sum(nums[l,b]-nums[l]))
    gains=np.stack(gains,axis=1)
    assert np.array_equal(gains,archive[name+'_g'])
    off=~np.eye(m,dtype=bool)
    for l,o in enumerate('ABCWS'):
        mat=gains[l]
        diag=mat.diagonal()
        others=mat[off].reshape(m,m-1)
        delta=(m-1)*diag-others.sum(1)
        for k,v in dict(rate=np.sum(np.asarray(totals)[:,l])/(m*n),
                        matched=diag.mean()/den,other=others.mean()/den,
                        excess=delta.mean()/(den*(m-1)),rawN=int((diag/den>=.05).sum()),
                        positiveN=int((delta>0).sum())).items():
            check_value(s[o+k],v)
        if o=='A':
            success={j:bool(e>0) for j,z,e in zip(d,diag,delta) if 20*z>=den}
            extra=(delta>0).sum()>=20 and 20*sum(delta)>=den*m*(m-1)
    if r==0 and h=='all':
        passed=tail(i,gains[0],archive[name+'_t'],s)
        raw=len(success)>=20
        specific=bool(raw and extra and passed)
        check_value(s['rawPass'],int(raw))
        check_value(s['extraPass'],int(specific))
        perfect=(m==24 and noise[a]==0 and np.all(np.array(totals)[:,[0,1,2,4]]==n)
                 and not np.any(gains))
        return bool(perfect),raw,specific,success
    assert all(s[k]=='' for k in ('tailCount','tail','upper','trace','expectation','sd','tailOK','rawPass','extraPass'))


def audit():
    start=time.process_time()
    verify_lock()
    inp=json.loads((ROOT/'s84-ledger.json').read_text())
    assert inp['lock']==sha(LOCK)
    assert len(inp['files'])==4 and all(sha(ROOT/k)==v for k,v in inp['files'].items())
    prior={(int(v['panel']),v['arm'],v['case'],int(v['draw'])):int(v['complete'])
           for v in rows('s82-rows.csv') if (v['method'],v['mode'])==('full','V4')}
    summaries={index(v):v for v in rows('s84-summary.csv')}
    draws={(*index(v),int(v['draw'])):v for v in rows('s84-draws.csv')}
    assert len(draws)==len(rows('s84-draws.csv'))
    assert len(summaries)==len(rows('s84-summary.csv'))==336
    findings={}
    panels=(76,78,79,80)
    slots=0
    with np.load(ROOT/'s84-matrices.npz',allow_pickle=False) as archive:
        assert len(archive.files)==784
        for i in panels:
            data,noise,total=loadpanel(i,prior)
            slots+=total
            for a,c,r in itertools.product('HJDKBUT',('Rank','Match','Flat','Burst'),range(2)):
                for h in (('all','pure','mixed') if c=='Rank' else ('all',)):
                    k=i,a,c,r,h
                    answer=inspect(k,summaries.pop(k),draws,data,noise,prior,archive)
                    if answer is not None:
                        findings[i,a,c]=answer
            print('Panel',i,'verified CPU',round(time.process_time()-start,3),flush=True)
    assert not draws and not summaries and slots==13104
    calib=all(findings[i,'U','Rank'][0] and not any(findings[i,a,'Rank'][1] for a in 'BT') for i in panels)
    expected={'calibration':calib}
    for a in 'HD':
        safe=not any(findings[i,a,c][1] for c in ('Match','Flat','Burst') for i in panels)
        expected[a]={'nullOK':safe,'raw':safe and calib and all(findings[i,a,'Rank'][1] for i in panels),
                     'specific':safe and calib and all(findings[i,a,'Rank'][2] for i in panels)}
    overlap={}
    for i in panels:
        x,y=[findings[i,a,'Rank'][3] for a in 'HD']
        overlap[str(i)]=[sum(j in x and j in y for j in range(24)),
                         sum(x.get(j,False) and y.get(j,False) for j in range(24))]
    expected['overlap']=overlap
    expected['shared']={n:all(expected[a][n] for a in 'HD') and min(z[k] for z in overlap.values())>=20
                        for k,n in enumerate(['raw','specific'])}
    assert expected==json.loads((ROOT/'s84-decisions.json').read_text())
    print('PASS 13104 slots, 336 summaries, 112 reference distributions and gates CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        audit()
