"""S34. Exact transition-conditional and fair-sign searches on the same peaks."""
import csv
import json
import math
import sys
import time
from fractions import Fraction
from itertools import product
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s34_select import ARMS,VIEWS,WINDOWS,spans,TRACKS,LOCK,sha,code
PROP=ROOT/'s34-proposals.csv'
PROPOSED=ROOT/'s34-proposed.json'


def save(path,rows):
    with path.open('x',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read(path):
    with path.open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f))


def tail(n,e):
    return min(Fraction(1),Fraction(sum(math.comb(n,t) for t in range(e+1)),2**(n-1)))


RULES=('Fair','Conditional')
CANDIDATES=[(k,a) for k in (2,3,4) for a in range(k)]


def compositions(n,r):
    if r==0:
        return int(n==0)
    return math.comb(n-1,r-1) if n>=r else 0


class CountTable:
    """First sign normalized to +. Maintain unfinished parity and completed products."""
    def __init__(self,k,a):
        self.k,self.a=k,a
        self.length=1
        # Last sign bit, partial block parity, negatives, switches, negative complete blocks.
        self.state=np.zeros((2,2,1,1,1),dtype=np.int64)
        self.state[0,0,0,0,0]=1
        self.counts={}

    def advance(self):
        j=self.length
        end=j>=self.a and (j-self.a+1)%self.k==0
        size=self.state.shape[-1]+int(end)
        new=np.zeros((2,2,j+1,j+1,size),dtype=np.int64 if j<63 else object)
        for last,parity,bit in product((0,1),repeat=3):
            flip=last^bit
            now=(parity^bit) if j>=self.a else 0
            neg=now if end else 0
            target=new[bit,0 if end else now,bit:bit+j,flip:flip+j,neg:neg+self.state.shape[-1]]
            target+=self.state[last,parity]
        self.length=j+1
        self.state=new
        if size>=7:
            ways=new.sum((0,1))
            assert int(ways.sum())==(1<<j)
            self.counts={j+1:ways}  # Calls are sorted by length to bound memory.

    def count(self,L,m,t,e):
        assert self.length<=L
        while self.length<L:
            self.advance()
        arr=self.counts[L][m,t]
        n=len(arr)-1
        assert 0<=e<=n//2 and n==(L-self.a)//self.k
        den=int(arr.sum())
        return (den if 2*e==n else int(arr[:e+1].sum())+int(arr[n-e:].sum())),den


TABLES={(k,a):CountTable(k,a) for k,a in CANDIDATES}


def choose(signs):
    x=np.asarray(signs,dtype=np.int64)
    L=len(x)
    if L:
        m=int(np.sum(x!=x[0]))
        t=int(np.count_nonzero(np.diff(x)))
        den=compositions(L-m,(t+2)//2)*compositions(m,(t+1)//2)
    else:
        den=1
    assert den>0
    numbers=[]
    candidates=[]
    for k,a in CANDIDATES:
        n=(L-a)//k
        if n<6:
            numbers.append('-')
            continue
        pos=int(np.sum(x[a:a+n*k].reshape(n,k).prod(1)>0))
        e=min(pos,n-pos)
        q=1 if pos*2>=n else -1
        num,total=TABLES[k,a].count(L,m,t,e)
        assert den==total and 0<num<=total
        numbers.append(str(num))
        candidates.append(((tail(n,e),Fraction(num,total)),k,a,q,n,e))
    for j,rule in enumerate(RULES):
        b,k,a,q,n,e=min(((scores[j],*rest) for scores,*rest in candidates),
                        default=(Fraction(1),0,0,0,0,0))
        yield dict(rule=rule,k=k,a=a,q=q,n=n,e=e,b=float(b),call=int(180*b<=1),
                   paths=den,counts=' '.join(numbers))


def toy():
    from collections import Counter
    # Short lists have few blocks. Include all offsets for lengths 2, 3 and 4.
    for L in (9,10,11,12,13,14):
        for k,a in CANDIDATES:
            n=(L-a)//k
            if n<1:
                continue
            table=CountTable(k,a)
            for _ in range(L-1):
                table.advance()
            observed=Counter()
            for rest in product((0,1),repeat=L-1):
                path=(0,)+rest
                t=sum(s!=v for s,v in zip(path,path[1:]))
                b=sum(sum(path[y:y+k])%2 for y in range(a,L-k+1,k))
                observed[sum(rest),t,b]+=1
            ways=table.state.sum((0,1))
            assert sum(observed.values())==int(ways.sum())==2**(L-1)
            assert all(int(ways[key])==val for key,val in observed.items())
            if n>=6:
                for m,t,b in observed:
                    e=min(b,n-b)
                    v,d=table.count(L,m,t,e)
                    assert v==sum(observed[m,t,j] for j in range(n+1) if min(j,n-j)<=e)
                    assert d==compositions(L-m,(t+2)//2)*compositions(m,(t+1)//2)
    for s in ([],[1]*10,[1]*34,[1,-1]*17):
        fair,cond=choose(s)
        assert cond['b']==1 and not cond['call'] and cond['paths']==1
        assert fair['call']==int(len(s)>17)
    base=[1,1,1,-1,-1,1,-1,1,-1,1,-1,-1]*4
    for off in range(3):
        for q in (1,-1):
            for r in choose([1]*off+[q*x for x in base]):
                assert (r['k'],r['a'],r['q'],r['call'])==(3,off,q,1)
    # The total number of paths is now larger than 2**64.
    x=list(np.random.default_rng(34).choice([-1,1],size=71))
    x=np.array(x)
    m=int(np.sum(x!=x[0]))
    t=int(np.sum(x[:-1]!=x[1:]))
    fair,cond=choose(x)
    from s34_exact_check import tables
    other=tables(71)
    for (k,a),u in zip(CANDIDATES,cond['counts'].split()):
        products=[math.prod(x[b:b+k]) for b in range(a,len(x)-k+1,k)]
        e=min(products.count(1),products.count(-1))
        assert other(len(x),m,t,k,a,e)==(int(u),cond['paths'])
    print('Short enumeration, degenerate lists, orientations and all nine 71-sign counts passed')


def main():
    start=time.process_time()
    lock=json.loads(LOCK.read_text())
    assert sha(TRACKS)==lock['predictions'] and code('s34_select.py')==lock['script']
    with np.load(TRACKS,allow_pickle=False) as z:
        keys=list(zip(z['draw'],z['case'],z['view']))
        scores=z['pred'][:,:,:,1]
        masks=z['keep'].astype(bool)
        assert tuple(z['arms'])==ARMS
    tasks=[]
    for i,(d,c,v) in enumerate(keys):
        for a,arm in enumerate(ARMS):
            cuts=spans(VIEWS.index(v))
            lists=[np.where(scores[i,a,h][masks[i,a,h]]>=0,1,-1) for h in cuts]
            assert np.array_equal(np.concatenate(lists[:2]),lists[-1])
            for w,x in zip(WINDOWS,lists):
                tasks.append((dict(draw=d,case=c,arm=arm,view=v,window=w),x))
    rows=[]
    for meta,s in sorted(tasks,key=lambda x:len(x[1])):
        for r in choose(s):
            rows.append(dict(**meta,**r))
    assert len(rows)==20736
    save(PROP,rows)
    with PROPOSED.open('x') as f:
        json.dump(dict(lock=sha(LOCK),proposals=sha(PROP),code=code('s34_propose.py'),
                       cpu=time.process_time()-start),f,indent=2)
    print('Sealed 20736 searches',sha(PROPOSED))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if sys.argv[1:]==['toy']:
        toy()
    else:
        assert len(sys.argv)==1
        main()
