"""Independent S118 audit from seeded paths and ordered lists."""
from pathlib import Path
from collections import defaultdict
from itertools import combinations
from math import factorial
import statistics as st
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old
import s117_verify as ref
N=720


def reconstruct(p,y,ids,c,first):
    items=[]
    for r in range(first,first+24):
        for s in range(30):
            value=y[r,c,s]
            m=abs(value)
            sample=[p[a][ids[r,c],s] for a in 'HBDT']
            sample.append([m,m])
            for cuts in [[1250,3750],[5000/6,2500,25000/6]]:
                level=sum(int(m>=x) for x in cuts)
                sample.append([level,level])
            items.append((m,(r,value>0),s,sample))
    items.sort(key=lambda x:x[0])
    assert len(items)==len(set(row[0] for row in items))==N
    buckets=defaultdict(list)
    for j,item in enumerate(items):
        buckets[item[1]].append((j,item[2]))
    return list(buckets.values()),np.array([row[3] for row in items])


def ranklag(x):
    # Count wins minus losses against all elements, omitting self and ties.
    d=x[...,None]-x[...,None,:]
    r=np.sign(d).sum(-1)
    denom=(r*r).sum(-1)
    assert np.all(denom>0)
    return (30*np.einsum('...i,...i->...',r[...,1:],r[...,:-1])/denom+1)/29


def second(p,ids,y):
    sealed=np.load(P/'s118-lag.npy',allow_pickle=False)
    assert sealed.shape==(5,480) and np.isfinite(sealed).all()
    means=iter(old.get('s118-means.csv'))
    draws=iter(old.get('s118-draws.csv'))
    tests=iter(old.get('s118-contrasts.csv'))
    truth=np.stack([old.generate(26123199,*divmod(j,2)).T for j in range(48)])
    assert abs(truth-y).max()<1.e-8
    results={}
    for i,name in enumerate('HBDUTYM'):
        if i<5:
            raw=p[name]
            assert (raw[~p['keep99']]==0).all()
            l=np.zeros(480)
            l[ids]=ranklag(raw[ids])
            assert abs(l-sealed[i]).max()<1.e-12
            x=l[ids]
        else:
            v=ranklag(truth if i==5 else abs(truth))
            x=np.stack([v,v],axis=-1)
        paired={}
        for c,law in enumerate('GCSI'):
            q=(x[::2,c]+x[1::2,c])/2
            paired[law]=q
            old.verify(next(means),arm=name,law=law,mean0=st.mean(q[:,0]),mean30=st.mean(q[:,1]))
            for d,(u,v) in enumerate(q):
                old.verify(next(draws),arm=name,law=law,draw=d,lag0=u,lag30=v)
        results[name]={}
        for ab in ('GI','CI','SI','GC','GS'):
            q=paired[ab[0]]-paired[ab[1]]
            pos=sum(1 for a,b in q if min(a,b)>1e-12)
            neg=sum(1 for a,b in q if max(a,b)<-1e-12)
            prob=min(1.,2*sum(factorial(24)//(factorial(j)*factorial(24-j))
                               for j in range(25-max(pos,neg)))/2**24)
            u,v=map(st.median,q.T)
            flag=0
            if prob<=1/100:
                if pos>neg and min(u,v)>=.1:
                    flag=1
                if neg>pos and max(u,v)<=-.1:
                    flag=-1
            results[name][ab]=flag
            old.verify(next(tests),arm=name,pair=ab,positive=pos,negative=neg,other=24-pos-neg,
                       p=prob,median0=u,median30=v,flag=flag)
    assert all(next(it,None) is None for it in (means,draws,tests))
    controls=results['Y']['GI']==-1 and set(results['T'].values())=={0}
    yes=controls and results['H']['GI']==-1
    return dict(flags=results,controls=controls,alternation=yes,
                separation=yes and all(results['H'][pair]==-1 for pair in ['GC','GS']))


def verify():
    tic=time.process_time()
    old.check_files()
    lock=old.read('s118-lock.json')
    ledger=old.read('s118-ledger.json')
    assert ledger['lock']==old.sha('s118-lock.json') and lock['lag']==old.sha('s118-lag.npy')
    assert lock['prior']==old.sha('s117-ledger.json') and lock['inputs']==old.sha('s112-lock.json')
    assert lock['eligible']==384 and len(ledger['outputs'])==7
    prior=old.read('s117-ledger.json')
    assert prior['prior']==old.sha('s116-ledger.json')
    for n,h in {**ledger['outputs'],**lock['code'],**lock['source'],**prior['code']}.items():
        assert old.sha(n)==h
    for n in ('s117-summary.csv','s117-gates.json'):
        assert prior['outputs'][n]==old.sha(n)
    for v in (116,115,114):
        rec=old.read('s115-lock.json' if v==115 else f's{v}-ledger.json')
        for n,h in rec['code'].items():
            assert old.sha(n)==h
    part=np.array([(N,N)]+[(j,N) for j in range(1,N)]+list(combinations(range(1,N),2)),dtype=int).T
    dist=ref.exact()
    votes=np.load(P/'s118-votes.npy',allow_pickle=False)
    assert votes.dtype==np.dtype('<u2') and votes.shape==(3,7,2,258841,2)
    panels={}
    table=iter(old.get('s118-transfer.csv'))
    rows=iter(old.get('s118-scan.csv'))
    good=[]
    success=[]
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        y,ids=old.verify_paths(p)
        lag=second(p,ids,y)
        for k,(label,c,first) in enumerate([('I12',3,24),('G12',0,24),('I00',3,0),('G00',0,0)]):
            if k==0:
                arms=old.read('s117-gates.json')['arms']
                details=old.get('s117-summary.csv')
            else:
                buckets,data=reconstruct(p,y,ids,c,first)
                details=[next(rows) for _ in range(42)]
                assert all(r.pop('panel')==label for r in details)
                sub=iter(details)
                arms={a:ref.audit(votes[k-1,i],data[:,i],a,buckets,part,dist,sub)
                      for i,a in enumerate(ref.ARMS)}
                assert next(sub,None) is None
                panels[label]=arms
            flips=sum(int(a*b<0) for path in y[first:first+24,c] for a,b in zip(path,path[1:]))
            good.append(arms['M']['passes'] and not (arms['K']['passes'] or arms['T']['passes']))
            neg=all(r['negative']==r['partitions'] for r in details if r['arm']=='H')
            success.append(good[-1] and neg and arms['H']['passes'])
            extra={a+'_max':arms[a]['max_p'] for a in arms}
            extra.update({a+'_both':arms[a]['both'] for a in arms})
            old.verify(next(table),panel=label,edges=696,flips=flips,controls=str(good[-1]),
                       negative=str(neg),passed=str(success[-1]),**extra)
    assert next(rows,None) is None and next(table,None) is None
    assert old.read('s118-gates.json')==dict(partitions=258841,panels=panels,controls=all(good),
                                             transfer=all(success),temporal=lag,unit_claim=False)
    elapsed=time.process_time()-tic
    assert old.MAXERR<=1.e-8 and elapsed<1000
    print('PASS S118 all',votes.size,'vote counts, 126 extrema, seeded paths, pairwise ranks, 35 contrasts.',
          'Worst',old.MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        verify()
