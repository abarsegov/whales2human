"""Independent audit from event arrays using scalar distances and explicit trial loops."""
from pathlib import Path
from itertools import product
from statistics import median
import csv,hashlib,sys,json,math,time
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
ORDER='HMDUT'


def sha(n):
    return hashlib.sha256((P/n).read_bytes()).hexdigest()


def read(n):
    return json.loads((P/n).read_bytes())


def rows(k):
    with (P/f's138-{k}.csv').open(encoding='ascii',newline='') as f:
        return list(csv.DictReader(f))


def expect(row,**vals):
    assert row=={k:str(v) for k,v in vals.items()},(row,vals)


def verdict(q):
    peaks=[x[2] for x in q]
    a=max(peaks)
    if peaks.count(a)>1:
        return (-1,0,0)
    t=peaks.index(a)
    for k in (2,0):
        if q[t][k]/2<=median(q[i][k] for i in range(30) if i!=t):
            return t,0,0
    small,middle,large,u,v,l,r=map(int,q[t])
    fine,coarse=(u+v)/2,(l+r)/2
    if small>middle*2/3 and small>2*fine and middle>1.5*coarse:
        return t,1,2
    if small<middle/2 and small<2*fine:
        return t,1,1
    return t,1,0


def distances(v,method):
    def measure(x,y):
        if method=='T':
            d=abs(int(x)-int(y))/1411200
        else:
            d=math.dist(x,y)
        return round(d*10**7)
    return [[measure(c,d),measure(b,e),measure(a,f),measure(c,b),measure(d,e),
             measure(b,a),measure(e,f)] for a,b,c,d,e,f in zip(*v)]


def control(z,ids,i,t,m,detectors):
    silence=[]
    all_times=[]
    for j in (0,1):
        for k,a in enumerate(('wh','ac')):
            signal=[z[f'{h}_{a}'] for h in ids[:-1,j]]
            n=z[f'{ids[-1,j]}_{a}']
            silence.append(n)
            all_times.extend(signal)
            ranges=[max(x)-min(x) for x in zip(*signal)]
            err=max(abs(int(v)-s*88200) for row in signal for v,s in zip(row,m['samples']))
            assert len(ranges)==30 and err<=49392000
            expect(detectors[4*i+2*j+k],context=i,ms=j*30,detector=a,noise=len(n),max_error=err,
                   site_range=ranges[t],other_max=max(ranges[:t]+ranges[t+1:]))
    assert max(max(col)-min(col) for col in zip(*all_times))<=98784000
    if len({len(n) for n in silence})==1 and len(silence[0])>=10:
        assert any(max(x)-min(x)>98784000 for x in zip(*silence))


def validate(z,truth,dist,decisions,groups):
    calls=rows('calls')
    detectors=rows('detectors')
    assert len(calls)==480 and len(detectors)==64
    rng=lambda d,s:np.random.Generator(np.random.PCG64([261231138,d,s]))
    slot_ids=rng(8,91).permutation(608).reshape(8,19,2,2)
    assert np.array_equal(truth['index'],slot_ids)
    marks={}
    for i in range(16):
        d,r=divmod(i,2)
        seq=slot_ids[d,:,:,r]
        perm=rng(d,100*r+8).permutation(3).tolist()
        t=int(rng(d,100*r+1).integers(24))+3
        m=truth['settings'][d][r]
        assert m['site']==t
        control(z,seq,i,t,m,detectors)
        for p,j in product(range(3),range(2)):
            nums=seq[p*6:p*6+6,j]
            g=perm.index(p)
            assert np.array_equal(nums,groups[i,g,:,j])
            for a,method in enumerate(ORDER):
                key='wh' if method=='T' else method
                values=[z[f'{h}_{key}'] for h in nums]
                q=distances(values,method)
                assert np.array_equal(dist[a,i,g,j],q)
                guess,floor,cat=verdict(q)
                assert tuple(decisions[a,i,g,j])==(guess,floor,cat)
                correct=guess==t and cat==(1,1,2)[p]
                marks[method,i,p,j]=(int(guess==t),cat,int(correct))
                s,b,c,u,v,l,h=q[t]
                expect(calls[a*96+i*6+p*2+j],method=method,context=i,sweep='LSJ'[p],ms=30*j,
                       target=t,selected=guess,above=floor,call='AGJ'[cat],located=int(guess==t),
                       correct=int(correct),c1=s/10**7,c3=b/10**7,c9=c/10**7,s1=(u+v)/2e7,s3=(l+h)/2e7)
    return marks


def trial_check(marks):
    trials,summary=rows('trials'),rows('summary')
    assert len(trials)==16 and len(summary)==45
    total=dict.fromkeys(ORDER,0)
    k=0
    for i in range(16):
        complete={}
        for method in ORDER:
            complete[method]=int(all(marks[method,i,p,j][2] for p,j in product(range(3),range(2))))
            total[method]+=complete[method]
        both=complete['H']*complete['M']
        k+=both
        expect(trials[i],context=i,**complete,joint=both)
    for a,method in enumerate(ORDER):
        for p,sweep in enumerate('LSJ'):
            for h,clocks in enumerate(((0,),(1,),(0,1))):
                count=[0]*4
                for i in range(16):
                    rec=[marks[method,i,p,j] for j in clocks]
                    count[0]+=int(all(x[0] for x in rec))
                    count[1]+=int(all(x[1]==1 for x in rec))
                    count[2]+=int(all(x[1]==2 for x in rec))
                    count[3]+=int(all(x[2] for x in rec))
                loc,g,s,c=count
                expect(summary[9*a+3*p+h],method=method,sweep=sweep,placement=('0','30','both')[h],
                       located=loc,graded=g,switch=s,unresolved=16-g-s,correct=c)
    numerator=sum(1 for i in range(65536) if bin(i).count('1')>=k)
    enough=total['U']>=13
    assert read('s138-gates.json')==dict(complete=total,joint=k,tail=numerator,denominator=2**16,
                                       usable=enough,passed=enough and k>=13)


def main():
    start=time.process_time()
    ledger=read('s138-ledger.json')
    assert sha('s138-blind.json')==ledger['blind']
    assert all(sha(n)==s for n,s in ledger['outputs'].items())
    blind=read('s138-blind.json')
    assert sha('s138-lock.json')==blind['lock']
    lock=read('s138-lock.json')
    assert sha('s138-events.npz')==lock['events'] and sha('s138-seal.json')==lock['seal']
    assert sha('s138-truth.json')==read('s138-seal.json')['truth']
    arrays=[]
    for n in ('distances','decisions','groups'):
        f='s138-'+n+'.npy'
        assert sha(f)==(lock if n=='groups' else blind)[n]
        arrays.append(np.load(P/f,allow_pickle=False))
    assert [x.shape for x in arrays]==[(5,16,3,2,30,7),(5,16,3,2,3),(16,3,6,2)]
    with np.load(P/'s138-events.npz',allow_pickle=False) as z:
        marks=validate(z,read('s138-truth.json'),*arrays)
    trial_check(marks)
    print('PASS S138 independent 100800 distances, 480 calls, all outcomes and tail',
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
