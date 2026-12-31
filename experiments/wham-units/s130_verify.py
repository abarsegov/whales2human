"""S130 audit. Reconstruct paths and score ranks without importing S130 scoring code."""
from pathlib import Path
from bisect import bisect_left,bisect_right
from fractions import Fraction as F
from statistics import mean
from itertools import combinations
from collections import Counter
from math import factorial
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s112_verify as old

P=Path(__file__).resolve().parent
EDGES=[125,250,1000,3000,5000]
ORDER='HVUDTRYQ'
INPUT='572babb784eed8d510a6497cdf98c3c80ed66b296e9b2e66320059146ba41265'


def sources():
    assert old.sha('s130-inputs.json')==INPUT
    lock=old.read('s130-lock.json')
    log=old.read('s130-ledger.json')
    assert old.sha('s130-lock.json')==log['lock']
    assert old.sha('s130-support.csv')==lock['support']
    assert len(lock['code'])==6 and len(log['outputs'])==3
    for entries in [old.read('s130-inputs.json'),lock['code'],log['outputs']]:
        assert all(old.sha(k)==v for k,v in entries.items())
    def load(n):
        return np.load(P/n,allow_pickle=False)
    with load('s112-blind.npz') as obj:
        raw,where=old.verify_paths(obj)
        fit=obj['keep102']
        use=obj['keep99']
    assert np.sum(use)==384 and np.sum(fit)==768
    previous=load('s121-ranks.npy')
    newer=load('s122-ranks.npy')
    ranks={}
    for bank,spec in [(121,[(0,'first'),(3,'U'),(4,'T')]),(122,[(0,'H'),(1,'V'),(5,'D')])]:
        arr=load(f's{bank}-raw.npy')
        for axis,key in spec:
            train=sorted(arr[axis,:960][fit].flatten().tolist())
            assert len(train)==23040
            got=np.zeros((480,30),dtype=np.int32)
            for i in np.flatnonzero(use):
                for k,v in enumerate(arr[axis,i+960].tolist()):
                    got[i,k]=bisect_left(train,v)+bisect_right(train,v)-23040
            assert np.array_equal(got,previous[axis,0] if bank==121 else newer[axis])
            ranks[key]=got
    assert np.array_equal(ranks['first'],ranks['H'])
    return raw[:,3],where[:,3],ranks


def compare(a,b):
    return 'c' if a>b else 'w' if a<b else 't'


def bounds(n,k):
    nums=sum(factorial(n)//factorial(i)//factorial(n-i) for i in range(k,n+1))
    return min(F(1),F(nums,2**n)*2)


def summarize(rows,direction):
    # Input tuples are exact concordances at 0, 30 and joint success/failure.
    data={}
    for draw,records in rows.items():
        a,b,c,d=map(mean,zip(*records))
        data[draw]=(a,b,c,d) if direction>0 else (1-a,1-b,d,c)
    wins=sum(a>F(1,2) and b>F(1,2) and c>d for a,b,c,d in data.values())
    prob=bounds(len(data),wins)
    passes=prob*100<=1
    out={}
    for prefix,left,right in [('all',0,24),('first',0,12),('second',12,24)]:
        sub=[rec for n,rec in data.items() if left<=n<right]
        if not sub:
            passes=False
            values=[None]*5
        else:
            a,b,c,d=map(mean,zip(*sub))
            values=[float(v) for v in (a,b,c,d,1-c-d)]
            if prefix=='all':
                passes=passes and a>=F(3,5) and b>=F(3,5) and c>=F(1,2)
            else:
                passes=passes and a*2>1 and b*2>1 and c>d
        out.update(zip([prefix+'_'+s for s in ['p0','p30','cc','ww','unresolved']],values))
    return wins,float(prob),passes,out


def accuracy(t):
    n=sum(t.values())
    def one(pos):
        return F(sum(m*(2 if s[pos]=='c' else int(s[pos]=='t')) for s,m in t.items()),2*n)
    return one(0),one(1),F(t['cc'],n),F(t['ww'],n)


def verify():
    x,loc,rank=sources()
    files=[iter(old.get(f's130-{n}.csv')) for n in ['support','records','results']]
    support,record,results=files
    decisions=[]
    for k,upper in enumerate(EDGES):
        histories={s:{} for s in ORDER}
        raw=paired=paircount=ties=recordings=0
        used=set()
        for j,values in enumerate(x):
            d,r=divmod(j,2)
            members=sorted((abs(y),i) for i,y in enumerate(values)
                            if bisect_left(EDGES,abs(y))==k)
            raw+=len(members)
            pairs=[]
            for (a,i),(b,l) in combinations(members,2):
                if values[i]*values[l]<0:
                    continue
                if a==b:
                    ties+=1
                else:
                    assert a<b
                    pairs.append((l,i))
            if not pairs:
                continue
            used.add(d)
            recordings+=1
            paired+=len(set(i for ab in pairs for i in ab))
            paircount+=len(pairs)
            for name in ORDER:
                calls=Counter()
                for large,small in pairs:
                    label=''
                    for pl in loc[j]:
                        def get(i):
                            if name=='Q':
                                return (k+1)*int(np.sign(values[i]))
                            if name=='Y':
                                return abs(values[i])
                            if name=='R':
                                return -int(rank['H'][pl,(i+15)%30])
                            value=int(rank[name][pl,i])
                            if name=='H':
                                return -value
                            return value if name=='T' else abs(value)
                        label+=compare(get(large),get(small))
                    calls[label]+=1
                if name in 'YQ':
                    assert calls['cc' if name=='Y' else 'tt']==len(pairs)
                old.verify(next(record),upper_us=upper,method=name,draw=d,record=r,
                           **{a+b:calls[a+b] for a in 'ctw' for b in 'ctw'})
                histories[name].setdefault(d,[]).append(accuracy(calls))
        pre=len(used&set(range(12)))
        post=len(used)-pre
        eligible=len(used)>=16 and pre>=6 and post>=6
        old.verify(next(support),upper_us=upper,events=raw,paired=paired,pairs=paircount,excluded=ties,
                   records=recordings,draws=len(used),early=pre,late=post,eligible=int(eligible))
        yes={}
        rev={}
        for name,hist in histories.items():
            win,p,a,fields=summarize(hist,1)
            lose,q,b,_=summarize(hist,-1)
            yes[name]=eligible and a
            rev[name]=eligible and b
            old.verify(next(results),upper_us=upper,method=name,draws=len(used),wins=win,reverse=lose,
                       p=p,reverse_p=q,forward_rule=int(yes[name]),reverse_rule=int(rev[name]),**fields)
        assert not eligible or yes['Y']
        assert not (yes['Q'] or rev['Q'])
        alarm=any(yes[key] or rev[key] for key in ('R','T'))
        outcome='passed' if yes['H'] else 'failed'
        if alarm:
            outcome='control_stop'
        if not eligible:
            outcome='unsupported'
        decisions.append(dict(upper_us=upper,eligible=eligible,nuisance_alarm=alarm,primary=outcome))
    assert all(next(it,None) is None for it in files)
    assert old.read('s130-gates.json')==dict(ranges=decisions,units=False,external=False)
    assert old.MAXERR<=1.e-9
    print('PASS S130 independent reconstruction, max error',old.MAXERR)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Enable assertions')
    start=time.process_time()
    with threadpool_limits(1):
        verify()
    print('CPU',round(time.process_time()-start,3))
