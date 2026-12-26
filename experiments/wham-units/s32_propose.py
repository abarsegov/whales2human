"""S32. Single-record product rule search without any source timing information."""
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
from s32_select import ARMS,VIEWS,TRACKS,LOCK,sha,code
PROP=ROOT/'s32-proposals.csv'
PROPOSED=ROOT/'s32-proposed.json'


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


def choose(signs):
    x=np.asarray(signs,dtype=np.int64)
    options=[]
    for k in (2,3,4):
        for a in range(k):
            n=(len(x)-a)//k
            if n<6:
                continue
            block=x[a:a+n*k].reshape(n,k).prod(1)
            pos=int(np.sum(block>0))
            q=1 if 2*pos>=n else -1
            e=min(pos,n-pos)
            options.append((tail(n,e),k,a,q,n,e))
    b,k,a,q,n,e=min(options,default=(Fraction(1),0,0,0,0,0))
    return dict(k=k,a=a,q=q,n=n,e=e,b=float(b),call=int(9*b<=Fraction(1,20)))


def toy():
    for n in range(6,13):
        outcomes=[min(s.count(1),s.count(-1)) for s in product((-1,1),repeat=n)]
        for e in range(n//2+1):
            assert tail(n,e)==Fraction(sum(x<=e for x in outcomes),len(outcomes))
    assert choose([])['k']==0 and choose([1]*11)['k']==0
    assert choose([1]*16)['call']==0 and choose([1]*18)['call']==1
    r=choose([1,-1]*12)
    assert (r['k'],r['a'],r['q'],r['n'],r['call'])==(2,0,-1,12,1)
    base=[[1,1,1],[-1,-1,1],[-1,1,-1],[1,-1,-1]]
    for off in range(3):
        for orientation in (-1,1):
            sequence=[1]*off+list(np.ravel(base*4)*orientation)
            rule=choose(sequence)
            assert (rule['k'],rule['a'],rule['q'],rule['call'])==(3,off,orientation,1),rule
    print('Exact tails by enumeration, tie order, offsets, orientations and empty streams passed')


def main():
    start=time.process_time()
    lock=json.loads(LOCK.read_text())
    assert sha(TRACKS)==lock['predictions'] and code('s32_select.py')==lock['script']
    with np.load(TRACKS,allow_pickle=False) as z:
        keys=list(zip(z['draw'],z['case'],z['view']))
        scores=z['pred'][:,:,:,1]
        masks=z['keep'].astype(bool)
        assert tuple(z['arms'])==ARMS
    rows=[]
    for i,(d,c,v) in enumerate(keys):
        for a,arm in enumerate(ARMS):
            s=np.where(scores[i,a,masks[i,a]]>=0,1,-1)
            rows.append(dict(draw=d,case=c,arm=arm,view=v,**choose(s)))
    assert len(rows)==3072
    save(PROP,rows)
    with PROPOSED.open('x') as f:
        json.dump(dict(lock=sha(LOCK),proposals=sha(PROP),code=code('s32_propose.py'),
                       cpu=time.process_time()-start),f,indent=2)
    print('Sealed 3072 searches',sha(PROPOSED))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    if sys.argv[1:]==['toy']:
        toy()
    else:
        assert len(sys.argv)==1
        main()
