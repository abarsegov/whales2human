"""S117. An exact sign test over every common partition into up to three levels."""
from pathlib import Path
from math import comb
import io,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import digest,read,output,encode,tab
from s116_score import inputs

ARMS='HBDTMKV'
CODE=('s117-plan.md','s117_score.py','s117_examples.py')
PIN='567040dd447ff380926cdc9efc9490de95b00b616613a21d567aab0160e9e8c7'


def source():
    assert digest('s116-ledger.json')==PIN
    prior=read('s116-ledger.json')
    for name,h in prior['code'].items():
        assert digest(name)==h
    assert digest('s115-ledger.json')==prior['prior']
    raw,y=inputs()
    m=abs(y).ravel()
    order=np.argsort(m)
    assert len(order)==720 and (np.diff(m[order])>0).all() and (m>0).all()
    group=2*(order//30)+(y.ravel()[order]>0).astype(int)
    slot=order%30
    a=[raw[name][24:].reshape(720,2) for name in 'HBDT']
    for v in (m,np.digitize(m,[1250.,3750.]),np.digitize(m,[5000/6,2500,25000/6])):
        a.append(np.repeat(v[:,None],2,axis=1))
    scores=np.stack(a)[:,order,:]
    assert np.isfinite(scores).all()
    return scores,group,slot


def cuts(n):
    a,b=np.triu_indices(n-1,1)
    left=np.r_[n,np.arange(1,n),a+1]
    right=np.r_[np.full(n,n),b+1]
    assert len(left)==1+(n-1)+comb(n-1,2)
    return left,right


def votes(values,group,slot,partition):
    # Rows and columns are already in strictly ascending magnitude order.
    n=len(values)
    assert n<=720
    left,right=partition
    eligible=np.tril(group[:,None]==group[None,:],-1)
    tied=values[:,None]==values[None,:]
    higher=(values[:,None]>values[None,:])|(tied & (slot[:,None]>slot[None,:]))
    delta=np.where(eligible,np.where(higher,1,-1),0)
    # For each possible left endpoint L, sum comparisons with L <= j < i.
    net=np.cumsum(delta[:,::-1],axis=1,dtype=np.int16)[:,::-1]
    totals=np.empty((len(left),2),np.int16)
    for column,condition in enumerate((net>0,net<0)):
        # Prefix over events i gives counts for any interval [L,R).
        table=np.zeros((n+1,n+1),np.int16)
        table[:n,1:]=np.cumsum(condition.T,axis=1,dtype=np.int16)
        totals[:,column]=table[0,left]+table[left,right]+table[right,n]
    return totals,int((eligible&tied).sum())


def tails(n):
    # Store exact tail probabilities as integer multiples of 2^-n.
    dyadic=[]
    den=1<<n
    for size in range(n+1):
        level=[]
        total=0
        for k in range(size//2+1):
            total+=comb(size,k)
            level.append(min(den,total<<(n-size+1)))
        dyadic.append(level)
    distinct=sorted(set(v for a in dyadic for v in a))
    idx={v:i for i,v in enumerate(distinct)}
    table=np.full((n+1,n//2+1),-1,np.int32)
    for i,a in enumerate(dyadic):
        table[i,:len(a)]=[idx[v] for v in a]
    limit=max(i for i,v in enumerate(distinct) if 80*v<=den) if n>=8 else -1
    return table,distinct,limit


def analyze(a,scores,group,slot,part,dist):
    n=len(group)
    left,right=part
    indices,weights,limit=dist
    counts=[]
    rows=[]
    codes=[]
    direction=[]
    for placement in range(2):
        v,tied=votes(scores[:,placement],group,slot,part)
        counts.append(v)
        size=v.sum(1)
        smaller=v.min(1)
        assert size.min()>=288 and size.max()<=n
        code=indices[size,smaller]
        assert code.min()>=0
        codes.append(code)
        dr=np.sign(v[:,0]-v[:,1])
        direction.append(dr)
        for k,(start,end) in enumerate(((0,1),(1,n),(n,len(left)))):
            sub=code[start:end]
            j=start+int(sub.argmax())
            num=weights[code[j]]
            s=dr[start:end]
            rows.append(dict(arm=a,placement=placement,cuts=k,partitions=end-start,tied_score_pairs=tied,
                             min_votes=int(size[start:end].min()),max_votes=int(size[start:end].max()),
                             positive=int((s>0).sum()),negative=int((s<0).sum()),zero=int((s==0).sum()),
                             above=int((sub>limit).sum()),max_p=num/(1<<n),at_index=j,
                             left=int(left[j]) if k else None,right=int(right[j]) if k==2 else None,
                             wins=int(v[j,0]),losses=int(v[j,1])))
    aligned=(direction[0]==direction[1])&(direction[0]!=0)
    both=aligned&(codes[0]<=limit)&(codes[1]<=limit)
    same=bool(aligned.all() and (direction[0]==direction[0][0]).all())
    status=dict(both=int(both.sum()),same_sign=same,max_p=max(r['max_p'] for r in rows),
                passes=bool(both.all() and same))
    return rows,status,np.stack(counts)


def main(check):
    start=time.process_time()
    scores,group,slot=source()
    n=len(group)
    part=cuts(n)
    assert len(part[0])==258841
    dist=tails(n)
    rows=[]
    data=[]
    arms={}
    for a,x in zip(ARMS,scores):
        info,arms[a],values=analyze(a,x,group,slot,part,dist)
        rows.extend(info)
        data.append(values)
    controls=arms['M']['passes'] and not arms['K']['passes'] and not arms['T']['passes']
    verdict=dict(partitions=len(part[0]),arms=arms,controls=controls,
                 reject_two_common_cuts=controls and arms['H']['passes'],unit_claim=False)
    buffer=io.BytesIO()
    np.save(buffer,np.asarray(data,dtype='<u2'),allow_pickle=False)
    files={'s117-summary.csv':tab(rows),'s117-gates.json':encode(verdict),'s117-votes.npy':buffer.getvalue()}
    for name,b in files.items():
        output(name,b,check)
    ledger=dict(prior=PIN,code={n:digest(n) for n in CODE},outputs={n:digest(n) for n in files})
    output('s117-ledger.json',encode(ledger),check)
    elapsed=time.process_time()-start
    assert controls and elapsed<1000
    print('PASS S117 exact partition scan',digest('s117-ledger.json'),'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        main('--check' in sys.argv)
