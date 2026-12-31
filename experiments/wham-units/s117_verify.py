"""S117 audit. Local ordered lists, rectangle additions and Pascal probabilities."""
from pathlib import Path
from bisect import bisect_left
from collections import defaultdict
from itertools import combinations
import sys,time
import numpy as np
from scipy.special import bdtr
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as old

N=720
UNIT=2**N
ARMS='HBDTMKV'


def archive():
    old.check_files()
    with np.load(P/'s112-blind.npz',allow_pickle=False) as p:
        y,ids=old.verify_paths(p)
        items=[]
        for r in range(24,48):
            for s in range(30):
                value=y[r,3,s]
                m=abs(value)
                sample=[p[a][ids[r,3],s] for a in 'HBDT']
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


def segments(values,buckets):
    # For a single local insertion starting at the k-th event of a cell,
    # all global L between the preceding position + 1 and that start
    # and all R after the inserted event give the same vote.
    diff=np.zeros((N+1,N+1,2),dtype=np.int32)
    ties=0
    for events in buckets:
        ties+=sum(int(values[i]==values[j]) for (i,_),(j,_) in combinations(events,2))
        low=0
        for start,(high,_) in enumerate(events):
            ordered=[]
            for i,slot in events[start:]:
                key=values[i],slot
                at=bisect_left(ordered,key)
                balance=2*at-len(ordered)
                if balance:
                    col=0 if balance>0 else 1
                    diff[low,i+1,col]+=1
                    diff[high+1,i+1,col]-=1
                ordered.insert(at,key)
            low=high+1
    table=diff.cumsum(0).cumsum(1)
    assert table.min()==0 and table.max()<=N
    return table,ties


def exact():
    count=np.zeros((N+1,N//2+1),dtype=object)
    prob=np.zeros(count.shape)
    pascal=[1]
    for n in range(N+1):
        if n:
            pascal=[1]+[x+y for x,y in zip(pascal,pascal[1:])]+[1]
        cumulative=0
        for k in range(n//2+1):
            cumulative+=pascal[k]
            value=min(UNIT,cumulative*2**(N+1-n))
            count[n,k]=value
            prob[n,k]=value/UNIT
    n,k=np.tril_indices(N+1)
    take=(k*2<=n)&(n>0)
    n,k=n[take],k[take]
    assert abs(prob[n,k]-np.minimum(1.,2*bdtr(k,n,.5))).max()<1.e-8
    return count


def audit(c,data,arm,buckets,part,likelihood,rows):
    left,right=part
    passes=[]
    signs=[]
    largest=0
    for j in range(2):
        sums,ties=segments(data[:,j],buckets)
        check=sums[0,left]+sums[left,right]+sums[right,N]
        assert np.array_equal(c[j],check)
        sample=check.sum(1)
        assert sample.min()>=288
        small=np.minimum(check[:,0],check[:,1])
        prob=likelihood[sample,small]
        assert min(prob)>0
        largest=max(largest,max(prob))
        ok=prob<=(UNIT//80)
        passes.append(ok)
        d=check[:,0]-check[:,1]
        signs.append(np.sign(d))
        for k,cut in enumerate([slice(0,1),slice(1,N),slice(N,len(left))]):
            dd=d[cut]
            probs=prob[cut]
            high=max(probs)
            idx=cut.start+int(np.flatnonzero(probs==high)[0])
            old.verify(next(rows),arm=arm,placement=j,cuts=k,partitions=len(dd),tied_score_pairs=ties,
                       min_votes=int(min(sample[cut])),max_votes=int(max(sample[cut])),
                       positive=int((dd>0).sum()),negative=int((dd<0).sum()),zero=int((dd==0).sum()),
                       above=int((~ok[cut]).sum()),max_p=high/UNIT,at_index=idx,
                       left=None if k==0 else int(left[idx]),right=int(right[idx]) if k==2 else None,
                       wins=int(check[idx,0]),losses=int(check[idx,1]))
    aligned=signs[0]*signs[1]>0
    together=int(np.count_nonzero(aligned&passes[0]&passes[1]))
    consistent=bool(np.min(signs)>0 or np.max(signs)<0)
    return dict(both=together,same_sign=consistent,max_p=largest/UNIT,
                passes=bool(consistent and largest*80<=UNIT))


def main():
    tic=time.process_time()
    ledger=old.read('s117-ledger.json')
    assert ledger['prior']==old.sha('s116-ledger.json')
    assert len(ledger['code'])==len(ledger['outputs'])==3
    for n,h in {**ledger['code'],**ledger['outputs']}.items():
        assert old.sha(n)==h
    for version in (116,115,114):
        record=old.read('s115-lock.json' if version==115 else f's{version}-ledger.json')
        for n,h in record['code'].items():
            assert old.sha(n)==h
    buckets,data=archive()
    part=np.array([(N,N)]+[(j,N) for j in range(1,N)]+list(combinations(range(1,N),2)),dtype=int).T
    assert part.shape==(2,258841)
    dist=exact()
    stored=np.load(P/'s117-votes.npy',allow_pickle=False)
    assert stored.dtype==np.dtype('<u2') and stored.shape==(7,2,258841,2)
    rows=iter(old.get('s117-summary.csv'))
    arms={}
    for i,arm in enumerate(ARMS):
        arms[arm]=audit(stored[i],data[:,i],arm,buckets,part,dist,rows)
    assert next(rows,None) is None
    assert arms['M']['passes'] and not arms['K']['passes'] and not arms['T']['passes']
    assert old.read('s117-gates.json')==dict(partitions=258841,arms=arms,controls=True,
                                            reject_two_common_cuts=arms['H']['passes'],unit_claim=False)
    elapsed=time.process_time()-tic
    assert old.MAXERR<=1.e-8 and elapsed<1000
    print('PASS S117 all',stored.size,'vote counts, 42 witnesses, Pascal and binomial CDFs and gates.',
          'Worst',old.MAXERR,'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
